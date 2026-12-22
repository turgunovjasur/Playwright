// Use the pinned Allure runtime to embed exactly the chunks generated for this report.
import { readdir, readFile } from "node:fs/promises";
import { join } from "node:path";
import { createSingleFileScripts } from "@allurereport/plugin-api/static-assets";

const [directory, main] = process.argv.slice(2);
const files = (await readdir(directory)).filter((name) => /\.js(?:\.LICENSE\.txt)?$/.test(name));
const assets = new Map(await Promise.all(files.map(async (name) =>
  [name, await readFile(join(directory, name))])));
process.stdout.write(createSingleFileScripts(assets, main));
