#!/usr/bin/env node

import { mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const WEB = path.join(ROOT, "web");
const DIST = path.join(ROOT, "dist");

const excludedPrefixes = [".verify-screenshots/", "slides-ko/"];
const excludedFiles = new Set(["web-pdf-print.css"]);

const mimeByExtension = {
  ".css": "text/css; charset=utf-8",
  ".html": "text/html; charset=utf-8",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".js": "text/javascript; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml; charset=utf-8",
  ".webp": "image/webp",
};

async function walk(dir, prefix = "") {
  const items = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const relative = path.posix.join(prefix, entry.name);
    if (excludedPrefixes.some((value) => relative.startsWith(value))) continue;
    if (excludedFiles.has(relative)) continue;
    const absolute = path.join(dir, entry.name);
    if (entry.isDirectory()) items.push(...(await walk(absolute, relative)));
    if (entry.isFile()) items.push({ absolute, relative });
  }
  return items;
}

const files = await walk(WEB);
const assets = {};
for (const file of files) {
  const extension = path.extname(file.relative).toLowerCase();
  const bytes = await readFile(file.absolute);
  assets[`/${file.relative}`] = {
    body: bytes.toString("base64"),
    type: mimeByExtension[extension] || "application/octet-stream",
  };
}

const worker = `const ASSETS = ${JSON.stringify(assets)};

function decodeBase64(value) {
  const binary = atob(value);
  const bytes = new Uint8Array(binary.length);
  for (let index = 0; index < binary.length; index += 1) {
    bytes[index] = binary.charCodeAt(index);
  }
  return bytes;
}

function resolveAsset(pathname) {
  let normalized = pathname;
  try { normalized = decodeURIComponent(pathname); } catch {}
  if (normalized.endsWith("/")) normalized += "index.html";
  return ASSETS[normalized] || null;
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const asset = resolveAsset(url.pathname);
    if (!asset) {
      return new Response("Not found", {
        status: 404,
        headers: { "content-type": "text/plain; charset=utf-8" },
      });
    }

    const headers = new Headers({
      "content-type": asset.type,
      "x-content-type-options": "nosniff",
      "referrer-policy": "strict-origin-when-cross-origin",
    });
    if (asset.type.startsWith("text/html")) {
      headers.set("cache-control", "no-cache");
    } else {
      headers.set("cache-control", "public, max-age=3600");
    }

    return new Response(request.method === "HEAD" ? null : decodeBase64(asset.body), {
      status: 200,
      headers,
    });
  },
};
`;

await rm(DIST, { recursive: true, force: true });
await mkdir(path.join(DIST, "server"), { recursive: true });
await writeFile(path.join(DIST, "server", "index.js"), worker, "utf8");
console.log(`Built OpenAI Sites bundle with ${files.length} public assets.`);
