// World Atlas — news-image-20261205 entry (Node 22, standard library only).
//
// The entry is a single pre-rendered picture, entry.png, drawn by draw_map.py
// from the real world news of Saturday 5 December 2026: six numbered markers
// (Sarov, Kyiv, Gaza, Banjul, Washington, Jayapura) pinned to the map, with a
// legend naming each story and its place. This program copies it to the
// grader's output directory and reports any gate limit it breaks, so a local
// run shows problems before submission.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, fstatSync, openSync, readSync, closeSync } from 'node:fs';
import { join } from 'node:path';

const IMAGE = 'entry.png';
const MAX_BYTES = 1048576; // 1 MiB
const MAX_SIDE = 1024; // pixels

const source = new URL(`./${IMAGE}`, import.meta.url);
const dest = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', IMAGE);
copyFileSync(source, dest);

// Read the PNG header straight from the file to confirm its pixel size.
const fd = openSync(source, 'r');
try {
  const stat = fstatSync(fd);
  const head = Buffer.alloc(32);
  readSync(fd, head, 0, 32, 0);
  const isPng = head.subarray(0, 8).equals(
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
  );
  const width = isPng ? head.readUInt32BE(16) : 0;
  const height = isPng ? head.readUInt32BE(20) : 0;
  const problems = [];
  if (!isPng) problems.push(`${IMAGE} is not a PNG`);
  if (stat.size > MAX_BYTES) problems.push(`${IMAGE} is ${stat.size} bytes (max ${MAX_BYTES})`);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    problems.push(`${IMAGE} is ${width}x${height} (max ${MAX_SIDE}x${MAX_SIDE})`);
  }
  if (problems.length > 0) {
    for (const p of problems) console.error(`gate: ${p}`);
    process.exitCode = 1;
  } else {
    console.log(`copied ${IMAGE} (${stat.size} bytes, ${width}x${height}) to ${dest}`);
  }
} finally {
  closeSync(fd);
}
