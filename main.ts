// news-image-20261204 entry (Node 22, standard library only).
// The front page is drawn by draw_frontpage.py into entry.png beside this
// file. This program copies that image verbatim to /output/entry.png and
// verifies the copy byte-for-byte with sha256, so the graded image is
// exactly the one the builder reviewed.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const SRC = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const DST = join(OUT_DIR, "entry.png");

function sha256(path) {
  return createHash("sha256").update(readFileSync(path)).digest("hex");
}

// Gate limits (reference/gate.json): at most 1 MiB, at most 1024x1024 px.
// The PNG signature is 8 bytes, then the 25-byte IHDR chunk; width and
// height are big-endian uint32 at offsets 16 and 20.
function pngSize(buf) {
  if (buf.length < 24 || buf.readUInt32BE(0) !== 0x89504e47) {
    throw new Error("entry.png is not a PNG file");
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

const srcBuf = readFileSync(SRC);
const { width, height } = pngSize(srcBuf);
if (srcBuf.length > 1048576) {
  throw new Error(`entry.png is ${srcBuf.length} bytes, over the 1 MiB gate cap`);
}
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 gate cap`);
}
const srcHash = createHash("sha256").update(srcBuf).digest("hex");

// The grader mounts the output folder: create it if missing, never remove it.
mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DST);

const dstHash = createHash("sha256").update(readFileSync(DST)).digest("hex");
if (dstHash !== srcHash) {
  throw new Error(`copy mismatch: src ${srcHash} != dst ${dstHash}`);
}
console.log(`entry.png: ${width}x${height}, ${srcBuf.length} bytes, sha256 ${srcHash}`);
