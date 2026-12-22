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
import { reportGroup, reportGroupLabel, visibleTest } from "../../allurerc.mjs";

const [resultsDir, output, configPath, ...extraResults] = process.argv.slice(2);
const sources = new Set([resultsDir, ...extraResults]);
for (const source of sources) {
  if (!(await stat(source)).isDirectory()) throw new Error("Allure results directory required");
}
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
for (const source of sources) await report.readDirectory(source);
const attempts = await store.allTestResults({ includeRetries: true, filter: visibleTest });
const metrics = [];
for (const test of attempts) {
  const group = reportGroup(test);
  if (group) {
    test.labels = test.labels.filter(({ name }) => name !== reportGroupLabel);
    test.labels.push({ name: reportGroupLabel, value: group });
  }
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

// The store already identifies retries, including earlier results from another directory.
const groups = {};
for (const test of tests) {
  const name = reportGroup(test);
  if (!name) continue;
  const counts = groups[name] ??= {
    total: 0, passed: 0, failed: 0, broken: 0, skipped: 0, unknown: 0, rateLimited: 0,
  };
  counts.total++;
  counts[test.status ?? "unknown"]++;
  if (["failed", "broken"].includes(test.status) &&
      /\b(?:HTTP 429|429 rate limit)\b/i.test(test.error?.message ?? "")) counts.rateLimited++;
}
const summary = {
  results: stats,
  groups,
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
// POS-01/NEG-01 are local to a method. Retain their full path outside the Allure tree.
const label = (test, key) => test.labels.find(({ name }) => name === key)?.value ?? "";
const apiFields = tests.some((test) => reportGroup(test) === "API Business") ? [
  { header: "Epic", accessor: (test) => label(test, "epic") },
  { header: "Feature", accessor: (test) => label(test, "feature") },
  { header: "Story", accessor: (test) => label(test, "story") },
  { header: "API type", accessor: (test) => test.labels.find(({ name, value }) =>
    name === "tag" && ["Positive", "Negative", "Business flow"].includes(value))?.value ?? "" },
  { header: "API docs", accessor: (test) => test.links?.find(({ url }) =>
    url?.startsWith("https://api.greenwhite.uz/#/"))?.url ?? "" },
] : [];
const csv = new CsvPlugin({
  fields: [
    { header: "Group", accessor: (test) => reportGroup(test) ?? "" },
    { header: "Test", accessor: "name" }, { header: "Status", accessor: "status" },
    { header: "Duration (ms)", accessor: (test) => String(test.duration ?? "") },
    { header: "Environment", accessor: "environment" }, { header: "Pytest", accessor: "fullName" },
    ...apiFields,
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
if (Object.keys(groups).length) {
  const rows = [
    "# Smartup · Sinov natijalari", "",
    "Har bir testning oxirgi natijasi bir marta hisoblandi. HTTP 429 xatolari alohida ko‘rsatilgan.", "",
    "| Guruh | Jami | O‘tdi | HTTP 429 | Boshqa xato | O‘tkazib yuborildi | Noma’lum |",
    "|---|---:|---:|---:|---:|---:|---:|",
  ];
  const totals = [0, 0, 0, 0, 0, 0];
  for (const [group, c] of Object.entries(groups)) {
    const values = [c.total, c.passed, c.rateLimited, c.failed + c.broken - c.rateLimited, c.skipped, c.unknown];
    values.forEach((value, index) => { totals[index] += value; });
    rows.push(`| ${group} | ${values.join(" | ")} |`);
  }
  rows.push(`| **Jami** | ${totals.join(" | ")} |`, "");
  if (totals[0] !== tests.length) rows.push(`Boshqa to‘plamlardagi ${tests.length - totals[0]} ta test bu jadvalga kirmaydi.`, "");
  await writeFile(join(output, "group-summary.md"), rows.join("\n"));
}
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
