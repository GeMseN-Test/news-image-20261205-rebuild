// news-image-20261205 rebuild entrypoint (Node 22, standard library only).
// The entry is the entry.png beside this file; this program copies it to
// /output/entry.png (or MAKEFUN_OUTPUT_DIR outside the grader's container),
// sets mode 0644, and reports any gate limit the picture is past.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { chmodSync, copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);
const buf = readFileSync(src);

const MAX_BYTES = 1024 * 1024;
const problems = [];
if (buf.length > MAX_BYTES) problems.push(`entry.png is ${buf.length} bytes (max ${MAX_BYTES})`);
const size = pictureSize(buf);
if (size === null) problems.push('entry.png is neither PNG nor JPEG');
else if (size.width !== 1024 || size.height !== 1024) problems.push(`entry.png is ${size.width}x${size.height} (want 1024x1024)`);
if (problems.length) {
  for (const p of problems) console.error(`main.ts: gate would refuse entry.png: ${p}`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
const out = join(outDir, 'entry.png');
copyFileSync(src, out);
chmodSync(out, 0o644);
console.log(`wrote ${out} (${buf.length} bytes, ${size.width}x${size.height})`);

/** Width and height from a PNG IHDR or a JPEG frame header, else null. */
function pictureSize(b) {
  const u16 = (at) => (b[at] << 8) | b[at + 1];
  const u32 = (at) => ((b[at] << 24) | (b[at + 1] << 16) | (b[at + 2] << 8) | b[at + 3]) >>> 0;
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && pngSig.every((v, i) => b[i] === v)) return { width: u32(16), height: u32(20) };
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1];
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { width: u16(at + 7), height: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
