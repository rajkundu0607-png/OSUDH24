#!/usr/bin/env python3
"""Replace the Lab Tests screen cleanly from backup with the 1,012-test, 22-category Sushrusha catalog."""

import os

BAK_PATH = "/Users/raj/.gemini/antigravity/scratch/Osudh24/Osudh24_Handoff/osudh24_app.html.bak_before_1578_labs"
APP_PATH = "/Users/raj/.gemini/antigravity/scratch/Osudh24/Osudh24_Handoff/osudh24_app.html"
CAT_JSON_PATH = "/Users/raj/.gemini/antigravity/scratch/Osudh24/sushrusha_categorized_catalog.json"

with open(BAK_PATH, encoding="utf-8") as f:
    src = f.read()

cat_json = open(CAT_JSON_PATH, encoding="utf-8").read().strip()

# 1. Inject Sushrusha categorized dataset cleanly after CHECKUPS
target_after_checkups = """// ============================================================================
// MUTABLE STATE
// ============================================================================"""
assert target_after_checkups in src, "MUTABLE STATE marker missing"

catalog_js = f"""// ============================================================================
// OSUDH24 DIAGNOSTICS CATALOG — 1,012 VERIFIED RETAIL TESTS (22 CATEGORIES)
// Record format: [id, fullName, categoryIndex, priceInr, vial, reportDays]
// ============================================================================
const LAB_DATA = {cat_json};
const LAB_CATEGORIES = LAB_DATA.categories;
const LAB_CATALOG = LAB_DATA.records;

"""
src = src.replace(target_after_checkups, catalog_js + target_after_checkups, 1)

# 2. Add clean state fields
state_target = '  vitalsTab: "book", // book | log'
state_repl = '''  vitalsTab: "book", // book | log
  labView: "cats", // cats | cat | all
  labActiveCat: 0,
  labQuery: "",
  labSort: "featured", // featured | az | price_asc | price_desc | tat
  labLetter: "",
  labLimit: 30,
  labBasket: [], // array of test IDs'''
assert state_target in src, "vitalsTab state field missing"
src = src.replace(state_target, state_repl, 1)

# 3. Hook floating Lab Basket bar above Bottom Nav
cart_hook = '${showFloatingCart ? renderFloatingCartBar() : ""}'
assert cart_hook in src, "floating cart hook missing"
src = src.replace(
    cart_hook,
    cart_hook + '\n      ${state.screen === "vitals" && state.vitalsTab === "book" && state.labBasket && state.labBasket.length > 0 ? renderLabBasketBar() : ""}',
    1
)

# 4. Also update _lastRenderKey for vitals so switching categories resets scroll cleanly to top!
rk_target = '''        : state.screen === "vitals"
          ? `vitals:${state.vitalsTab}`'''
rk_repl = '''        : state.screen === "vitals"
          ? `vitals:${state.vitalsTab}:${state.labView}:${state.labActiveCat}`'''
assert rk_target in src, "_lastRenderKey vitals target missing"
src = src.replace(rk_target, rk_repl, 1)

# 5. Replace renderVitals() .. renderBpChartSvg() with the new Category-First Diagnostics UI
si = src.find("function renderVitals() {")
ei = src.find("function renderBpChartSvg() {")
assert si != -1 and ei > si, "renderVitals markers missing"

new_js = r'''function labIconSvg(kind, cls = "w-5 h-5") {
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
    briefcase: `<rect x="3" y="7" width="18" height="13" rx="2" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" stroke="currentColor" stroke-width="1.8" fill="none"/>`,
    dna: `<path d="M7 3c0 5 10 5 10 9s-10 4-10 9M17 3c0 5-10 5-10 9s10 4 10 9M9 7h6M9 17h6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" fill="none"/>`,
    search: `<circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.9" fill="none"/><path d="M16 16l4 4" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>`,
    back: `<path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`,
    wa: `<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.7-1.2A9 9 0 1 0 12 3Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" fill="none"/><path d="M9.5 9.2c.2-.4.5-.4.8-.4h.6c.2 0 .4.2.5.4l.7 1.6c.1.2 0 .4-.1.6l-.5.6c.5.9 1.2 1.6 2.1 2.1l.6-.5c.2-.1.4-.2.6-.1l1.6.7c.2.1.4.3.4.5v.6c0 .3 0 .6-.4.8-.7.4-1.8.4-3.1-.2a8.2 8.2 0 0 1-3.9-3.9c-.6-1.3-.6-2.4-.2-3.1Z" fill="currentColor"/>`,
  };
  return `<svg viewBox="0 0 24 24" class="${cls}" aria-hidden="true">${m[kind] || m.flask}</svg>`;
}

function labEsc(s) {
  return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function fmtLabDays(days) {
  if (days === 0) return "Same Day";
  if (days === 1) return "1 Day";
  return `${days} Days`;
}

function getLabCategoryCounts() {
  const c = new Array(LAB_CATEGORIES.length).fill(0);
  for (let i = 0; i < LAB_CATALOG.length; i++) {
    c[LAB_CATALOG[i][2]] = (c[LAB_CATALOG[i][2]] || 0) + 1;
  }
  return c;
}

function getFilteredLabs() {
  const q = (state.labQuery || "").trim().toLowerCase();
  const inCat = state.labView === "cat" && !q;
  const lt = (!q && state.labView === "all") ? (state.labLetter || "").toUpperCase() : "";

  let list = LAB_CATALOG.filter(r => {
    if (inCat && r[2] !== state.labActiveCat) return false;
    if (lt && r[1][0].toUpperCase() !== lt) return false;
    if (q) {
      const catName = (LAB_CATEGORIES[r[2]] && LAB_CATEGORIES[r[2]][0] || "").toLowerCase();
      const vial = (r[4] || "").toLowerCase();
      if (!r[1].toLowerCase().includes(q) && !catName.includes(q) && !vial.includes(q)) return false;
    }
    return true;
  });

  if (state.labSort === "az") {
    list = list.slice().sort((a, b) => a[1].localeCompare(b[1]));
  } else if (state.labSort === "price_asc") {
    list = list.slice().sort((a, b) => (a[3] - b[3]) || a[1].localeCompare(b[1]));
  } else if (state.labSort === "price_desc") {
    list = list.slice().sort((a, b) => (b[3] - a[3]) || a[1].localeCompare(b[1]));
  } else if (state.labSort === "tat") {
    list = list.slice().sort((a, b) => (a[5] - b[5]) || (a[3] - b[3]));
  } else {
    // Featured: Same-day & popular tests first within category/list
    list = list.slice().sort((a, b) => (a[5] - b[5]) || a[1].localeCompare(b[1]));
  }
  return list;
}

function openLabCategory(idx) {
  state.labActiveCat = idx;
  state.labView = "cat";
  state.labQuery = "";
  state.labLetter = "";
  state.labLimit = 30;
  state.labSort = "featured";
  render();
}

function openLabAllView() {
  state.labView = "all";
  state.labLetter = "";
  state.labLimit = 30;
  render();
}

function backToLabCats() {
  state.labView = "cats";
  state.labQuery = "";
  state.labLetter = "";
  state.labLimit = 30;
  render();
}

function onLabSearch(val) {
  state.labQuery = val;
  state.labLimit = 30;
  const clr = document.getElementById("lab-search-clear");
  if (clr) clr.classList.toggle("hidden", !val);
  const bodyWrap = document.getElementById("lab-body-wrap");
  if (bodyWrap) bodyWrap.innerHTML = renderLabBodyContent();
  const pill = document.getElementById("lab-header-pill");
  if (pill) {
    const q = val.trim();
    pill.textContent = q ? `${getFilteredLabs().length} Found` : `${LAB_CATALOG.length.toLocaleString()} Tests`;
  }
}

function clearLabSearch() {
  state.labQuery = "";
  state.labLimit = 30;
  const inp = document.getElementById("lab-search-input");
  if (inp) { inp.value = ""; inp.focus(); }
  const clr = document.getElementById("lab-search-clear");
  if (clr) clr.classList.add("hidden");
  onLabSearch("");
}

function setLabSort(s) {
  state.labSort = s;
  state.labLimit = 30;
  const bodyWrap = document.getElementById("lab-body-wrap");
  if (bodyWrap) bodyWrap.innerHTML = renderLabBodyContent();
}

function setLabLetter(lt) {
  state.labLetter = state.labLetter === lt ? "" : lt;
  state.labLimit = 40;
  const bodyWrap = document.getElementById("lab-body-wrap");
  if (bodyWrap) bodyWrap.innerHTML = renderLabBodyContent();
}

function loadMoreLabs(step = 40) {
  state.labLimit = (state.labLimit || 30) + step;
  const bodyWrap = document.getElementById("lab-body-wrap");
  if (bodyWrap) bodyWrap.innerHTML = renderLabBodyContent();
}

function toggleLabBasket(id, ev) {
  if (ev && ev.stopPropagation) ev.stopPropagation();
  if (!Array.isArray(state.labBasket)) state.labBasket = [];
  const idx = state.labBasket.indexOf(id);
  if (idx >= 0) {
    state.labBasket.splice(idx, 1);
    showToast("Removed from Lab Basket");
  } else {
    state.labBasket.push(id);
    showToast("Added to Lab Basket");
  }
  const bodyWrap = document.getElementById("lab-body-wrap");
  if (bodyWrap) bodyWrap.innerHTML = renderLabBodyContent();
  updateLabBasketBarDom();
}

function renderLabCard(r) {
  const [id, name, catIdx, price, vial, days] = r;
  const cat = LAB_CATEGORIES[catIdx] || LAB_CATEGORIES[0];
  const inBasket = Array.isArray(state.labBasket) && state.labBasket.includes(id);
  const tat = fmtLabDays(days);
  const showCatChip = state.labView !== "cat" || (state.labQuery || "").trim().length > 0;

  return `
    <div onclick="openLabDetailSheet('${id}')" class="relative bg-white rounded-2xl border border-[#e6ecf4] pl-3.5 pr-3 py-3 flex items-start justify-between gap-2.5 cursor-pointer active:scale-[0.99] transition shadow-[0_2px_10px_-6px_rgba(15,41,82,0.16)] overflow-hidden">
      <div class="absolute left-0 top-0 bottom-0 w-[4px]" style="background:${cat[4]};"></div>
      <div class="flex-1 min-w-0">
        <div class="flex items-center flex-wrap gap-1.5 mb-1">
          ${showCatChip ? `<span class="px-1.5 py-[2px] rounded-md text-[9.5px] font-bold" style="background:#f1f5f9;color:#334155;">${labEsc(cat[1])}</span>` : ""}
          <span class="px-1.5 py-[2px] rounded-md text-[9.5px] font-bold ${days === 0 ? "bg-[#fff3ea] text-[#c2410c]" : "bg-[#f0f5ff] text-[#1e40af]"}">${tat} Report</span>
          ${vial ? `<span class="px-1.5 py-[2px] rounded-md bg-[#f8fafd] border border-[#e2e8f0] text-[#475569] text-[9.5px] font-semibold">${labEsc(vial)}</span>` : ""}
        </div>
        <div class="text-[13.5px] font-semibold text-[#0f172a] leading-snug">${labEsc(name)}</div>
        <div class="flex items-baseline gap-1.5 mt-2">
          <span class="text-[16px] font-extrabold text-[#0f172a] tab-num leading-none">₹${Number(price).toLocaleString("en-IN")}</span>
          <span class="text-[10px] font-semibold text-[#64748b]">· Home / Lab</span>
        </div>
      </div>
      <div class="flex flex-col items-end justify-between self-stretch shrink-0 gap-2">
        <button onclick="toggleLabBasket('${id}', event)" class="px-3 py-1.5 rounded-xl text-[11.5px] font-bold cursor-pointer transition whitespace-nowrap ${inBasket ? "bg-[#2757bd] text-white shadow-sm" : "bg-[#f97316] hover:bg-[#ea580c] text-white shadow-[0_2px_8px_-3px_rgba(249,115,22,0.5)]"}">
          ${inBasket ? "✓ Added" : "+ Book"}
        </button>
        <span class="text-[10.5px] font-semibold text-[#2757bd]">Details ›</span>
      </div>
    </div>
  `;
}

function renderLabCategoriesGrid() {
  const counts = getLabCategoryCounts();
  return `
    <!-- Creative Osudh24 Diagnostics Hero -->
    <div class="relative rounded-2xl p-4 text-white overflow-hidden" style="background:linear-gradient(135deg,#1e3a8a 0%,#2757bd 68%,#3b6fd8 100%);">
      <div class="absolute -right-8 -top-8 w-28 h-28 rounded-full" style="background:rgba(249,115,22,0.28);"></div>
      <div class="relative">
        <h3 class="text-[16px] font-extrabold leading-tight">${fmtHeading("Diagnostic Tests by Category")}</h3>
        <p class="text-[11.5px] text-[#dbeafe] mt-1 leading-snug"><strong class="text-white">1,012</strong> verified lab tests &amp; checkups across <strong class="text-white">${LAB_CATEGORIES.length}</strong> medical departments — with vial &amp; report times.</p>
        <div class="grid grid-cols-2 gap-2 mt-3">
          <button onclick="openRxUploadSheet()" class="py-2 px-3 rounded-xl bg-white text-[#1e3a8a] text-[11.5px] font-bold cursor-pointer shadow-sm">Upload Lab Rx</button>
          <a href="tel:+919242427072" class="py-2 px-3 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[11.5px] font-bold flex items-center justify-center no-underline">Call Lab Desk</a>
        </div>
      </div>
    </div>

    <div class="flex items-center justify-between pt-1">
      <h3 class="text-[14.5px] font-bold text-[#0f172a]">${fmtHeading("Browse All Categories")}</h3>
      <button onclick="openLabAllView()" class="text-[11.5px] font-semibold text-[#2757bd] cursor-pointer">View All A–Z ›</button>
    </div>

    <div class="grid grid-cols-2 gap-2.5">
      ${LAB_CATEGORIES.map((cat, idx) => `
        <button onclick="openLabCategory(${idx})" class="text-left bg-white rounded-2xl border border-[#e6ecf4] hover:border-[#2757bd] p-3 transition active:scale-[0.98] cursor-pointer shadow-[0_2px_10px_-6px_rgba(15,41,82,0.14)] flex flex-col justify-between gap-2">
          <div class="flex items-start justify-between gap-2">
            <div class="w-9 h-9 rounded-xl flex items-center justify-center shrink-0" style="background:${cat[4]}18;color:${cat[4]};">
              ${labIconSvg(cat[3], "w-4.5 h-4.5")}
            </div>
            <span class="px-2 py-0.5 rounded-full bg-[#f1f5f9] text-[#334155] text-[10px] font-bold tab-num">${counts[idx]}</span>
          </div>
          <div>
            <div class="text-[12.5px] font-bold text-[#0f172a] leading-snug">${labEsc(cat[0])}</div>
            <div class="text-[10px] text-[#64748b] mt-0.5 leading-snug line-clamp-2">${labEsc(cat[2])}</div>
          </div>
        </button>
      `).join("")}
    </div>

    <div class="rounded-2xl bg-[#f8fafd] border border-[#e6ecf4] p-3 text-[11px] text-[#475569] leading-relaxed">
      <strong class="text-[#0f172a]">Source verified:</strong> All 1,012 tests, rates, vials &amp; report turnaround days are organized strictly from the verified lab price list (corporate <code>LIC</code> &amp; internal codes excluded).
    </div>
  `;
}

function renderLabBodyContent() {
  const q = (state.labQuery || "").trim();
  if (!q && state.labView === "cats") {
    return renderLabCategoriesGrid();
  }

  const list = getFilteredLabs();
  const shown = list.slice(0, state.labLimit || 30);
  const rem = list.length - shown.length;
  const activeCat = LAB_CATEGORIES[state.labActiveCat] || LAB_CATEGORIES[0];
  const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");

  return `
    ${!q && state.labView === "cat" ? `
      <div class="flex items-center justify-between gap-2">
        <button onclick="backToLabCats()" class="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-[#f1f5f9] text-[#1e3a8a] text-[11.5px] font-bold cursor-pointer">
          ${labIconSvg("back", "w-3.5 h-3.5")} All Categories
        </button>
        <span class="text-[11px] font-bold text-[#64748b] tab-num">${list.length} Tests</span>
      </div>
      <div class="rounded-2xl p-3.5 border border-[#e6ecf4] flex items-center gap-3" style="background:${activeCat[4]}12;">
        <div class="w-11 h-11 rounded-2xl flex items-center justify-center shrink-0 bg-white shadow-sm" style="color:${activeCat[4]};">
          ${labIconSvg(activeCat[3], "w-5 h-5")}
        </div>
        <div class="min-w-0">
          <h3 class="text-[15px] font-extrabold text-[#0f172a] leading-tight">${fmtHeading(activeCat[0])}</h3>
          <p class="text-[11px] text-[#475569] mt-0.5">${labEsc(activeCat[2])}</p>
        </div>
      </div>
    ` : !q && state.labView === "all" ? `
      <div class="flex gap-1 overflow-x-auto no-scrollbar -mx-4 px-4 pb-0.5">
        <button onclick="setLabLetter('')" class="shrink-0 px-2 py-1 rounded-md text-[10px] font-bold cursor-pointer ${!state.labLetter ? "bg-[#f97316] text-white" : "bg-[#f1f5f9] text-[#475569]"}">A–Z</button>
        ${letters.map(l => `
          <button onclick="setLabLetter('${l}')" class="shrink-0 w-6 py-1 rounded-md text-[10px] font-bold cursor-pointer ${state.labLetter === l ? "bg-[#f97316] text-white" : "bg-[#f8fafd] text-[#475569] border border-[#e6ecf4]"}">${l}</button>
        `).join("")}
      </div>
    ` : `
      <div class="flex items-center justify-between text-[11.5px] text-[#475569]">
        <span>Search results for <strong class="text-[#0f172a]">"${labEsc(q)}"</strong></span>
        <strong class="text-[#2757bd] tab-num">${list.length} Found</strong>
      </div>
    `}

    <div class="flex items-center justify-between gap-2">
      <div class="text-[12px] font-bold text-[#0f172a]">${shown.length} of ${list.length} shown</div>
      <select onchange="setLabSort(this.value)" class="h-7 px-2 rounded-lg border border-[#dbe4f0] bg-white text-[11px] font-semibold text-[#334155] outline-none">
        <option value="featured" ${state.labSort === "featured" ? "selected" : ""}>Sort: Fastest Report</option>
        <option value="az" ${state.labSort === "az" ? "selected" : ""}>Sort: A → Z</option>
        <option value="price_asc" ${state.labSort === "price_asc" ? "selected" : ""}>Sort: Price Low → High</option>
        <option value="price_desc" ${state.labSort === "price_desc" ? "selected" : ""}>Sort: Price High → Low</option>
      </select>
    </div>

    ${list.length ? `
      <div class="space-y-2.5">${shown.map(renderLabCard).join("")}</div>
      ${rem > 0 ? `
        <div class="bg-[#f8fafd] border border-[#e2e8f0] rounded-2xl p-3 text-center">
          <button onclick="loadMoreLabs(40)" class="px-5 py-2 rounded-xl bg-[#2757bd] hover:bg-[#1e40af] text-white text-[12px] font-bold cursor-pointer">Load ${Math.min(40, rem)} More (${rem} left)</button>
        </div>
      ` : ""}
    ` : `
      <div class="bg-[#f8fafd] border border-dashed border-[#cbd5e1] rounded-2xl p-6 text-center">
        <div class="text-[14px] font-bold text-[#0f172a]">No matching test found</div>
        <p class="text-[11.5px] text-[#64748b] mt-1">Try another term (e.g. CBC, Thyroid, Vitamin D, Creatinine, EDTA).</p>
        <button onclick="clearLabSearch()" class="mt-3 px-4 py-2 rounded-xl bg-[#2757bd] text-white text-[12px] font-bold cursor-pointer">Clear Search</button>
      </div>
    `}
  `;
}

function renderLabBasketBar() {
  const b = Array.isArray(state.labBasket) ? state.labBasket : [];
  if (!b.length) return "";
  const total = b.reduce((sum, id) => {
    const r = LAB_CATALOG.find(x => x[0] === id);
    return sum + (r ? Number(r[3]) : 0);
  }, 0);
  return `
    <div id="lab-basket-bar" class="shrink-0 bg-[#1e3a8a] text-white px-4 py-2.5 flex items-center justify-between gap-3 border-t border-white/15 shadow-[0_-6px_18px_rgba(15,23,42,0.18)]">
      <div class="min-w-0">
        <div class="text-[12.5px] font-bold leading-tight">${b.length} ${b.length === 1 ? "Test" : "Tests"} Selected</div>
        <div class="text-[10.5px] text-[#dbeafe] truncate tab-num">Total Est. ₹${total.toLocaleString("en-IN")}</div>
      </div>
      <button onclick="openLabBasketSheet()" class="px-3.5 py-1.5 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[12px] font-bold shrink-0 cursor-pointer transition">Book Tests ›</button>
    </div>
  `;
}

function updateLabBasketBarDom() {
  const existing = document.getElementById("lab-basket-bar");
  const nav = document.querySelector("#app-body > nav");
  if (!state.labBasket || !state.labBasket.length) {
    if (existing) existing.remove();
    return;
  }
  const html = renderLabBasketBar();
  if (existing) existing.outerHTML = html;
  else if (nav) nav.insertAdjacentHTML("beforebegin", html);
  else render();
}

function openLabDetailSheet(id) {
  const r = LAB_CATALOG.find(x => x[0] === id);
  if (!r) return;
  const [rid, name, catIdx, price, vial, days] = r;
  const cat = LAB_CATEGORIES[catIdx] || LAB_CATEGORIES[0];
  const tat = fmtLabDays(days);
  const inBasket = Array.isArray(state.labBasket) && state.labBasket.includes(rid);
  const nl = name.toLowerCase();
  const fasting = (nl.includes("fasting") || nl.includes("lipid") || nl.includes("triglyceride") || nl.includes("whole body") || nl.includes("master health") || nl.includes("insulin") || nl.includes("homa") || nl.includes("diabetic"))
    ? "8–12 hrs overnight fasting usually advised (plain water allowed)."
    : "No special fasting usually required unless advised by your doctor.";
  const waMsg = encodeURIComponent(`Hello Osudh24, I want to book:\n• ${name}\n• Rate: ₹${price}\n• Sample: ${vial || "Standard"}\n• Report: ${tat}\nPlease share the next available home collection slot.`);

  openSheet(`
    <div class="bg-white rounded-t-[28px] p-5 anim-slide-up max-h-[86vh] overflow-y-auto">
      <div class="w-10 h-1 rounded-full bg-[#cbd5e1] mx-auto mb-3"></div>
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <div class="flex items-center flex-wrap gap-1.5 mb-1.5">
            <span class="px-2 py-0.5 rounded-md text-[10px] font-bold" style="background:${cat[4]}18;color:${cat[4]};">${labEsc(cat[0])}</span>
            <span class="px-2 py-0.5 rounded-md bg-[#f0f5ff] text-[#1e40af] text-[10px] font-bold">${tat} Report</span>
          </div>
          <h3 class="text-[16px] font-extrabold text-[#0f172a] leading-snug">${fmtHeading(name)}</h3>
        </div>
        <button onclick="closeSheet()" class="p-1.5 rounded-full bg-[#f1f5f9] text-[#334155] cursor-pointer shrink-0">${iconSvg("close", "w-4 h-4")}</button>
      </div>

      <div class="grid grid-cols-3 gap-2 mt-4">
        <div class="bg-[#f0f5ff] border border-[#dbe7fc] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#1e40af]">Price</div>
          <div class="text-[15px] font-extrabold text-[#0f172a] tab-num mt-0.5">₹${Number(price).toLocaleString("en-IN")}</div>
        </div>
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Vial / Tube</div>
          <div class="text-[10.5px] font-bold text-[#0f172a] mt-0.5 leading-tight">${labEsc(vial || "Lab Confirm")}</div>
        </div>
        <div class="bg-[#fff3ea] border border-[#fed7aa] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#c2410c]">Report Time</div>
          <div class="text-[11px] font-extrabold text-[#c2410c] mt-0.5 leading-tight">${tat}</div>
        </div>
      </div>

      <div class="mt-3.5 bg-[#f8fafd] border border-[#e6ecf4] rounded-2xl p-3 space-y-2 text-[12px] text-[#334155]">
        <div><strong class="text-[#0f172a]">Department:</strong> ${labEsc(cat[0])} — ${labEsc(cat[2])}.</div>
        <div><strong class="text-[#0f172a]">Preparation guide:</strong> ${fasting}</div>
        <div><strong class="text-[#0f172a]">Reference Code:</strong> <span class="font-mono text-[10.5px] text-[#64748b]">${rid}</span> · Home pickup &amp; lab walk-in available.</div>
      </div>

      <div class="grid grid-cols-2 gap-2 mt-4">
        <a href="https://wa.me/919242427072?text=${waMsg}" target="_blank" class="py-2.5 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[12.5px] font-bold flex items-center justify-center gap-1.5 no-underline">
          ${labIconSvg("wa", "w-4 h-4")} Book on WhatsApp
        </a>
        <a href="tel:+919242427072" class="py-2.5 rounded-xl border border-[#2757bd] text-[#2757bd] hover:bg-[#eef4ff] text-[12.5px] font-bold flex items-center justify-center gap-1.5 no-underline">
          ${iconSvg("phone", "w-4 h-4")} Call Lab Desk
        </a>
      </div>
      <button onclick="toggleLabBasket('${rid}');closeSheet();" class="w-full mt-2.5 py-2.5 rounded-xl text-[12.5px] font-bold cursor-pointer transition ${inBasket ? "bg-[#f1f5f9] text-[#334155]" : "bg-[#2757bd] text-white"}">
        ${inBasket ? "Remove from Basket" : `+ Add to Lab Basket (₹${Number(price).toLocaleString("en-IN")})`}
      </button>
    </div>
  `);
}

function openLabBasketSheet() {
  const b = Array.isArray(state.labBasket) ? state.labBasket : [];
  const items = b.map(id => LAB_CATALOG.find(x => x[0] === id)).filter(Boolean);
  const total = items.reduce((sum, r) => sum + Number(r[3]), 0);
  const waList = items.map((r, i) => `${i + 1}. ${r[1]} — ₹${r[3]} (${fmtLabDays(r[5])})`).join("\n");
  const waHref = `https://wa.me/919242427072?text=${encodeURIComponent(`Hello Osudh24, I want to book these lab tests:\n${waList}\nTotal: ₹${total}\nPlease confirm home collection slot.`)}`;

  openSheet(`
    <div class="bg-white rounded-t-[28px] p-5 anim-slide-up max-h-[85vh] overflow-y-auto">
      <div class="flex items-center justify-between mb-3">
        <div>
          <h3 class="text-[16px] font-extrabold text-[#0f172a]">${fmtHeading("Your Lab Basket")}</h3>
          <p class="text-[11px] text-[#64748b] tab-num">${items.length} ${items.length === 1 ? "test" : "tests"} · Total ₹${total.toLocaleString("en-IN")}</p>
        </div>
        <button onclick="closeSheet()" class="p-1.5 rounded-full bg-[#f1f5f9] cursor-pointer">${iconSvg("close", "w-4 h-4")}</button>
      </div>
      ${items.length ? `
        <div class="divide-y divide-[#edf1f6] max-h-[42vh] overflow-y-auto mb-4">
          ${items.map(r => `
            <div class="py-2.5 flex items-center justify-between gap-2">
              <div class="min-w-0">
                <div class="text-[12.5px] font-semibold text-[#0f172a] truncate">${labEsc(r[1])}</div>
                <div class="text-[10.5px] text-[#64748b] tab-num"><strong class="text-[#0f172a]">₹${Number(r[3]).toLocaleString("en-IN")}</strong> · ${fmtLabDays(r[5])}${r[4] ? ` · ${labEsc(r[4])}` : ""}</div>
              </div>
              <button onclick="state.labBasket=state.labBasket.filter(x=>x!=='${r[0]}');const w=document.getElementById('lab-body-wrap');if(w)w.innerHTML=renderLabBodyContent();updateLabBasketBarDom();openLabBasketSheet();" class="px-2 py-1 rounded-lg bg-[#f1f5f9] text-[#64748b] text-[10.5px] font-semibold cursor-pointer shrink-0">Remove</button>
            </div>
          `).join("")}
        </div>
        <div class="rounded-xl bg-[#f0f5ff] border border-[#c7d7f7] px-3 py-2 flex items-center justify-between mb-3 text-[13px]">
          <span class="font-bold text-[#1e3a8a]">Estimated Total</span>
          <strong class="text-[#0f172a] tab-num">₹${total.toLocaleString("en-IN")}</strong>
        </div>
        <a href="${waHref}" target="_blank" class="w-full py-3 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[13px] font-bold flex items-center justify-center gap-2 no-underline mb-2">
          ${labIconSvg("wa", "w-4 h-4")} Book on WhatsApp (₹${total.toLocaleString("en-IN")})
        </a>
        <div class="grid grid-cols-2 gap-2">
          <a href="tel:+919242427072" class="py-2.5 rounded-xl border border-[#2757bd] text-[#2757bd] text-[12px] font-bold flex items-center justify-center no-underline">Call +91 92424 27072</a>
          <button onclick="state.labBasket=[];closeSheet();const w=document.getElementById('lab-body-wrap');if(w)w.innerHTML=renderLabBodyContent();updateLabBasketBarDom();" class="py-2.5 rounded-xl border border-[#cbd5e1] text-[#64748b] text-[12px] font-semibold cursor-pointer">Clear Basket</button>
        </div>
      ` : `<div class="py-6 text-center text-[13px] text-[#64748b]">No tests selected yet.</div>`}
    </div>
  `);
}

// ============================================================================
// 5. OSUDH24 DIAGNOSTICS (1,012 VERIFIED TESTS · 22 CATEGORIES) + BP LOG
// ============================================================================
function renderVitals() {
  const last = state.bpLogs[state.bpLogs.length - 1];
  const bpStatus = last.sys >= 140 || last.dia >= 90
    ? { label: "High BP", bg: "#fee2e2", fg: "#dc2626" }
    : last.sys >= 120 || last.dia >= 80
    ? { label: "Elevated", bg: "#fef3c7", fg: "#b45309" }
    : { label: "Normal", bg: "#fff3ea", fg: "#ea580c" };

  return `
    <div class="sticky top-0 z-20 bg-white/95 backdrop-blur-sm border-b border-[#edf1f6] px-4 pt-3.5 pb-2.5">
      <div class="flex items-center justify-between gap-2">
        <div>
          <div class="text-[10.5px] text-[#64748b]">Home › <span class="text-[#2757bd] font-semibold">Diagnostics &amp; Labs</span></div>
          <h2 class="text-[18.5px] font-bold text-[#0f172a] tracking-tight leading-tight">${fmtHeading("Osudh24 Diagnostics")}</h2>
        </div>
        <span id="lab-header-pill" class="px-2.5 py-1 rounded-full bg-[#eef4ff] text-[#1e40af] text-[10.5px] font-bold shrink-0">${state.labQuery.trim() ? `${getFilteredLabs().length} Found` : `${LAB_CATALOG.length.toLocaleString()} Tests`}</span>
      </div>

      <div class="grid grid-cols-2 gap-1.5 mt-2.5 bg-[#f1f5f9] p-1 rounded-xl">
        <button onclick="state.vitalsTab='book';render();" class="py-1.5 rounded-lg text-[12px] font-semibold cursor-pointer transition ${state.vitalsTab==='book' ? 'bg-white text-[#2757bd] shadow-sm' : 'text-[#64748b]'}">Lab Tests (${LAB_CATALOG.length.toLocaleString()})</button>
        <button onclick="state.vitalsTab='log';render();" class="py-1.5 rounded-lg text-[12px] font-semibold cursor-pointer transition ${state.vitalsTab==='log' ? 'bg-white text-[#2757bd] shadow-sm' : 'text-[#64748b]'}">${t("vitalsTabLog")}</button>
      </div>

      ${state.vitalsTab === "book" ? `
        <div class="relative mt-2.5">
          <span class="absolute left-3 top-1/2 -translate-y-1/2 text-[#64748b] pointer-events-none">${labIconSvg("search", "w-4 h-4")}</span>
          <input id="lab-search-input" type="text" value="${labEsc(state.labQuery)}" oninput="onLabSearch(this.value)" placeholder="Search CBC, Thyroid, Vitamin D, Creatinine, EDTA..." class="w-full h-10 pl-9 pr-8 rounded-xl bg-[#f8fafd] border border-[#dbe4f0] focus:border-[#2757bd] focus:bg-white text-[12.5px] text-[#0f172a] outline-none transition" />
          <button id="lab-search-clear" onclick="clearLabSearch()" class="absolute right-2.5 top-1/2 -translate-y-1/2 w-5 h-5 rounded-full bg-[#e2e8f0] text-[#475569] text-[11px] font-bold flex items-center justify-center cursor-pointer ${state.labQuery ? "" : "hidden"}">×</button>
        </div>
        <div class="grid grid-cols-2 gap-1.5 mt-2">
          <button onclick="backToLabCats()" class="py-1.5 rounded-lg text-[11.5px] font-bold border cursor-pointer transition ${state.labView === 'cats' && !state.labQuery.trim() ? 'bg-[#2757bd] border-[#2757bd] text-white' : 'bg-white border-[#dbe4f0] text-[#475569]'}">Categories (${LAB_CATEGORIES.length})</button>
          <button onclick="openLabAllView()" class="py-1.5 rounded-lg text-[11.5px] font-bold border cursor-pointer transition ${state.labView === 'all' && !state.labQuery.trim() ? 'bg-[#2757bd] border-[#2757bd] text-white' : 'bg-white border-[#dbe4f0] text-[#475569]'}">All Tests (${LAB_CATALOG.length.toLocaleString()})</button>
        </div>
      ` : ""}
    </div>

    <div class="bg-white px-4 pt-3.5 pb-28 space-y-3.5">
      ${state.vitalsTab === "book" ? `
        <div id="lab-body-wrap" class="space-y-3.5">${renderLabBodyContent()}</div>
      ` : `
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
        <div class="pt-4 border-t border-[#edf1f6] space-y-3">
          <h3 class="text-[14.5px] font-bold text-[#111827]">${fmtHeading(t("logNewTitle"))}</h3>
          <div class="grid grid-cols-3 gap-2.5">
            <div><label class="text-[11px] font-semibold text-[#64748b]">Systolic</label><input id="log-sys" type="number" value="122" class="w-full mt-1 h-10 px-3 rounded-xl bg-[#f4f6f9] border border-[#e3eaf3] focus:border-[#1e40af] focus:bg-white text-[13.5px] font-bold text-[#111827] outline-none tab-num" /></div>
            <div><label class="text-[11px] font-semibold text-[#64748b]">Diastolic</label><input id="log-dia" type="number" value="80" class="w-full mt-1 h-10 px-3 rounded-xl bg-[#f4f6f9] border border-[#e3eaf3] focus:border-[#1e40af] focus:bg-white text-[13.5px] font-bold text-[#111827] outline-none tab-num" /></div>
            <div><label class="text-[11px] font-semibold text-[#64748b]">Sugar (mg)</label><input id="log-sug" type="number" value="100" class="w-full mt-1 h-10 px-3 rounded-xl bg-[#f4f6f9] border border-[#e3eaf3] focus:border-[#1e40af] focus:bg-white text-[13.5px] font-bold text-[#111827] outline-none tab-num" /></div>
          </div>
          <button onclick="addBpReading()" class="btn-blue w-full py-3 rounded-xl text-[13px] font-bold cursor-pointer">${t("saveReadingBtn")}</button>
          <button onclick="openCheckupBooking('c1')" class="w-full py-2.5 rounded-xl border border-[#1e40af] text-[#1e40af] hover:bg-[#eef4fc] text-[12.5px] font-semibold cursor-pointer transition">${t("needNurseBtn")}</button>
        </div>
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

src = src[:si] + new_js + src[ei:]

with open(APP_PATH, "w", encoding="utf-8") as f:
    f.write(src)

print(f"Replaced Lab Tests screen cleanly! Wrote {APP_PATH} ({len(src):,} chars)")
