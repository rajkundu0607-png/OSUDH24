'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');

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
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.webmanifest': 'application/manifest+json; charset=utf-8',
};

// Preload gzipped static assets in memory for fast mobile delivery.
const assetCache = new Map();

function loadAsset(relPath) {
  const fullPath = path.join(PUBLIC_DIR, relPath);
  if (!fs.existsSync(fullPath)) return null;
  const raw = fs.readFileSync(fullPath);
  const gzipped = zlib.gzipSync(raw, { level: 6 });
  const ext = path.extname(fullPath).toLowerCase();
  return {
    raw,
    gzipped,
    contentType: MIME_TYPES[ext] || 'application/octet-stream',
  };
}

for (const name of ['index.html', 'tailwindcss.min.js', 'live-updater.js']) {
  const asset = loadAsset(name);
  if (asset) assetCache.set('/' + name, asset);
}

const versionRaw = fs.existsSync(VERSION_FILE)
  ? fs.readFileSync(VERSION_FILE)
  : Buffer.from(JSON.stringify({ version: '1.5.0', updatedAt: new Date().toISOString() }));

function setNoStore(res) {
  res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0');
  res.setHeader('Pragma', 'no-cache');
  res.setHeader('Expires', '0');
}

function sendBuffer(req, res, status, contentType, raw, gzipped, noStore) {
  if (noStore) {
    setNoStore(res);
  } else {
    res.setHeader('Cache-Control', 'public, max-age=3600');
  }
  res.setHeader('Content-Type', contentType);
  res.setHeader('X-Content-Type-Options', 'nosniff');

  const acceptEncoding = String(req.headers['accept-encoding'] || '');
  if (gzipped && acceptEncoding.includes('gzip')) {
    res.setHeader('Content-Encoding', 'gzip');
    res.setHeader('Vary', 'Accept-Encoding');
    res.setHeader('Content-Length', gzipped.length);
    res.writeHead(status);
    res.end(req.method === 'HEAD' ? undefined : gzipped);
    return;
  }

  res.setHeader('Content-Length', raw.length);
  res.writeHead(status);
  res.end(req.method === 'HEAD' ? undefined : raw);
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
    sendBuffer(req, res, 200, 'application/json; charset=utf-8', Buffer.from('{"ok":true}'), null, true);
    return;
  }

  if (pathname === '/version.json') {
    sendBuffer(req, res, 200, 'application/json; charset=utf-8', versionRaw, null, true);
    return;
  }

  if (pathname === '/tailwindcss.min.js') {
    const asset = assetCache.get('/tailwindcss.min.js');
    if (asset) {
      sendBuffer(req, res, 200, asset.contentType, asset.raw, asset.gzipped, false);
      return;
    }
  }

  if (pathname === '/live-updater.js') {
    const asset = assetCache.get('/live-updater.js');
    if (asset) {
      sendBuffer(req, res, 200, asset.contentType, asset.raw, asset.gzipped, true);
      return;
    }
  }

  if (pathname === '/' || pathname === '/index.html' || !path.extname(pathname)) {
    const indexAsset = assetCache.get('/index.html');
    if (indexAsset) {
      sendBuffer(req, res, 200, indexAsset.contentType, indexAsset.raw, indexAsset.gzipped, true);
      return;
    }
  }

  const safePath = path.normalize(pathname).replace(/^(\.\.(\/|\\|$))+/, '');
  const fullPath = path.join(PUBLIC_DIR, safePath);
  if (fullPath.startsWith(PUBLIC_DIR) && fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
    const ext = path.extname(fullPath).toLowerCase();
    const raw = fs.readFileSync(fullPath);
    sendBuffer(req, res, 200, MIME_TYPES[ext] || 'application/octet-stream', raw, null, ext === '.html');
    return;
  }

  res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
  res.end('Not Found');
});

server.listen(PORT, HOST, () => {
  console.log(`Osudh24 live server listening at http://localhost:${PORT}`);
});
