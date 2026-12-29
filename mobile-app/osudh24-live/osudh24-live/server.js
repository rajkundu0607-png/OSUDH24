'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const crypto = require('node:crypto');

const PORT = Number(process.env.PORT) || 8080;
const HOST = process.env.K_SERVICE ? '0.0.0.0' : '127.0.0.1';
const PUBLIC_DIR = path.join(__dirname, 'public');
const VERSION_FILE = path.join(__dirname, 'version.json');

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.ttf': 'font/ttf',
  '.ico': 'image/x-icon',
  '.webmanifest': 'application/manifest+json; charset=utf-8',
};

const COMPRESSIBLE = new Set(['.html', '.js', '.css', '.json', '.svg', '.webmanifest']);

// Preload static assets in memory with ETags & gzip for ultra-fast mobile launch.
const assetCache = new Map();

function buildEntry(fullPath, immutable) {
  const raw = fs.readFileSync(fullPath);
  const ext = path.extname(fullPath).toLowerCase();
  const gzipped = COMPRESSIBLE.has(ext) ? zlib.gzipSync(raw, { level: 6 }) : null;
  const etag = '"' + crypto.createHash('sha1').update(raw).digest('hex').slice(0, 16) + '"';
  return {
    raw,
    gzipped,
    etag,
    immutable,
    contentType: MIME_TYPES[ext] || 'application/octet-stream',
  };
}

for (const name of ['index.html', 'tailwindcss.min.js', 'live-updater.js', 'manifest.json']) {
  const fp = path.join(PUBLIC_DIR, name);
  if (fs.existsSync(fp)) {
    const imm = name === 'tailwindcss.min.js';
    assetCache.set('/' + name, buildEntry(fp, imm));
  }
}

const assetsDir = path.join(PUBLIC_DIR, 'assets');
if (fs.existsSync(assetsDir)) {
  for (const fn of fs.readdirSync(assetsDir)) {
    const fp = path.join(assetsDir, fn);
    if (fs.statSync(fp).isFile()) {
      assetCache.set('/assets/' + fn, buildEntry(fp, true));
    }
  }
}

const versionRaw = fs.existsSync(VERSION_FILE)
  ? fs.readFileSync(VERSION_FILE)
  : Buffer.from(JSON.stringify({ version: '1.9.0', updatedAt: new Date().toISOString() }));

function setNoStore(res) {
  res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0');
  res.setHeader('Pragma', 'no-cache');
  res.setHeader('Expires', '0');
}

function sendEntry(req, res, entry, cacheMode) {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('ETag', entry.etag);

  if (cacheMode === 'no-store') {
    setNoStore(res);
  } else if (cacheMode === 'immutable') {
    res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
  } else if (cacheMode === 'revalidate') {
    res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
  } else {
    res.setHeader('Cache-Control', 'public, max-age=86400');
  }

  // Instant 304 Not Modified on repeat launches when content hasn't changed!
  if (req.headers['if-none-match'] === entry.etag) {
    res.writeHead(304);
    res.end();
    return;
  }

  res.setHeader('Content-Type', entry.contentType);
  const acceptEncoding = String(req.headers['accept-encoding'] || '');
  if (entry.gzipped && acceptEncoding.includes('gzip')) {
    res.setHeader('Content-Encoding', 'gzip');
    res.setHeader('Vary', 'Accept-Encoding');
    res.setHeader('Content-Length', entry.gzipped.length);
    res.writeHead(200);
    res.end(req.method === 'HEAD' ? undefined : entry.gzipped);
    return;
  }

  res.setHeader('Content-Length', entry.raw.length);
  res.writeHead(200);
  res.end(req.method === 'HEAD' ? undefined : entry.raw);
}

const server = http.createServer((req, res) => {
  const reqUrl = new URL(req.url || '/', `http://${req.headers.host || 'localhost'}`);
  const pathname = reqUrl.pathname;

  if (req.method !== 'GET' && req.method !== 'HEAD') {
    res.writeHead(405, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Method Not Allowed');
    return;
  }

  if (pathname === '/healthz') {
    setNoStore(res);
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Content-Length': 11 });
    res.end(req.method === 'HEAD' ? undefined : '{"ok":true}');
    return;
  }

  if (pathname === '/version.json') {
    setNoStore(res);
    res.writeHead(200, {
      'Content-Type': 'application/json; charset=utf-8',
      'X-Content-Type-Options': 'nosniff',
      'Content-Length': versionRaw.length,
    });
    res.end(req.method === 'HEAD' ? undefined : versionRaw);
    return;
  }

  // Serve cached immutable images/fonts/tailwind instantly!
  if (assetCache.has(pathname)) {
    const entry = assetCache.get(pathname);
    if (pathname === '/live-updater.js') {
      sendEntry(req, res, entry, 'revalidate');
    } else if (pathname === '/index.html') {
      sendEntry(req, res, entry, 'revalidate');
    } else if (pathname === '/manifest.json') {
      sendEntry(req, res, entry, 'day');
    } else {
      sendEntry(req, res, entry, entry.immutable ? 'immutable' : 'revalidate');
    }
    return;
  }

  if (pathname === '/' || !path.extname(pathname)) {
    const indexEntry = assetCache.get('/index.html');
    if (indexEntry) {
      sendEntry(req, res, indexEntry, 'revalidate');
      return;
    }
  }

  const safePath = path.normalize(pathname).replace(/^(\.\.(\/|\\|$))+/, '');
  const fullPath = path.join(PUBLIC_DIR, safePath);
  if (fullPath.startsWith(PUBLIC_DIR) && fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
    const entry = buildEntry(fullPath, pathname.startsWith('/assets/'));
    sendEntry(req, res, entry, pathname.startsWith('/assets/') ? 'immutable' : 'revalidate');
    return;
  }

  res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('Not Found');
});

server.listen(PORT, HOST, () => {
  console.log(`Osudh24 fast server listening at http://localhost:${PORT} (${assetCache.size} cached assets)`);
});
