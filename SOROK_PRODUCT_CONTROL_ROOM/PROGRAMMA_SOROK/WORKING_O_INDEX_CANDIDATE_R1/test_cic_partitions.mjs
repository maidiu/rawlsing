// Run the portable court against actual checked-out partitions and the immutable Git baseline.
import { execFileSync } from "node:child_process";
import { relative, sep } from "node:path";
import { checkManifest } from "./cic_partitions.mjs";
import { openCic } from "./load_cic.mjs";
import { runPartitionCourt } from "./cic_partition_court.mjs";
const input = await openCic(process.argv[2]);
const m = checkManifest(JSON.parse(input.entryText));
const repoRoot = execFileSync("git", ["rev-parse", "--show-toplevel"], { encoding: "utf8" }).trim();
const gitPath = relative(repoRoot, input.entryPath).split(sep).join("/");
if (gitPath.startsWith("../")) throw new Error("CIC_BASELINE_PATH_OUTSIDE_REPO");
const baselineText = execFileSync("git", ["show", m.migration_baseline.commit + ":" + gitPath], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
const receipt = await runPartitionCourt({ baselineText, ...input });
process.stdout.write(JSON.stringify(receipt, null, 2) + "\n");
