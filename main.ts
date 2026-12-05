// news-image-20261205 — entry loader (Node 22, standard library only).
//
// The entry is a finished image, entry.png, drawn in this repository by
// draw.py from the Saturday 5 December 2026 story data in stories.py.
// This program's only job is to deliver those exact bytes to the output
// directory the grader reads: $MAKEFUN_OUTPUT_DIR, or /output when that
// variable is unset. It checks the file against the gate's limits first
// (PNG, at most 1 MiB, at most 1024 by 1024 pixels) and refuses to copy a
// file that would fail the gate, so a bad image is caught locally.
//
// Run it outside the grader's container with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The copy is byte-for-byte, so the program is deterministic: every run
// writes the same entry.png.

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1_048_576;
const MAX_WIDTH = 1024;
const MAX_HEIGHT = 1024;

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function readPngSize(bytes: Buffer): { width: number; height: number } {
  if (bytes.length < 24) {
    fail(`entry.png is only ${bytes.length} bytes, too short to be a PNG`);
  }
  if (!bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail('entry.png is not a PNG (its first 8 bytes are not the PNG signature)');
  }
  if (bytes.toString('ascii', 12, 16) !== 'IHDR') {
    fail('entry.png has no IHDR chunk where the PNG header belongs');
  }
  return {
    width: bytes.readUInt32BE(16),
    height: bytes.readUInt32BE(20),
  };
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');

let bytes: Buffer;
try {
  bytes = readFileSync(source);
} catch {
  fail(`cannot read ${source}`);
}
const size = readPngSize(bytes);
if (bytes.length > MAX_BYTES) {
  fail(
    `entry.png is ${bytes.length.toLocaleString('en-US')} bytes, ` +
      `over the ${MAX_BYTES.toLocaleString('en-US')} byte cap`,
  );
}
if (size.width > MAX_WIDTH || size.height > MAX_HEIGHT) {
  fail(
    `entry.png is ${size.width}x${size.height} pixels, ` +
      `over the ${MAX_WIDTH}x${MAX_HEIGHT} cap`,
  );
}
if (size.width < 1 || size.height < 1) {
  fail(`entry.png is ${size.width}x${size.height} pixels, below the 1x1 minimum`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
const target = join(outDir, 'entry.png');
copyFileSync(source, target);

const written = statSync(target).size;
if (written !== bytes.length) {
  fail(`wrote ${written} bytes to ${target}, expected ${bytes.length}`);
}
console.log(
  `entry.png: ${bytes.length.toLocaleString('en-US')} bytes, ` +
    `${size.width}x${size.height} pixels, copied to ${target}`,
);
