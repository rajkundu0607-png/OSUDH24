#!/usr/bin/env python3
"""Optimize osudh24-live bundle for instant mobile launch:
- Extracts all inline data:image base64 blobs (>= 2 KB) into content-hashed files under public/assets/
- Moves huge 64 KB inline base64 manifest into public/manifest.json
- Keeps Osudh24_Handoff/osudh24_app.html untouched as standalone offline source
- Updates version.json and prints exact raw + gzipped size savings
"""

import base64
import datetime
import gzip
import hashlib
import json
import os
import pathlib
import re
import urllib.parse

SRC_HTML = pathlib.Path("/Users/raj/.gemini/antigravity/scratch/Osudh24/Osudh24_Handoff/osudh24_app.html")
LIVE_DIR = pathlib.Path("/Users/raj/.gemini/antigravity/scratch/Osudh24/osudh24-live/osudh24-live")
PUB_DIR = LIVE_DIR / "public"
ASSETS_DIR = PUB_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# Clean old generated assets
for old in ASSETS_DIR.glob("img_*"):
    old.unlink()

html = SRC_HTML.read_text(encoding="utf-8")
orig_bytes = len(html.encode("utf-8"))
orig_gz = len(gzip.compress(html.encode("utf-8"), compresslevel=6))

# Swap Tailwind CDN to local
html = html.replace(
    "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js",
    "/tailwindcss.min.js",
)

# Inject early android-apk detection + live-updater
early = (
    "<script>"
    "(function(){if(location.search.indexOf('app=android')!==-1||window.OsudhNative){"
    "document.documentElement.classList.add('android-apk');}})();"
    "</script>\n"
    '  <link rel="preload" as="script" href="/tailwindcss.min.js" />\n'
    '  <script src="/live-updater.js" defer></script>\n'
    '  <script src="/tailwindcss.min.js"></script>'
)
target_tw = '  <script src="/tailwindcss.min.js"></script>'
assert target_tw in html, "Could not find tailwindcss script tag"
html = html.replace(target_tw, "  " + early, 1)

# 1. Extract large inline data:application/manifest+json into /manifest.json
manifest_pat = re.compile(r'href="data:application/manifest\+json;charset=utf-8,([^"]+)"')
m_man = manifest_pat.search(html)
if m_man:
    raw_manifest = urllib.parse.unquote(m_man.group(1))
    try:
        # Also extract any base64 icons inside manifest.json!
        mobj = json.loads(raw_manifest)
        for ic in mobj.get("icons", []):
            src_ic = ic.get("src", "")
            mm = re.match(r"^data:image/([a-zA-Z0-9+]+);base64,([A-Za-z0-9+/=]+)$", src_ic)
            if mm:
                ext = mm.group(1).lower().replace("jpeg", "jpg").replace("svg+xml", "svg")
                blob = base64.b64decode(mm.group(2))
                h = hashlib.sha256(blob).hexdigest()[:12]
                fname = f"img_{h}.{ext}"
                (ASSETS_DIR / fname).write_bytes(blob)
                ic["src"] = f"/assets/{fname}"
        (PUB_DIR / "manifest.json").write_text(json.dumps(mobj, indent=2), encoding="utf-8")
        html = html[:m_man.start()] + 'href="/manifest.json"' + html[m_man.end():]
        print("Extracted inline manifest -> /manifest.json")
    except Exception as e:
        print("Manifest parse warning:", e)

# 2. Extract all inline data:image/*;base64,* blobs >= 2,000 chars into content-hashed immutable files
img_pat = re.compile(r"data:image/(png|jpeg|jpg|webp|svg\+xml|gif);base64,([A-Za-z0-9+/=]+)")
seen_map = {}
extracted_count = 0
saved_b64_chars = 0

def repl_img(match):
    global extracted_count, saved_b64_chars
    full = match.group(0)
    if len(full) < 2000:
        return full
    fmt = match.group(1).lower()
    ext = {"jpeg": "jpg", "svg+xml": "svg"}.get(fmt, fmt)
    b64_data = match.group(2)
    try:
        blob = base64.b64decode(b64_data)
    except Exception:
        return full
    h = hashlib.sha256(blob).hexdigest()[:12]
    fname = f"img_{h}.{ext}"
    if fname not in seen_map:
        (ASSETS_DIR / fname).write_bytes(blob)
        seen_map[fname] = len(blob)
        extracted_count += 1
    saved_b64_chars += len(full) - len(f"/assets/{fname}")
    return f"/assets/{fname}"

html = img_pat.sub(repl_img, html)

# 3. Also extract inline font woff2 >= 4 KB into /assets/ so it's cached immutably
font_pat = re.compile(r"data:font/(woff2|woff|ttf);base64,([A-Za-z0-9+/=]+)")
def repl_font(match):
    full = match.group(0)
    if len(full) < 4000:
        return full
    ext = match.group(1).lower()
    blob = base64.b64decode(match.group(2))
    h = hashlib.sha256(blob).hexdigest()[:12]
    fname = f"img_font_{h}.{ext}"
    (ASSETS_DIR / fname).write_bytes(blob)
    return f"/assets/{fname}"

html = font_pat.sub(repl_font, html)

# 4. Write optimized public/index.html + bump version.json
(PUB_DIR / "index.html").write_text(html, encoding="utf-8")
new_bytes = len(html.encode("utf-8"))
new_gz = len(gzip.compress(html.encode("utf-8"), compresslevel=6))

now = datetime.datetime.now(datetime.timezone.utc)
version = now.strftime("1.9.%Y%m%d%H%M%S")
(LIVE_DIR / "version.json").write_text(json.dumps({"version": version, "updatedAt": now.isoformat()}, indent=2) + "\n", encoding="utf-8")

print(f"Extracted {extracted_count} unique image files into {ASSETS_DIR}")
print(f"ORIGINAL index.html: {orig_bytes:,} B raw | {orig_gz:,} B gzipped")
print(f"NEW      index.html: {new_bytes:,} B raw | {new_gz:,} B gzipped")
print(f"REDUCTION: {(1 - new_bytes/orig_bytes)*100:.1f}% raw | {(1 - new_gz/orig_gz)*100:.1f}% gzipped ({orig_gz/new_gz:.1f}x smaller!)")
print(f"New version: {version}")