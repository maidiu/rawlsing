// Filesystem adapter for the one portable CIC loader.
import { readFile, readdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { ENTRY, PARTS, loadCic, serialize } from "./cic_partitions.mjs";

const defaultEntry = fileURLToPath(new URL(ENTRY, import.meta.url));
async function openCic(entryPath = defaultEntry) {
  const full = resolve(entryPath), root = dirname(full);
  const entryText = await readFile(full, "utf8");
  async function walk(relativePath, optional = false) {
    let entries;
    try { entries = await readdir(resolve(root, relativePath), { withFileTypes: true }); }
    catch (e) { if (optional && e.code === "ENOENT") return []; throw e; }
    const paths = [];
    for (const e of entries) {
      const p = relativePath + "/" + e.name;
      if (e.isDirectory()) paths.push(...await walk(p));
      else if (e.isFile()) paths.push(p);
      else throw new Error("CIC_NONREGULAR_PARTITION:" + p);
    }
    return paths;
  }
  const physicalPaths = (await walk(PARTS, true)).sort();
  return { entryPath: full, entryText, physicalPaths, readPartition: p => readFile(resolve(root, p), "utf8") };
}
async function loadFromFile(entryPath = defaultEntry) {
  const input = await openCic(entryPath);
  return loadCic(input.entryText, input.readPartition, input.physicalPaths);
}
if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const value = await loadFromFile(process.argv[2] || defaultEntry);
  process.stdout.write(serialize(value));
}
export { openCic, loadFromFile };
