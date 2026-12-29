#!/usr/bin/env python3
"""Inject the original, price-free 1,578-test Osudh24 Diagnostics Hub into osudh24_app.html."""

import json
import os
import shutil

APP_PATH = "/Users/raj/.gemini/antigravity/scratch/Osudh24/Osudh24_Handoff/osudh24_app.html"
BAK_PATH = APP_PATH + ".bak_before_1578_labs"
CATALOG_PATH = "/Users/raj/.gemini/antigravity/scratch/Osudh24/osudh24_lab_catalog_1578.json"

if not os.path.exists(BAK_PATH):
    shutil.copy2(APP_PATH, BAK_PATH)
    print("Created backup:", BAK_PATH)

with open(APP_PATH, encoding="utf-8") as f:
    src = f.read()

cat_json = open(CATALOG_PATH, encoding="utf-8").read().strip()

# 1. Inject compact catalog constants right after CHECKUPS definition
target_after_checkups = """// ============================================================================
// MUTABLE STATE
// ============================================================================"""

if target_after_checkups not in src:
    raise RuntimeError("Could not find MUTABLE STATE marker")

catalog_js = f"""// ============================================================================
// OSUDH24 DIAGNOSTICS CATALOG — 1,578 ORIGINAL ENTRIES (PRICES ON REQUEST)
// Record format: [id, name, categoryIndex, typeCode(0=Test,1=Package,2=Clinic,3=Extended), markersCount, badgeIndex]
// ============================================================================
const OSUDH_LABS_DATA = {cat_json};
const LAB_CATEGORIES = OSUDH_LABS_DATA.categories;
const LAB_BADGES = OSUDH_LABS_DATA.badges;
const LAB_CATALOG = OSUDH_LABS_DATA.records;

"""

if "const OSUDH_LABS_DATA =" not in src:
    src = src.replace(target_after_checkups, catalog_js + target_after_checkups, 1)
    print("Injected OSUDH_LABS_DATA (1,578 tests)")

# 2. Add state fields for lab browsing & quote basket
state_target = '  vitalsTab: "book", // book | log'
state_replacement = '''  vitalsTab: "book", // book | log
  labQuery: "",
  labCat: 0, // 0 = All Diagnostics
  labType: "all", // all | 1 (packages) | 0 (tests) | 2 (clinic) | 3 (extended)
  labSort: "featured", // featured | az | za | markers
  labLetter: "", // "" or "A".."Z"
  labLimit: 24,
  labQuote: [], // array of lab IDs added for price quote request'''

if "labQuery:" not in src:
    if state_target not in src:
        raise RuntimeError("Could not find vitalsTab in state")
    src = src.replace(state_target, state_replacement, 1)
    print("Added lab state fields")

# 3. Hook floating Quote Basket bar into render()
cart_bar_target = '${showFloatingCart ? renderFloatingCartBar() : ""}'
cart_bar_replacement = '${showFloatingCart ? renderFloatingCartBar() : ""}\n      ${state.screen === "vitals" && state.vitalsTab === "book" && state.labQuote && state.labQuote.length > 0 ? renderLabQuoteBar() : ""}'
if "renderLabQuoteBar()" not in src:
    if cart_bar_target not in src:
        raise RuntimeError("Could not find renderFloatingCartBar hook")
    src = src.replace(cart_bar_target, cart_bar_replacement, 1)
    print("Hooked renderLabQuoteBar() into render()")

# 4. Replace renderVitals() block up to function renderBpChartSvg() with the brand-new creative Diagnostics Hub
start_marker = "function renderVitals() {"
end_marker = "function renderBpChartSvg() {"
si = src.find(start_marker)
ei = src.find(end_marker)
if si == -1 or ei == -1 or ei <= si:
    raise RuntimeError(f"Could not locate renderVitals..renderBpChartSvg ({si}, {ei})")

new_vitals_js = r'''function labIconSvg(kind, cls = "w-5 h-5") {
  const m = {
    flask: `<path d="M9 3h6m-5 0v5.5L4.8 18a2 2 0 0 0 1.7 3h11a2 2 0 0 0 1.7-3L14 8.5V3M7.5 14h9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
    shield: `<path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/><path d="M9 12l2 2 4-4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
    heart: `<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/>`,
    drop: `<path d="M12 3s6 6.7 6 11a6 6 0 0 1-12 0c0-4.3 6-11 6-11Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/>`,
    pulse: `<path d="M3 12h4l2.5-6 4 12 2.5-6H21" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
    sun: `<circle cx="12" cy="12" r="4" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>`,
    activity: `<path d="M4 17l5-5 4 4 7-9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
    sparkle: `<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/>`,
    lock: `<rect x="5" y="11" width="14" height="9" rx="2" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M8 11V8a4 4 0 0 1 8 0v3" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" fill="none"/>`,
    hospital: `<rect x="4" y="4" width="16" height="16" rx="3" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M12 8v8M8 12h8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>`,
    briefcase: `<rect x="3" y="7" width="18" height="13" rx="2" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" stroke="currentColor" stroke-width="1.8" fill="none"/>`,
    star: `<path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.9L12 16.4 6.8 19.2l1-5.9-4.3-4.1 5.9-.9L12 3Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"/>`,
    dna: `<path d="M7 3c0 5 10 5 10 9s-10 4-10 9M17 3c0 5-10 5-10 9s10 4 10 9M9 7h6M9 17h6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" fill="none"/>`,
    search: `<circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.9" fill="none"/><path d="M16 16l4 4" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>`,
    wa: `<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.7-1.2A9 9 0 1 0 12 3Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" fill="none"/><path d="M9.5 9.2c.2-.4.5-.4.8-.4h.6c.2 0 .4.2.5.4l.7 1.6c.1.2 0 .4-.1.6l-.5.6c.5.9 1.2 1.6 2.1 2.1l.6-.5c.2-.1.4-.2.6-.1l1.6.7c.2.1.4.3.4.5v.6c0 .3 0 .6-.4.8-.7.4-1.8.4-3.1-.2a8.2 8.2 0 0 1-3.9-3.9c-.6-1.3-.6-2.4-.2-3.1Z" fill="currentColor"/>`,
  };
  return `<svg viewBox="0 0 24 24" class="${cls}" aria-hidden="true">${m[kind] || m.flask}</svg>`;
}

function labEsc(s) {
  return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function getFilteredLabRecords() {
  const q = (state.labQuery || "").trim().toLowerCase();
  const catIdx = Number(state.labCat) || 0;
  const tp = state.labType;
  const lt = (state.labLetter || "").toUpperCase();

  let list = LAB_CATALOG.filter(r => {
    if (catIdx !== 0 && r[2] !== catIdx) return false;
    if (tp !== "all" && String(r[3]) !== String(tp)) return false;
    if (lt && r[1][0].toUpperCase() !== lt) return false;
    if (q) {
      const catName = (LAB_CATEGORIES[r[2]] && LAB_CATEGORIES[r[2]][0] || "").toLowerCase();
      if (!r[1].toLowerCase().includes(q) && !catName.includes(q) && !r[0].toLowerCase().includes(q)) return false;
    }
    return true;
  });

  if (state.labSort === "az") {
    list = list.slice().sort((a, b) => a[1].localeCompare(b[1]));
  } else if (state.labSort === "za") {
    list = list.slice().sort((a, b) => b[1].localeCompare(a[1]));
  } else if (state.labSort === "markers") {
    list = list.slice().sort((a, b) => (b[4] - a[4]) || a[1].localeCompare(b[1]));
  } else {
    // Featured order: Clinic Programs -> High-marker Packages -> Tests -> Extended
    list = list.slice().sort((a, b) => {
      const rank = t => (t === 2 ? 0 : t === 1 ? 1 : t === 0 ? 2 : 3);
      const d = rank(a[3]) - rank(b[3]);
      if (d !== 0) return d;
      if (a[3] === 1 && b[3] === 1) return (b[4] - a[4]) || a[1].localeCompare(b[1]);
      return a[1].localeCompare(b[1]);
    });
  }
  return list;
}

function getLabCounts() {
  let pkg = 0, tst = 0, cln = 0, ext = 0;
  for (let i = 0; i < LAB_CATALOG.length; i++) {
    const t = LAB_CATALOG[i][3];
    if (t === 1) pkg++;
    else if (t === 0) tst++;
    else if (t === 2) cln++;
    else ext++;
  }
  return { all: LAB_CATALOG.length, pkg, tst, cln, ext };
}

function getLabCatCounts() {
  const c = new Array(LAB_CATEGORIES.length).fill(0);
  c[0] = LAB_CATALOG.length;
  for (let i = 0; i < LAB_CATALOG.length; i++) {
    c[LAB_CATALOG[i][2]] = (c[LAB_CATALOG[i][2]] || 0) + 1;
  }
  return c;
}

function toggleLabQuote(id, ev) {
  if (ev && ev.stopPropagation) ev.stopPropagation();
  if (!Array.isArray(state.labQuote)) state.labQuote = [];
  const idx = state.labQuote.indexOf(id);
  if (idx >= 0) {
    state.labQuote.splice(idx, 1);
    showToast("Removed from Quote Basket");
  } else {
    state.labQuote.push(id);
    showToast("Added for price quote");
  }
  updateLabResultsDom();
  updateLabQuoteBarDom();
}

function onLabSearchInput(val) {
  state.labQuery = val;
  state.labLimit = 24;
  const clr = document.getElementById("lab-search-clear");
  if (clr) clr.classList.toggle("hidden", !val);
  updateLabResultsDom();
}

function clearLabSearch() {
  state.labQuery = "";
  state.labLimit = 24;
  const inp = document.getElementById("lab-search-input");
  if (inp) { inp.value = ""; inp.focus(); }
  const clr = document.getElementById("lab-search-clear");
  if (clr) clr.classList.add("hidden");
  updateLabResultsDom();
}

function setLabCategory(idx) {
  state.labCat = idx;
  state.labLetter = "";
  state.labLimit = 24;
  render();
}

function setLabType(tp) {
  state.labType = tp;
  state.labLimit = 24;
  render();
}

function setLabLetter(lt) {
  state.labLetter = state.labLetter === lt ? "" : lt;
  state.labLimit = 36;
  render();
}

function setLabSort(s) {
  state.labSort = s;
  state.labLimit = 24;
  updateLabResultsDom();
}

function loadMoreLabs(step = 36) {
  state.labLimit = (state.labLimit || 24) + step;
  updateLabResultsDom();
}

function resetAllLabFilters() {
  state.labQuery = "";
  state.labCat = 0;
  state.labType = "all";
  state.labLetter = "";
  state.labSort = "featured";
  state.labLimit = 24;
  render();
}

function renderLabCardCreative(r) {
  const [id, name, catIdx, tcode, markers, bcode] = r;
  const catMeta = LAB_CATEGORIES[catIdx] || LAB_CATEGORIES[0];
  const badge = LAB_BADGES[bcode] || "";
  const inQuote = Array.isArray(state.labQuote) && state.labQuote.includes(id);

  // Creative left spine & accent colors (non-copy-paste Osudh24 palette)
  const spine = tcode === 2 ? "#1e3a8a" : tcode === 1 ? "#f97316" : tcode === 0 ? "#2757bd" : "#94a3b8";
  const typeLabel = tcode === 2 ? "Clinic Program" : tcode === 1 ? "Health Panel" : tcode === 0 ? "Lab Test" : "Directory";
  const typeBg = tcode === 2 ? "#eef2ff" : tcode === 1 ? "#fff3ea" : tcode === 0 ? "#eef4ff" : "#f1f5f9";
  const typeFg = tcode === 2 ? "#1e3a8a" : tcode === 1 ? "#c2410c" : tcode === 0 ? "#1e40af" : "#475569";

  return `
    <div onclick="openLabDetailSheet('${id}')" class="relative bg-white rounded-2xl border border-[#e6ecf4] pl-3.5 pr-3 py-3 flex items-start justify-between gap-2.5 cursor-pointer active:scale-[0.99] transition shadow-[0_2px_10px_-6px_rgba(15,41,82,0.16)] overflow-hidden">
      <div class="absolute left-0 top-0 bottom-0 w-[4px]" style="background:${spine};"></div>
      <div class="flex-1 min-w-0">
        <div class="flex items-center flex-wrap gap-1.5 mb-1">
          <span class="px-1.5 py-[2px] rounded-md text-[9.5px] font-bold tracking-wide" style="background:${typeBg};color:${typeFg};">${typeLabel}</span>
          ${badge ? `<span class="px-1.5 py-[2px] rounded-md bg-[#fff3ea] text-[#c2410c] text-[9.5px] font-semibold">${labEsc(badge)}</span>` : ""}
        </div>
        <div class="text-[13.5px] font-semibold text-[#0f172a] leading-snug line-clamp-2">${labEsc(name)}</div>
        <div class="flex items-center flex-wrap gap-x-2 gap-y-0.5 text-[11px] text-[#64748b] mt-1">
          <span>${labEsc(catMeta[1])}</span>
          ${markers > 0 ? `<span>· <strong class="text-[#334155]">${markers}</strong> ${markers === 1 ? "Marker" : "Markers"}</span>` : ""}
          <span>· Home Pickup</span>
        </div>
        <div class="flex items-center gap-1.5 mt-2">
          <span class="inline-flex items-center gap-1 px-2 py-[3px] rounded-full bg-[#f8fafc] border border-[#e2e8f0] text-[10px] font-semibold text-[#475569]">
            <span class="w-1.5 h-1.5 rounded-full bg-[#f97316]"></span>
            Rate updating soon
          </span>
        </div>
      </div>
      <div class="flex flex-col items-end justify-between self-stretch shrink-0 gap-2">
        <button onclick="toggleLabQuote('${id}', event)" class="px-3 py-1.5 rounded-xl text-[11.5px] font-bold cursor-pointer transition whitespace-nowrap ${inQuote ? "bg-[#2757bd] text-white shadow-sm" : "bg-[#fff3ea] text-[#c2410c] border border-[#fed7aa] hover:bg-[#ffedd5]"}">
          ${inQuote ? "✓ Added" : "+ Quote"}
        </button>
        <span class="text-[10.5px] font-semibold text-[#2757bd]">Details ›</span>
      </div>
    </div>
  `;
}

function renderLabResultsInner() {
  const list = getFilteredLabRecords();
  const shown = list.slice(0, state.labLimit || 24);
  const rem = list.length - shown.length;

  if (!list.length) {
    return `
      <div class="bg-[#f8fafd] border border-dashed border-[#cbd5e1] rounded-2xl p-6 text-center">
        <div class="w-11 h-11 rounded-2xl bg-[#eef4ff] text-[#2757bd] flex items-center justify-center mx-auto mb-2.5">${labIconSvg("search", "w-5 h-5")}</div>
        <div class="text-[14px] font-bold text-[#0f172a]">No matching test found</div>
        <p class="text-[11.5px] text-[#64748b] mt-1">Try another keyword or clear your filters to browse all 1,578 diagnostics.</p>
        <button onclick="resetAllLabFilters()" class="mt-3 px-4 py-2 rounded-xl bg-[#2757bd] text-white text-[12px] font-bold cursor-pointer">Show All 1,578 Tests</button>
      </div>
    `;
  }

  return `
    <div class="space-y-2.5">
      ${shown.map(renderLabCardCreative).join("")}
    </div>
    ${rem > 0 ? `
      <div class="mt-4 bg-[#f8fafd] border border-[#e2e8f0] rounded-2xl p-3 text-center">
        <div class="text-[11.5px] text-[#475569] mb-2">Showing <strong>${shown.length}</strong> of <strong>${list.length.toLocaleString()}</strong> tests</div>
        <div class="flex items-center justify-center gap-2">
          <button onclick="loadMoreLabs(36)" class="px-4 py-2 rounded-xl bg-[#2757bd] hover:bg-[#1e40af] text-white text-[12px] font-bold cursor-pointer transition">Load ${Math.min(36, rem)} More</button>
          ${rem > 36 ? `<button onclick="loadMoreLabs(120)" class="px-3.5 py-2 rounded-xl border border-[#cbd5e1] bg-white text-[#1e40af] text-[12px] font-semibold cursor-pointer">+120</button>` : ""}
        </div>
      </div>
    ` : `
      <div class="text-center text-[11px] text-[#64748b] mt-3 py-2">All ${list.length.toLocaleString()} matching tests displayed</div>
    `}
  `;
}

function updateLabResultsDom() {
  const wrap = document.getElementById("lab-results-wrap");
  if (wrap) wrap.innerHTML = renderLabResultsInner();
  const pill = document.getElementById("lab-count-pill");
  if (pill) {
    const cnt = getFilteredLabRecords().length;
    pill.textContent = `${cnt.toLocaleString()} Shown`;
  }
}

function renderLabQuoteBar() {
  const q = Array.isArray(state.labQuote) ? state.labQuote : [];
  if (!q.length) return "";
  return `
    <div id="lab-quote-bar" class="shrink-0 bg-[#1e3a8a] text-white px-4 py-2.5 flex items-center justify-between gap-3 border-t border-white/15 shadow-[0_-6px_18px_rgba(15,23,42,0.18)]">
      <div class="min-w-0">
        <div class="text-[12.5px] font-bold leading-tight">${q.length} ${q.length === 1 ? "Test" : "Tests"} in Quote Basket</div>
        <div class="text-[10px] text-[#dbeafe] truncate">Tap to get exact rates via WhatsApp or Call</div>
      </div>
      <button onclick="openLabQuoteSheet()" class="px-3.5 py-1.5 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[12px] font-bold shrink-0 cursor-pointer transition">Ask Rates ›</button>
    </div>
  `;
}

function updateLabQuoteBarDom() {
  const existing = document.getElementById("lab-quote-bar");
  const nav = document.querySelector("#app-body > nav");
  if (!state.labQuote || !state.labQuote.length) {
    if (existing) existing.remove();
    return;
  }
  const html = renderLabQuoteBar();
  if (existing) {
    existing.outerHTML = html;
  } else if (nav) {
    nav.insertAdjacentHTML("beforebegin", html);
  } else {
    render();
  }
}

function openLabDetailSheet(id) {
  const r = LAB_CATALOG.find(x => x[0] === id);
  if (!r) return;
  const [rid, name, catIdx, tcode, markers, bcode] = r;
  const catMeta = LAB_CATEGORIES[catIdx] || LAB_CATEGORIES[0];
  const badge = LAB_BADGES[bcode] || "";
  const inQuote = Array.isArray(state.labQuote) && state.labQuote.includes(rid);
  const typeLabel = tcode === 2 ? "Clinic Preventive Program" : tcode === 1 ? "Curated Health Panel" : tcode === 0 ? "Individual Lab Test" : "Extended Specialty Test";

  const nl = name.toLowerCase();
  const fastingHint = (nl.includes("fasting") || nl.includes("lipid") || nl.includes("full body") || nl.includes("complete vitality") || nl.includes("homa") || nl.includes("fbs") || nl.includes("insulin"))
    ? "8–12 hrs overnight fasting usually advised (plain water allowed)."
    : "No special fasting usually needed unless advised by your doctor.";
  const sampleHint = nl.includes("urine") ? "Urine sample container"
    : nl.includes("stool") ? "Sterile stool container"
    : (nl.includes("swab") || nl.includes("covid") || nl.includes("rtpcr") || nl.includes("rt-pcr")) ? "Nasal / throat swab"
    : nl.includes("sputum") ? "Sterile sputum cup"
    : "Safe venous blood draw";

  const waMsg = encodeURIComponent(`Hello Osudh24, please share the latest price and home collection slot for:\n• ${name}${markers > 0 ? ` (${markers} markers)` : ""}`);

  openSheet(`
    <div class="bg-white rounded-t-[28px] p-5 anim-slide-up max-h-[86vh] overflow-y-auto">
      <div class="w-10 h-1 rounded-full bg-[#cbd5e1] mx-auto mb-3"></div>
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <div class="flex items-center flex-wrap gap-1.5 mb-1.5">
            <span class="px-2 py-0.5 rounded-md bg-[#eef4ff] text-[#1e40af] text-[10px] font-bold">${typeLabel}</span>
            <span class="px-2 py-0.5 rounded-md bg-[#f1f5f9] text-[#475569] text-[10px] font-semibold">${labEsc(catMeta[0])}</span>
            ${badge ? `<span class="px-2 py-0.5 rounded-md bg-[#fff3ea] text-[#c2410c] text-[10px] font-bold">${labEsc(badge)}</span>` : ""}
          </div>
          <h3 class="text-[16px] font-extrabold text-[#0f172a] leading-snug">${fmtHeading(name)}</h3>
        </div>
        <button onclick="closeSheet()" class="p-1.5 rounded-full bg-[#f1f5f9] text-[#334155] cursor-pointer shrink-0">${iconSvg("close", "w-4 h-4")}</button>
      </div>

      <div class="grid grid-cols-3 gap-2 mt-4">
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Markers</div>
          <div class="text-[13px] font-extrabold text-[#1e3a8a] mt-0.5">${markers > 0 ? markers : "Check"}</div>
        </div>
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Sample</div>
          <div class="text-[10.5px] font-bold text-[#0f172a] mt-0.5 leading-tight">${sampleHint.split(" ").slice(0, 2).join(" ")}</div>
        </div>
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Collection</div>
          <div class="text-[10.5px] font-bold text-[#c2410c] mt-0.5 leading-tight">${tcode === 2 ? "Clinic Visit" : "Home Pickup"}</div>
        </div>
      </div>

      <div class="mt-3.5 bg-[#f8fafd] border border-[#e6ecf4] rounded-2xl p-3 space-y-2 text-[12px] text-[#334155]">
        <div><strong class="text-[#0f172a]">About this screening:</strong> Carefully processed through Osudh24 partner diagnostic labs with digital reports delivered straight to your phone.</div>
        <div><strong class="text-[#0f172a]">Preparation guide:</strong> ${fastingHint}</div>
        <div><strong class="text-[#0f172a]">Sample type:</strong> ${sampleHint} · Ref ID: <span class="font-mono text-[10.5px] text-[#64748b]">${rid}</span></div>
      </div>

      <div class="mt-3.5 rounded-2xl bg-[#fff3ea] border border-[#fed7aa] p-3 flex items-center justify-between gap-2">
        <div>
          <div class="text-[11px] font-extrabold text-[#c2410c] uppercase tracking-wider">Pricing Updating Soon</div>
          <div class="text-[11.5px] text-[#7c2d12] mt-0.5">Exact partner rate will be added shortly. Ask our lab desk for today's best price.</div>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-2 mt-4">
        <a href="https://wa.me/919242427072?text=${waMsg}" target="_blank" class="py-2.5 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[12.5px] font-bold flex items-center justify-center gap-1.5 no-underline">
          ${labIconSvg("wa", "w-4 h-4")} Ask on WhatsApp
        </a>
        <a href="tel:+919242427072" class="py-2.5 rounded-xl border border-[#2757bd] text-[#2757bd] hover:bg-[#eef4ff] text-[12.5px] font-bold flex items-center justify-center gap-1.5 no-underline">
          ${iconSvg("phone", "w-4 h-4")} Call Lab Desk
        </a>
      </div>

      <button onclick="toggleLabQuote('${rid}');closeSheet();" class="w-full mt-2.5 py-2.5 rounded-xl text-[12.5px] font-bold cursor-pointer transition ${inQuote ? "bg-[#f1f5f9] text-[#334155]" : "bg-[#2757bd] text-white"}">
        ${inQuote ? "Remove from Quote Basket" : "+ Add to Quote Basket"}
      </button>
    </div>
  `);
}

function openLabQuoteSheet() {
  const q = Array.isArray(state.labQuote) ? state.labQuote : [];
  const items = q.map(id => LAB_CATALOG.find(x => x[0] === id)).filter(Boolean);
  const waList = items.map((r, i) => `${i + 1}. ${r[1]}${r[4] > 0 ? ` (${r[4]} markers)` : ""}`).join("\n");
  const waHref = `https://wa.me/919242427072?text=${encodeURIComponent(`Hello Osudh24, please share prices and home collection availability for:\n${waList}`)}`;

  openSheet(`
    <div class="bg-white rounded-t-[28px] p-5 anim-slide-up max-h-[85vh] overflow-y-auto">
      <div class="flex items-center justify-between mb-3">
        <div>
          <h3 class="text-[16px] font-extrabold text-[#0f172a]">${fmtHeading("Your Lab Quote Basket")}</h3>
          <p class="text-[11px] text-[#64748b]">${items.length} ${items.length === 1 ? "test" : "tests"} selected · Prices shared on WhatsApp/Call</p>
        </div>
        <button onclick="closeSheet()" class="p-1.5 rounded-full bg-[#f1f5f9] cursor-pointer">${iconSvg("close", "w-4 h-4")}</button>
      </div>
      ${items.length ? `
        <div class="divide-y divide-[#edf1f6] max-h-[42vh] overflow-y-auto mb-4">
          ${items.map(r => `
            <div class="py-2.5 flex items-center justify-between gap-2">
              <div class="min-w-0">
                <div class="text-[12.5px] font-semibold text-[#0f172a] truncate">${labEsc(r[1])}</div>
                <div class="text-[10.5px] text-[#64748b]">${labEsc(LAB_CATEGORIES[r[2]][1])}${r[4] > 0 ? ` · ${r[4]} markers` : ""}</div>
              </div>
              <button onclick="state.labQuote=state.labQuote.filter(x=>x!=='${r[0]}');updateLabResultsDom();updateLabQuoteBarDom();openLabQuoteSheet();" class="px-2 py-1 rounded-lg bg-[#f1f5f9] text-[#64748b] text-[10.5px] font-semibold cursor-pointer shrink-0">Remove</button>
            </div>
          `).join("")}
        </div>
        <a href="${waHref}" target="_blank" class="w-full py-3 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[13px] font-bold flex items-center justify-center gap-2 no-underline mb-2">
          ${labIconSvg("wa", "w-4 h-4")} Send ${items.length} Tests on WhatsApp
        </a>
        <div class="grid grid-cols-2 gap-2">
          <a href="tel:+919242427072" class="py-2.5 rounded-xl border border-[#2757bd] text-[#2757bd] text-[12px] font-bold flex items-center justify-center gap-1.5 no-underline">
            Call +91 92424 27072
          </a>
          <button onclick="state.labQuote=[];closeSheet();updateLabResultsDom();updateLabQuoteBarDom();" class="py-2.5 rounded-xl border border-[#cbd5e1] text-[#64748b] text-[12px] font-semibold cursor-pointer">Clear Basket</button>
        </div>
      ` : `<div class="py-6 text-center text-[13px] text-[#64748b]">No tests selected yet.</div>`}
    </div>
  `);
}

// ============================================================================
// 5. OSUDH24 DIAGNOSTICS HUB (1,578 TESTS — NO PRICES YET) + BP & VITALS LOG
// ============================================================================
function renderVitals() {
  const last = state.bpLogs[state.bpLogs.length - 1];
  const bpStatus = last.sys >= 140 || last.dia >= 90
    ? { label: "High BP", bg: "#fee2e2", fg: "#dc2626" }
    : last.sys >= 120 || last.dia >= 80
    ? { label: "Elevated", bg: "#fef3c7", fg: "#b45309" }
    : { label: "Normal", bg: "#fff3ea", fg: "#ea580c" };

  const counts = getLabCounts();
  const catCounts = getLabCatCounts();
  const filteredTotal = getFilteredLabRecords().length;
  const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");

  return `
    <div class="sticky top-0 z-20 bg-white/95 backdrop-blur-sm border-b border-[#edf1f6] px-4 pt-3.5 pb-2.5">
      <div class="flex items-center justify-between gap-2">
        <div>
          <div class="text-[10.5px] text-[#64748b]">Home › <span class="text-[#2757bd] font-semibold">Diagnostics &amp; Labs</span></div>
          <h2 class="text-[18.5px] font-bold text-[#0f172a] tracking-tight leading-tight">${fmtHeading("Osudh24 Diagnostics")}</h2>
        </div>
        <span id="lab-count-pill" class="px-2.5 py-1 rounded-full bg-[#eef4ff] text-[#1e40af] text-[10.5px] font-bold shrink-0">${filteredTotal.toLocaleString()} Shown</span>
      </div>

      <div class="grid grid-cols-2 gap-1.5 mt-2.5 bg-[#f1f5f9] p-1 rounded-xl">
        <button onclick="state.vitalsTab='book';render();" class="py-1.5 rounded-lg text-[12px] font-semibold cursor-pointer transition ${state.vitalsTab==='book' ? 'bg-white text-[#2757bd] shadow-sm' : 'text-[#64748b]'}">Lab Tests (${counts.all.toLocaleString()})</button>
        <button onclick="state.vitalsTab='log';render();" class="py-1.5 rounded-lg text-[12px] font-semibold cursor-pointer transition ${state.vitalsTab==='log' ? 'bg-white text-[#2757bd] shadow-sm' : 'text-[#64748b]'}">${t("vitalsTabLog")}</button>
      </div>

      ${state.vitalsTab === "book" ? `
        <div class="relative mt-2.5">
          <span class="absolute left-3 top-1/2 -translate-y-1/2 text-[#64748b] pointer-events-none">${labIconSvg("search", "w-4 h-4")}</span>
          <input id="lab-search-input" type="text" value="${labEsc(state.labQuery)}" oninput="onLabSearchInput(this.value)" placeholder="Search 1,578 tests (CBC, Thyroid, Vitamin D, Allergy...)" class="w-full h-10 pl-9 pr-8 rounded-xl bg-[#f8fafd] border border-[#dbe4f0] focus:border-[#2757bd] focus:bg-white text-[12.5px] text-[#0f172a] outline-none transition" />
          <button id="lab-search-clear" onclick="clearLabSearch()" class="absolute right-2.5 top-1/2 -translate-y-1/2 w-5 h-5 rounded-full bg-[#e2e8f0] text-[#475569] text-[11px] font-bold flex items-center justify-center cursor-pointer ${state.labQuery ? "" : "hidden"}">×</button>
        </div>
      ` : ""}
    </div>

    <div class="bg-white px-4 pt-3.5 pb-28 space-y-4">
      ${state.vitalsTab === "book" ? `
        <!-- Creative Osudh24 Diagnostics Hero -->
        <div class="relative rounded-2xl p-4 text-white overflow-hidden" style="background:linear-gradient(135deg,#1e3a8a 0%,#2757bd 68%,#3b6fd8 100%);">
          <div class="absolute -right-8 -top-8 w-28 h-28 rounded-full" style="background:rgba(249,115,22,0.28);"></div>
          <div class="absolute right-6 -bottom-10 w-24 h-24 rounded-full" style="background:rgba(255,255,255,0.08);"></div>
          <div class="relative">
            <h3 class="text-[16px] font-extrabold leading-tight">${fmtHeading("Smart Doorstep Diagnostics")}</h3>
            <p class="text-[11.5px] text-[#dbeafe] mt-1 leading-snug">Explore <strong class="text-white">1,578</strong> lab tests, health panels &amp; specialty checks. Individual rates are being finalized — tap any test to request today's quote.</p>
            <div class="grid grid-cols-2 gap-2 mt-3">
              <button onclick="openRxUploadSheet()" class="py-2 px-3 rounded-xl bg-white text-[#1e3a8a] text-[11.5px] font-bold cursor-pointer shadow-sm">Upload Lab Rx</button>
              <a href="tel:+919242427072" class="py-2 px-3 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[11.5px] font-bold flex items-center justify-center gap-1 no-underline">Call for Rates</a>
            </div>
          </div>
        </div>

        <!-- Compact Value Strip (Original Osudh24 Style) -->
        <div class="grid grid-cols-3 gap-2">
          <div class="rounded-xl bg-[#f0f5ff] border border-[#dbe7fc] p-2.5 text-center">
            <div class="text-[#2757bd] flex justify-center mb-1">${labIconSvg("drop", "w-4 h-4")}</div>
            <div class="text-[10.5px] font-bold text-[#0f172a] leading-tight">Home Sample Pickup</div>
          </div>
          <div class="rounded-xl bg-[#fff3ea] border border-[#fed7aa] p-2.5 text-center">
            <div class="text-[#ea580c] flex justify-center mb-1">${labIconSvg("shield", "w-4 h-4")}</div>
            <div class="text-[10.5px] font-bold text-[#0f172a] leading-tight">Digital Lab Reports</div>
          </div>
          <div class="rounded-xl bg-[#f8fafd] border border-[#e2e8f0] p-2.5 text-center">
            <div class="text-[#1e3a8a] flex justify-center mb-1">${labIconSvg("pulse", "w-4 h-4")}</div>
            <div class="text-[10.5px] font-bold text-[#0f172a] leading-tight">Rates Coming Soon</div>
          </div>
        </div>

        <!-- Interactive Category Deck -->
        <div>
          <div class="flex items-center justify-between mb-2">
            <h3 class="text-[14.5px] font-bold text-[#0f172a]">${fmtHeading("Browse by Health Focus")}</h3>
            ${state.labCat !== 0 ? `<button onclick="setLabCategory(0)" class="text-[11px] font-semibold text-[#2757bd] cursor-pointer">View All</button>` : `<span class="text-[10.5px] text-[#64748b]">${LAB_CATEGORIES.length - 1} groups</span>`}
          </div>
          <div class="flex gap-2 overflow-x-auto no-scrollbar pb-1 -mx-4 px-4">
            ${LAB_CATEGORIES.map((cat, idx) => {
              const cnt = catCounts[idx] || 0;
              if (idx !== 0 && cnt === 0) return "";
              const active = state.labCat === idx;
              return `
                <button onclick="setLabCategory(${idx})" class="w-[74px] shrink-0 flex flex-col items-center p-2 rounded-2xl border cursor-pointer transition ${active ? "bg-[#eef4ff] border-[#2757bd] shadow-[0_3px_10px_-4px_rgba(39,87,189,0.45)]" : "bg-white border-[#e6ecf4] hover:border-[#cbd5e1]"}">
                  <div class="w-9 h-9 rounded-xl flex items-center justify-center mb-1" style="background:${active ? "#2757bd" : "#f8fafd"};color:${active ? "#ffffff" : cat[3]};">
                    ${labIconSvg(cat[2], "w-4 h-4")}
                  </div>
                  <div class="text-[9.5px] font-bold text-[#0f172a] leading-tight text-center line-clamp-2 min-h-[23px]">${cat[1]}</div>
                  <div class="text-[8.5px] font-semibold text-[#64748b] mt-0.5">${cnt}</div>
                </button>
              `;
            }).join("")}
          </div>
        </div>

        <!-- Type Filter Tabs + Sort -->
        <div class="space-y-2">
          <div class="flex gap-1.5 overflow-x-auto no-scrollbar -mx-4 px-4">
            ${[
              ["all", `All (${counts.all.toLocaleString()})`],
              ["1", `Panels (${counts.pkg})`],
              ["0", `Tests (${counts.tst})`],
              ["2", `Clinic (${counts.cln})`],
              ["3", `Extended (${counts.ext})`],
            ].map(([k, lbl]) => `
              <button onclick="setLabType('${k}')" class="shrink-0 px-3 py-1.5 rounded-full text-[11px] font-bold border cursor-pointer transition ${state.labType === k ? "bg-[#2757bd] border-[#2757bd] text-white" : "bg-white border-[#dbe4f0] text-[#475569]"}">${lbl}</button>
            `).join("")}
          </div>

          <!-- A-Z Quick Jump Ribbon -->
          <div class="flex gap-1 overflow-x-auto no-scrollbar -mx-4 px-4 pb-0.5">
            <button onclick="setLabLetter('')" class="shrink-0 px-2 py-1 rounded-md text-[10px] font-bold cursor-pointer ${!state.labLetter ? "bg-[#f97316] text-white" : "bg-[#f1f5f9] text-[#475569]"}">A–Z</button>
            ${letters.map(l => `
              <button onclick="setLabLetter('${l}')" class="shrink-0 w-6 py-1 rounded-md text-[10px] font-bold cursor-pointer ${state.labLetter === l ? "bg-[#f97316] text-white" : "bg-[#f8fafd] text-[#475569] border border-[#e6ecf4]"}">${l}</button>
            `).join("")}
          </div>

          <div class="flex items-center justify-between pt-1">
            <div class="text-[12.5px] font-bold text-[#0f172a]">${fmtHeading(state.labCat === 0 ? "Complete Lab Directory" : LAB_CATEGORIES[state.labCat][0])}</div>
            <select onchange="setLabSort(this.value)" class="h-7 px-2 rounded-lg border border-[#dbe4f0] bg-white text-[11px] font-semibold text-[#334155] outline-none">
              <option value="featured" ${state.labSort === "featured" ? "selected" : ""}>Sort: Featured</option>
              <option value="az" ${state.labSort === "az" ? "selected" : ""}>Sort: A → Z</option>
              <option value="za" ${state.labSort === "za" ? "selected" : ""}>Sort: Z → A</option>
              <option value="markers" ${state.labSort === "markers" ? "selected" : ""}>Sort: Most Markers</option>
            </select>
          </div>
        </div>

        <!-- Dynamic Results Container -->
        <div id="lab-results-wrap">${renderLabResultsInner()}</div>

        <!-- Pricing Note Footer -->
        <div class="rounded-2xl bg-[#f8fafd] border border-[#e6ecf4] p-3 text-[11px] text-[#475569] leading-relaxed">
          <strong class="text-[#0f172a]">Need doorstep BP check or urgent lab pricing?</strong> Call or WhatsApp <a href="tel:+919242427072" class="text-[#2757bd] font-bold no-underline">+91 92424 27072</a>. We are rolling out transparent partner rates step by step across all 1,578 diagnostics.
        </div>
      ` : `
        <!-- Live Vitals Summary (Clean Pure-White Spacing) -->
        <div class="grid grid-cols-2 gap-3">
          <div class="bg-white rounded-2xl p-4 border border-[#edf1f6]">
            <div class="flex items-center justify-between gap-1">
              <span class="text-[11.5px] font-semibold text-[#64748b]">${t("bpLabel")}</span>
              <span class="px-2 py-0.5 rounded-full text-[9.5px] font-bold" style="background:${bpStatus.bg};color:${bpStatus.fg};">${bpStatus.label}</span>
            </div>
            <div class="text-[22px] font-extrabold text-[#111827] mt-1.5 tab-num leading-none">${last.sys}/${last.dia}</div>
            <div class="text-[11px] text-[#6b7280] mt-1.5">mmHg · ${last.date}</div>
          </div>
          <div class="bg-white rounded-2xl p-4 border border-[#edf1f6]">
            <div class="flex items-center justify-between gap-1">
              <span class="text-[11.5px] font-semibold text-[#64748b]">${t("sugarLabel")}</span>
              <span class="px-2 py-0.5 rounded-full bg-[#fff3ea] text-[#ea580c] text-[9.5px] font-bold">Fasting</span>
            </div>
            <div class="text-[22px] font-extrabold text-[#111827] mt-1.5 tab-num leading-none">${last.sugar}</div>
            <div class="text-[11px] text-[#6b7280] mt-1.5">mg/dL · Pulse ${last.pulse}</div>
          </div>
        </div>

        <!-- Inline SVG BP Trend Chart -->
        <div class="bg-white rounded-2xl p-4 border border-[#edf1f6]">
          <div class="flex items-center justify-between mb-2.5">
            <h3 class="text-[13.5px] font-bold text-[#111827]">${fmtHeading(t("bpTrendTitle"))}</h3>
            <div class="flex items-center gap-2.5 text-[10.5px] font-medium text-[#64748b]">
              <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-[#1e40af]"></span>Sys</span>
              <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-[#f97316]"></span>Dia</span>
            </div>
          </div>
          ${renderBpChartSvg()}
        </div>

        <!-- Log New Reading Form -->
        <div class="pt-4 border-t border-[#edf1f6] space-y-3">
          <h3 class="text-[14.5px] font-bold text-[#111827]">${fmtHeading(t("logNewTitle"))}</h3>
          <div class="grid grid-cols-3 gap-2.5">
            <div>
              <label class="text-[11px] font-semibold text-[#64748b]">Systolic</label>
              <input id="log-sys" type="number" placeholder="120" value="122" class="w-full mt-1 h-10 px-3 rounded-xl bg-[#f4f6f9] border border-[#e3eaf3] focus:border-[#1e40af] focus:bg-white text-[13.5px] font-bold text-[#111827] outline-none tab-num" />
            </div>
            <div>
              <label class="text-[11px] font-semibold text-[#64748b]">Diastolic</label>
              <input id="log-dia" type="number" placeholder="80" value="80" class="w-full mt-1 h-10 px-3 rounded-xl bg-[#f4f6f9] border border-[#e3eaf3] focus:border-[#1e40af] focus:bg-white text-[13.5px] font-bold text-[#111827] outline-none tab-num" />
            </div>
            <div>
              <label class="text-[11px] font-semibold text-[#64748b]">Sugar (mg)</label>
              <input id="log-sug" type="number" placeholder="98" value="100" class="w-full mt-1 h-10 px-3 rounded-xl bg-[#f4f6f9] border border-[#e3eaf3] focus:border-[#1e40af] focus:bg-white text-[13.5px] font-bold text-[#111827] outline-none tab-num" />
            </div>
          </div>
          <button onclick="addBpReading()" class="btn-blue w-full py-3 rounded-xl text-[13px] font-bold cursor-pointer">${t("saveReadingBtn")}</button>
          <button onclick="openCheckupBooking('c1')" class="w-full py-2.5 rounded-xl border border-[#1e40af] text-[#1e40af] hover:bg-[#eef4fc] text-[12.5px] font-semibold cursor-pointer transition">${t("needNurseBtn")}</button>
        </div>

        <!-- Recent History -->
        <div class="pt-4 border-t border-[#edf1f6] space-y-1">
          <h3 class="text-[14.5px] font-bold text-[#111827] mb-2">${fmtHeading(t("recentReadings"))}</h3>
          <div class="divide-y divide-[#edf1f6]">
            ${state.bpLogs.slice().reverse().map(r => `
              <div class="flex items-center justify-between text-[13px] py-3 tab-num">
                <span class="text-[#64748b] font-medium">${r.date}</span>
                <span class="font-bold text-[#1e40af]">${r.sys}/${r.dia} mmHg</span>
                <span class="text-[#ea580c] font-semibold">${r.sugar} mg/dL</span>
              </div>
            `).join("")}
          </div>
        </div>
      `}
    </div>
  `;
}

'''

src = src[:si] + new_vitals_js + src[ei:]
print("Replaced renderVitals() with original 1,578-test Diagnostics Hub")

with open(APP_PATH, "w", encoding="utf-8") as f:
    f.write(src)

print(f"Updated {APP_PATH} ({len(src):,} chars)")
