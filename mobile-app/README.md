# Osudh24 Mobile App (`mobile-app/`)

Complete source code, live server bundle, Android wrapper source, brand assets, categorized lab tests catalog, and diagnostic research reports for **Osudh24**.

> **Current Local Version:** `1.8.20261229140611` (`osudh24-live/osudh24-live/version.json`)  
> **Lab Tests Catalog:** **1,012 verified retail tests & packages** from Sushrusha (A Unit of Phylax) Diagnostic Centre organized across **22 medical categories** (corporate `LIC` rows and internal/duplicate codes excluded; zero Apollo leftovers).

## Folder Structure

| Path | Description |
| :--- | :--- |
| `Osudh24_Handoff/osudh24_app.html` | Single-file source of truth for the Osudh24 mobile app |
| `Osudh24_Handoff/HANDOFF.md` & `CHAT_HISTORY.md` | Full project handoff notes, brand guidelines & chronological decision log |
| `Osudh24_Handoff/Osudh24_Live_v1.5.1.apk` | Signed live-wrapper Android APK (`versionName="1.5.1"`) |
| `osudh24-live/osudh24-live/` | Node.js live server (`server.js`, `version.json`, `public/index.html`, `tailwindcss.min.js`, `live-updater.js`) |
| `osudh24-android-source/android_build/` | Android WebView wrapper source (`src/`, `res/`, adaptive icons, `AndroidManifest.xml`, `assets/`) |
| `osudh24_assets/` | Logos, banners, product images, reference docs (`apollo247_design_reference.md`, `1mg_design_reference.md`) & printable HTML reports |
| `sushrusha_categorized_catalog.json` | Clean 1,012-test Sushrusha catalog across 22 clinical categories (prices, vials, report days) |
| `Apollo247_*.csv/json/pdf` & `Sushrusha_*.pdf` | Diagnostic market benchmarks & comparison PDFs |
| `build_sushrusha_full_catalog.py` / `inject_sushrusha_catalog_ui.py` | Scripts used to parse, audit, classify & inject the Sushrusha Diagnostics Hub |

## Run Locally

```bash
node mobile-app/osudh24-live/osudh24-live/server.js
# Open http://localhost:8080 (or http://localhost:8080/?app=android for full-screen mobile view)
```

## Security Note

Android signing keys (`*.keystore`, `*.jks`) and backup `.zip` archives containing `debug.keystore` are intentionally **excluded** from this public repository.
