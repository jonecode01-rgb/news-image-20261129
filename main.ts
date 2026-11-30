// main.ts — entry program for the 29 November 2026 world-news image.
//
// What this repository holds is a broadsheet (entry.png) rendered
// in-session from 40 news stories, each verified against Reuters / AP /
// AFP / BBC / Al Jazeera / The Hindu / SCMP / Korea Herald /
// Focus Taiwan / Haaretz / Times of Israel / Gulf News / TechCrunch /
// CNA / SWI swissinfo / Le Monde / TSN / The Rio Times /
// Nation Africa / CoinDesk / EconoTimes, and each dated Sunday
// 29 November 2026. All this program does is copy that image to the
// output directory make.fun asks for. A copy is deterministic, so two
// runs write identical bytes.
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const base = dirname(fileURLToPath(import.meta.url));
const src = join(base, "entry.png");
const destDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const dest = join(destDir, "entry.png");

if (!existsSync(src)) {
  throw new Error("entry.png is missing next to main.ts");
}
mkdirSync(destDir, { recursive: true });
copyFileSync(src, dest);

const data = readFileSync(dest);
const hash = createHash("sha256").update(data).digest("hex");
// The file must be a whole PNG: verify its magic bytes before reporting.
const MAGIC_BYTES = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!data.subarray(0, 8).equals(MAGIC_BYTES)) {
  throw new Error("entry.png is not a PNG file");
}
// The competition caps the image at 1 MiB: refuse an oversized file
// instead of submitting it.
const ONE_MIB = 1048576;
if (data.length > ONE_MIB) {
  throw new Error(`entry.png is ${data.length} bytes, over the 1 MiB cap`);
}
console.log(`wrote ${dest} (${data.length} bytes, sha256 ${hash})`);
