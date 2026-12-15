// Render saved pytest results with the same Allure store for every view and export.
import { mkdtemp, readFile, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { AllureReport, filterFailedQualityGateResults, readConfig, stringifyQualityGateResults } from "@allurereport/core";
import {
  calculateEnvironmentHash, calculateRetryHash, createTestPlan, filterUnsuccessful, normalizeCategoriesConfig,
} from "@allurereport/core-api";
import CsvPlugin from "@allurereport/plugin-csv";
import MetricsPlugin from "@allurereport/plugin-metrics";
import { BufferResultFile } from "@allurereport/reader-api";
import { visibleTest } from "../allurerc.mjs";

const [resultsDir, output, configPath] = process.argv.slice(2);
if (!(await stat(resultsDir)).isDirectory()) throw new Error("Allure results directory required");
const config = await readConfig(process.cwd(), configPath, { output });
const report = new AllureReport(config);
await report.start();
const store = report.store;
// Old project reports saved test and parameter hashes under the default environment.
// Match their recorded package, and retain the original on-disk history.
for (const point of await store.allHistoryDataPoints()) {
  for (const [key, result] of Object.entries(point.testResults)) {
    if (result.environment !== "default" || !/^[a-f0-9]{32}\.[a-f0-9]{32}$/.test(key)) continue;
    const match = Object.entries(config.environments ?? {}).find(([, env]) =>
      env.matcher({ labels: result.labels ?? [] }));
    if (!match) continue;
    const [testCaseHash, parametersHash] = key.split(".");
    const retryHash = calculateRetryHash({ testCaseHash, parametersHash, environmentHash: calculateEnvironmentHash(match[0]) });
    if (!retryHash || Object.hasOwn(point.testResults, retryHash)) continue;
    point.testResults[retryHash] = { ...result, retryHash, environment: match[0] };
    delete point.testResults[key];
  }
}
await report.readDirectory(resultsDir);
const attempts = await store.allTestResults({ includeRetries: true, filter: visibleTest });
const metrics = [];
for (const test of attempts) {
  // Populate the native testing pyramid for older pytest results as well.
  const layer = { api: "integration", browser: "e2e" }[test.environment];
  if (layer && !test.labels.some((label) => label.name === "layer")) {
    test.labels.push({ name: "layer", value: layer });
  }
  if (layer && Number.isFinite(test.start) && Number.isFinite(test.stop) && test.stop >= test.start) {
    metrics.push({ id: test.id, key: layer === "integration" ? "api.duration" : "ui.duration",
      value: test.stop - test.start, start: test.start, stop: test.stop });
  }
}
await store.visitMetrics(metrics);
const tests = attempts.filter((test) => !test.isRetry);
const stats = await store.testsStatistic(visibleTest);
const gates = report.hasQualityGate
  ? (await report.validate({ trs: tests })).results
  : [];
const violations = filterFailedQualityGateResults(gates);
report.realtimeDispatcher.sendQualityGateResults(gates);
const globalErrors = await store.allGlobalErrors();

function attach(name, contents, type) {
  const file = new BufferResultFile(Buffer.isBuffer(contents) ? contents : Buffer.from(contents), name);
  file.contentType = type;
  report.realtimeDispatcher.sendGlobalAttachment(file, name);
}

const summary = {
  results: stats,
  attempts: attempts.length,
  environments: Object.fromEntries(await Promise.all(
    (await store.allEnvironmentIdentities()).map(async ({ id, name }) =>
      [name, (await store.testResultsByEnvironmentId(id)).filter(visibleTest).length])
  )),
  qualityGate: gates.map(({ key, status, details }) =>
    ({ rule: key, status, actual: details.actual, expected: details.expected })),
  globalErrors: globalErrors.length,
};
attach("run-summary.json", JSON.stringify(summary, null, 2), "application/json");
// Whitelist the CSV columns so the run-level export contains no raw HTTP logs.
const csv = new CsvPlugin({
  fields: [
    { header: "Test", accessor: "name" }, { header: "Status", accessor: "status" },
    { header: "Duration (ms)", accessor: (test) => String(test.duration ?? "") },
    { header: "Environment", accessor: "environment" }, { header: "Pytest", accessor: "fullName" },
  ],
  filter: visibleTest,
});
await csv.done({ reportFiles: { addFile: (name, data) => attach(name, data, "text/csv") } }, store);
const metricsDir = await mkdtemp(join(tmpdir(), "smartup-allure-metrics-"));
try {
  const files = ["prometheus.txt", "influxdb.txt"];
  const exporter = new MetricsPlugin({
    prometheus: { fileName: files[0], labels: {} }, influxdb: { fileName: files[1] }, exportRunMetrics: true,
  });
  await exporter.prepare({ output: metricsDir, categories: normalizeCategoriesConfig(config.categories) }, store);
  for (const name of files) attach(name, await readFile(join(metricsDir, name)), "text/plain");
} finally {
  await rm(metricsDir, { recursive: true, force: true });
}
for (const [name, selection] of [["testplan.json", tests], ["rerun-failed.json", tests.filter(filterUnsuccessful)]]) {
  // An empty pytest plan selects everything. Only offer runnable selections.
  if (selection.length) attach(name, JSON.stringify(createTestPlan(selection), null, 2), "application/json");
}
await report.done();
const pages = ["index.html"];
const views = config.plugins.filter(({ id, enabled }) =>
  enabled && ["awesome", "classic", "dashboard", "allure2"].includes(id));
if (views.length > 1) pages.push(...views.map(({ id }) => `${id}/index.html`));
for (const page of pages) {
  // The upstream HTML templates opt into Google Analytics even for local runs.
  const path = join(output, page);
  const html = await readFile(path, "utf8");
  const offline = html.replace(/<script\b[^>]*\bsrc="https:\/\/www\.googletagmanager\.com\/gtag\/[^"]*"[^>]*><\/script>/gi, "");
  if (offline !== html) await writeFile(path, offline);
}
if (violations.length) console.error(stringifyQualityGateResults(violations));
// A completed red report can still be opened locally and published by CI.
if (violations.length || globalErrors.length) process.exitCode = 4;
