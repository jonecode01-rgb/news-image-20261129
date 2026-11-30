// main.ts — entry program for the 29 November 2026 world-news image.
//
// This repository holds one broadsheet (entry.png) rendered in-session
// from 40 news stories, each verified against Reuters / AP / AFP / BBC /
// Al Jazeera / The Hindu / SCMP / Korea Herald / Focus Taiwan / Haaretz /
// Times of Israel / Gulf News / TechCrunch / CNA / SWI swissinfo /
// Le Monde / TSN / The Rio Times / Nation Africa / CoinDesk / EconoTimes,
// and each dated Sunday 29 November 2026. The program below reads that
// image and writes it, byte for byte, to the output directory make.fun
// asks for. Reading and writing the same bytes is deterministic, so two
// runs produce identical files.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const SIZE_CAP = 1048576; // the competition caps the image at 1 MiB

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  if (!existsSync(source)) {
    throw new Error("entry.png is missing next to main.ts");
  }
  const bytes = readFileSync(source);
  if (bytes.length > SIZE_CAP) {
    throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
  }
  if (!bytes.subarray(0, 8).equals(Buffer.from(PNG_MAGIC))) {
    throw new Error("entry.png is not a PNG file");
  }
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  writeFileSync(target, bytes);
  const digest = createHash("sha256").update(bytes).digest("hex");
  console.log(`wrote ${target} (${bytes.length} bytes, sha256 ${digest})`);
}

main();
