# Osudh24 — Complete Project Handoff

> **Updated:** 2026-12-29 (after deploying revision `osudh24-00011-s4j`, version `1.5.20261229075112`)  
> **Purpose:** Resume building and maintaining **Osudh24** from another Google Account connected to Antigravity.

---

## 1. Live URLs & Android APK Links

- **Live Web App (Cloud Run):** https://osudh24-1030579854300.asia-east1.run.app
- **Live Version Endpoint:** https://osudh24-1030579854300.asia-east1.run.app/version.json
- **Latest Deployed Revision:** `osudh24-00011-s4j` (`version: "1.5.20261229075112"`)
- **GCP Project (Starter Tier):** `airy-skill-stpdm` (region `asia-east1`, service `osudh24`, owned by `raajkundu1998@gmail.com`)
  - *Note:* Another Google Account can open the live URL, but cannot redeploy to `airy-skill-stpdm` unless granted IAM access or deploying its own copy to its own Google Cloud project.
- **Latest Android APK (`Osudh24_Live_v1.5.1.apk`):**
  - Google Drive ID: `1iZumQC_gIA2tx5-6LCUWsT1z3FgnVEt3`
  - URL: https://drive.google.com/file/d/1iZumQC_gIA2tx5-6LCUWsT1z3FgnVEt3/view?usp=drivesdk
  - Package details: `versionCode="7"`, `versionName="1.5.1"`, ~2.0 MB, full-bleed `#2757bd` adaptive icon, live auto-update wrapper pointing to the Cloud Run URL (`?app=android`) with offline fallback (`assets/osudh24_app.html`).
  - *(Note: The offline fallback inside `Osudh24_Live_v1.5.1.apk` predates the latest Email & Feedback icon edit, but the installed app automatically loads the live Cloud Run version `1.5.20261229075112` on launch/resume whenever online.)*
- **Previous Drive APK IDs (reference only):**
  - `Osudh24_Live.apk` (`v1.5.0`): `1ga4OnXPsi3BdEu4GIqvmDa-Y1iREKSuS`
  - `Osudh24_v1.4.apk`: `14P8x5Ac2tibXTtHHYBZb7y6Z8Ek4eRXK`
  - `Osudh24_v1.3.apk`: `1m7ZbYE8mqSHu9LIdz6Sy1Dru1ab5gOC2`
  - `Osudh24_v1.2.apk`: `1kBCTQFCfeVl8p4F2pyZVSccFe2kFvUjd`
  - `Osudh24.apk`: `1lPklXCLTFwbDseFl9TI-nwzjDSVqZDxd`

---

## 2. Package Contents (`Osudh24_Handoff`)

| File | Description |
| :--- | :--- |
| `HANDOFF.md` | This overview, architecture, brand rules, and resume instructions |
| `CHAT_HISTORY.md` | Chronological log of all 75 user requests and resulting decisions |
| `osudh24_app.html` | Single-file source of truth for the entire Osudh24 mobile app (~2.6 MB, all key images + Playfair Display italic `.woff2` embedded inline) |
| `osudh24-live.zip` | Cloud Run host (`server.js`, `sync.py`, `package.json`, `.firebaserc`, `.gcloudignore`, `version.json`, `public/`) |
| `osudh24-android-source.zip` | Android live WebView wrapper source (`MainActivity.java`, `AndroidManifest.xml`, `res/` with adaptive icons, `assets/`, and `out/debug.keystore`) |
| `osudh24_assets.zip` | Generated logos, SVG lockups, app icons (`180`–`1024`), banners, product images, Abrumi compact logo, spotless pathology cutout, and design reference docs (`1mg_design_reference.md`, `apollo247_design_reference.md`, logo studies) |
| `Osudh24_Live_v1.5.1.apk` | Latest signed installable Android APK |

> **Security Note:** `osudh24-android-source.zip` includes `out/debug.keystore` so a trusted collaborator can build compatible APK updates that install cleanly over existing copies on Android phones. **Never upload `debug.keystore` to a public GitHub repo or share it publicly.** No API tokens or GCP credentials are included in this handoff package.

---

## 3. Confirmed Brand, Design & Contact Decisions

**Always preserve these confirmed choices unless the user explicitly asks to change them:**

- **Brand Name:** `Osudh24` (English + Bengali `i18n` toggle supported)
- **Contact Details:**
  - Order via Call, Order via WhatsApp, Helpline, 24×7 Support: **`+91 92424 27072`** (`tel:+919242427072`, `https://wa.me/919242427072`)
  - Support Email: **`care.osudh24@gmail.com`** (`mailto:care.osudh24@gmail.com?subject=Osudh24%20Support`)
  - **Email & Feedback card** in `openSplashSupport()`: crisp orange envelope/mail SVG icon on soft `#fff3ea` rounded tile, displaying **only** `care.osudh24@gmail.com` (no phone number in the email card).
- **Colors:**
  - Primary Brand Blue (buttons, add button, cart digit, adaptive icon full-bleed background): **`#2757bd`** / `#1e40af` accents
  - Saffron / Orange Accent (from logo, soft-opacity tints, highlights, call/accent touches): **`#F97316`** / `#ea580c` / `#fff3ea` (replacing harsh green tones)
- **Typography:**
  - Body/UI font: existing clean sans-serif (PharmEasy-inspired comfortable readability)
  - **ALL Headings:** existing font + **Playfair Display 600 Italic** on the trailing/accent word via `.pf-italic` and `fmtHeading(str)` (e.g., `Feature *Medicines*`, `Shop by *Category*`, `24×7 Help & Pharmacist *Care*`). The `.woff2` (`23 KB`) is base64-embedded inline via `@font-face` so it works offline too.
- **Footer Credit (Profile section):**
  - Removed placeholder `DL: WB-KOL-2424-DL · Pharmacist: S. Chatterjee (WB-P-88412)` everywhere.
  - Displays: `Making healthcare - Reachable, affordable`
  - Inline credit: `Made with love by [Abrumi logo]` (compact `ABRUMI_LOGO` PNG inline at `h-[14px]`, without the text `"Abrumi India Pvt. Ltd."`).
- **Home Hero & Sections:**
  - **Animated Hero v1 (restored per user feedback — do NOT switch back to v2 orbiting/aurora hero):** drifting soft blue/saffron radial orbs, floating cross & capsule, sweeping ECG pulse line, clean `62×62px` rounded-square badge, 3 cycling offers with single-line subtitles (*Up to 60% Off Medicines*, *Free Home Sample Pickup*, *Consult Top Doctors Live*), **NO eyebrow pills** (`NABL VERIFIED`, etc.).
  - **Order Via Call & Order from WhatsApp** buttons positioned directly below the search bar / hero replacing the old 18–60% banner strip, using `+91 92424 27072`.
  - **Removed sections:** `Shop by Symptoms`, `Track` section, duplicate `Order with Prescription` block.
  - **Heading rename:** `Popular Medicines` → `Feature Medicines` (Title Case across all headings).
  - **Upload Prescription:** includes full-size image preview when user selects/uploads a prescription.
  - **OTP Screen:** `Secure Verification` label removed; logo placed lower, slightly larger, with rectangle box removed.
  - **Banners & Carousels (all move gently with `950ms cubic-bezier(0.22,1,0.36,1)` + swipe/pause):**
    - Hero 4-banner (`4.8s`)
    - Same Day *Delivery* + Pathology & Lab Tests (`#sdd-path-track`, `5.2s`, spotless cutout `PATHOLOGY_BANNER`)
    - Care / Specialty (`#care-banner-track`, `5.8s`)
    - Shop page medicine banners (`5.0s`, pauses on touch)
  - **Global Scroll Preservation:** `_lastRenderKey` in `render()` prevents page jumps when toggling Uses/Dosage/Side Effects on Product Detail or Show More in Shop by Category (preserves `#screen-scroll.scrollTop` and horizontal shelf `scrollLeft`).
- **Android Adaptive App Icon:**
  - Full-bleed `#2757bd` (`@color/ic_launcher_bg`) background with logo centered cleanly inside safe zone (`mipmap-anydpi-v26/ic_launcher.xml` & `ic_launcher_round.xml`) so there is no white outer ring on any Android launcher shape.

---

## 4. Workflow to Make & Deploy Updates

1. **Edit `osudh24_app.html`** (single source of truth; serialize edits — do not edit in parallel).
2. **Syntax check inline JS** (extract `<script>` blocks and run `node --check`).
3. **Sync into live web host folder:**
   ```bash
   cp osudh24_app.html osudh24_android_demo.html
   cd /home/antigravity/osudh24-live
   python3 sync.py
   ```
   `sync.py` copies `osudh24_app.html` → `public/index.html`, swaps Tailwind CDN for `/tailwindcss.min.js`, injects synchronous `android-apk` detection + `<script src="/live-updater.js" defer>`, and writes a new `version.json` timestamp.
4. **Verify visually** with Playwright against a temporary local `node server.js` instance (remember `/tailwindcss.min.js` is root-relative, so use HTTP instead of `file://`).
5. **Deploy to Cloud Run** (for `airy-skill-stpdm` on the original account):
   ```bash
   CLOUDSDK_CORE_INTERACTIVE_UX_STYLE=OFF gcloud alpha run deploy osudh24 \
     --project=airy-skill-stpdm \
     --billing-project=airy-skill-stpdm \
     --source . \
     --no-build \
     --base-image=nodejs22 \
     --run-upload \
     --region=asia-east1 \
     --allow-unauthenticated \
     --max=1 \
     --no-cpu-boost \
     --labels=managed-by=antigravity \
     --quiet
   ```
   Installed Android phones running `Osudh24_Live_v1.5.1.apk` automatically detect the new `/version.json` on load, resume, or every 25s when visible, display *"Updating Osudh24..."*, and reload with the latest changes.
6. **Rebuild APK only when native Java/manifest/icon/offline-fallback changes are needed**, always signing with the same `out/debug.keystore`.

---

## 5. How to Resume on the Second Antigravity Account

Paste this into a new conversation on the second account (with Google Drive connected):

> *I'm continuing my **Osudh24** app project from another account. Please read `HANDOFF.md` and `CHAT_HISTORY.md` in this Google Drive folder: `<PASTE_DRIVE_FOLDER_LINK>`, download `osudh24_app.html`, `osudh24-live.zip`, `osudh24-android-source.zip`, and `osudh24_assets.zip` into the workspace, verify the live setup, and confirm you're ready to continue.*
