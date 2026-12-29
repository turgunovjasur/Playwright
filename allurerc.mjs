import { defineConfig } from "@allurereport/plugin-api";
import { defaultChartsConfig } from "@allurereport/charts-api";

const failedOrBroken = ["failed", "broken"];
const historyPath =
  process.env.ALLURE_HISTORY_PATH?.trim() ||
  "./test-results/allure-history/history.jsonl";

export const reportGroupLabel = "smartupGroup";
const groupBy = [reportGroupLabel, "epic", "feature", "story"];
// Include archived contracts.* and integrations.* results in the same group.
const businessPackages = /^(?:tests\.api\.)?(?:business|methods|external|contracts|integrations)\./;
const moduleLabels = {
  setup: "UI setup", visit: "Visit", reports: "Reports", forms: "Forms",
  orders: "Orders", purchases: "Purchases", action: "Action", suppliers: "Suppliers",
  bugfix: "Bug fixes",
};
// Setup and Orders both have "test_01_*" cases. Use the module, not
// the display title, to preserve the same grouping across languages and retries.
export function reportGroup(test) {
  const moduleName = test.labels.find(({ name }) => name === "package")?.value
    || test.fullName?.split("#")[0] || "";
  if (/^(?:tests\.api\.)?setup\./.test(moduleName)) return "API setup";
  const module = moduleName.match(/^tests\.test_(\w+)\./)?.[1];
  if (module && moduleLabels[module]) return moduleLabels[module];
  if (businessPackages.test(moduleName)) return "API Business";
  return undefined; // Keep the hierarchy defined by the test's Allure labels.
}
export const visibleTest = (test) =>
  !["system.test.summary", "ai.test.summary"].includes(test.fullName);
const chartTitles = { currentStatus: "Joriy holat", statusDynamics: "Natijalar dinamikasi" };
const charts = defaultChartsConfig.map((chart) => ({
  ...chart,
  title: chartTitles[chart.type] ?? chart.title,
}));
const hasPackage = (labels, pattern) =>
  labels.some(({ name, value }) => (name === "package" || name === "testClass") && pattern.test(value));

export default defineConfig({
  name: "Smartup test hisoboti",
  output: "./test-results/allure-report",
  historyPath,
  historyLimit: 50,
  appendHistory: true,
  qualityGate: { rules: [{ maxFailures: 0, minTestsCount: 1 }] },
  metrics: {
    groups: { execution: { title: "Test davomiyligi" } },
    metrics: {
      "api.duration": { title: "API testi", unit: "ms", better: "lower", group: "execution" },
      "ui.duration": { title: "UI testi", unit: "ms", better: "lower", group: "execution" },
    },
  },
  environments: {
    api: {
      name: "HTTP API",
      variables: { Client: "HTTP API" },
      matcher: ({ labels }) =>
        hasPackage(labels, /^(?:tests\.api\.|setup\.|operations\.)/) || hasPackage(labels, businessPackages),
    },
    browser: {
      name: "Chromium UI",
      variables: { Client: "Playwright Chromium" },
      matcher: ({ labels }) => hasPackage(labels, /^tests\.test_\w+\./),
    },
  },
  hideLabels: [
    "host",
    "thread",
    "framework",
    "language",
    "package",
    "parentSuite",
    "suite",
    "subSuite",
  ],
  categories: {
    rules: [
      {
        id: "test-synchronization-defects",
        name: "Test sinxronizatsiyasi muammosi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[TEST_SYNCHRONIZATION_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "navigation-timeouts",
        name: "Navigatsiya vaqti tugadi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[NAVIGATION_TIMEOUT_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "locator-or-ui-state-defects",
        name: "Locator yoki UI holati muammosi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[LOCATOR_OR_UI_STATE_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "download-defects",
        name: "Fayl yuklab olish muammosi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[DOWNLOAD_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "verification-defects",
        name: "Natijani tekshirish muammosi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[VERIFICATION_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "environment-or-precondition-defects",
        name: "Muhit yoki precondition muammosi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[ENVIRONMENT_PRECONDITION_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "unclassified-test-defects",
        name: "Tasniflanmagan test muammosi",
        matchers: {
          statuses: failedOrBroken,
          message: /.*\[UNCLASSIFIED_TEST_DEFECT\].*/s,
        },
        groupByMessage: false,
      },
      {
        id: "ignored-tests",
        name: "Bajarilmagan testlar",
        matchers: {
          statuses: ["skipped"],
        },
        groupByMessage: false,
      },
    ],
  },
  plugins: {
    awesome: {
      options: {
        reportName: "Smartup test hisoboti",
        reportLanguage: "en",
        theme: "light",
        groupBy,
        filter: visibleTest,
        defaultSection: "report",
        charts,
        timeline: { minDuration: 0 },
        stepTreeExpansion: "expand_failed_only",
        defaultSortBy: "order,asc",
        singleFile: process.env.ALLURE_SINGLE_FILE === "1",
      },
    },
    // Keep the single-file entry point and live watch lightweight.
    ...(process.env.SMARTUP_ALLURE_VIEWS === "1" && process.env.ALLURE_SINGLE_FILE !== "1" ? {
      dashboard: { options: { reportName: "Smartup · Dashboard", layout: charts, filter: visibleTest } },
      classic: { options: { reportName: "Smartup · Classic", groupBy, filter: visibleTest } },
      allure2: { options: { reportName: "Smartup · Allure 2" } },
    } : {}),
  },
});
