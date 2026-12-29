#!/usr/bin/env python3
import datetime
import json
import pathlib
import shutil
import sys

ART_DIR = pathlib.Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/"
    "jetski_remote_agents_3p_devbox/368a8e94-a7f0-44c8-ac37-13f77f6c3d35"
)
LIVE_DIR = pathlib.Path("/home/antigravity/osudh24-live")
PUBLIC_DIR = LIVE_DIR / "public"
SRC_HTML = ART_DIR / "osudh24_app.html"
SRC_TW = ART_DIR / "scratch" / "android_build" / "assets" / "tailwindcss.min.js"

PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

html = SRC_HTML.read_text(encoding="utf-8")

# Serve Tailwind locally from same origin for speed & reliability.
html = html.replace(
    "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js",
    "/tailwindcss.min.js",
)

# Apply android-apk class immediately in <head> when opened inside Osudh24 APK (?app=android)
# or when the native Android bridge is present, preventing any desktop frame flash.
early_head_snippet = (
    "<script>"
    "(function(){if(location.search.indexOf('app=android')!==-1||window.OsudhNative){"
    "document.documentElement.classList.add('android-apk');}})();"
    "</script>\n"
    '  <script src="/live-updater.js" defer></script>\n'
    '  <script src="/tailwindcss.min.js"></script>'
)

target = '  <script src="/tailwindcss.min.js"></script>'
if target not in html:
    print("ERROR: Could not locate tailwindcss script tag in source HTML", file=sys.stderr)
    sys.exit(1)

html = html.replace(target, "  " + early_head_snippet, 1)

(PUBLIC_DIR / "index.html").write_text(html, encoding="utf-8")
shutil.copy2(SRC_TW, PUBLIC_DIR / "tailwindcss.min.js")

now = datetime.datetime.now(datetime.timezone.utc)
version = sys.argv[1] if len(sys.argv) > 1 else now.strftime("1.5.%Y%m%d%H%M%S")
meta = {
    "version": version,
    "updatedAt": now.isoformat(),
}
(LIVE_DIR / "version.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
print(f"Synced Osudh24 live bundle: version={version}, html={len(html):,} bytes")
