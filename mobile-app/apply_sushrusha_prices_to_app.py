#!/usr/bin/env python3
"""Update Osudh24's 1,578-test Diagnostics Hub with 336 verified Sushrusha PDF prices."""

import json
import os
import re

APP_PATH = "/Users/raj/.gemini/antigravity/scratch/Osudh24/Osudh24_Handoff/osudh24_app.html"
PRICED_JSON = "/Users/raj/.gemini/antigravity/scratch/Osudh24/osudh24_lab_catalog_1578_priced.json"

with open(APP_PATH, encoding="utf-8") as f:
    src = f.read()

new_data_str = open(PRICED_JSON, encoding="utf-8").read().strip()

# 1. Replace OSUDH_LABS_DATA payload
pat_data = r"const OSUDH_LABS_DATA = \{.*?\};"
m = re.search(pat_data, src, flags=re.S)
if not m:
    raise RuntimeError("Could not find const OSUDH_LABS_DATA = {...};")
src = src[:m.start()] + f"const OSUDH_LABS_DATA = {new_data_str};" + src[m.end():]
print("Updated OSUDH_LABS_DATA with priced records (336 priced, 1,242 blank)")

# 2. Update record format comment
src = src.replace(
    "// Record format: [id, name, categoryIndex, typeCode(0=Test,1=Package,2=Clinic,3=Extended), markersCount, badgeIndex]",
    "// Record format: [id, name, catIdx, typeCode(0=Test,1=Package,2=Clinic,3=Extended), markers, badgeIdx, priceInr(0=blank), vial, reportDays(-1=blank)]"
)

# 3. Replace getFilteredLabRecords() .. end of renderVitals() hero/filter logic cleanly
old_filter_start = "function getFilteredLabRecords() {"
old_filter_end = "function getLabCatCounts() {"
fi = src.find(old_filter_start)
fe = src.find(old_filter_end)
if fi == -1 or fe == -1:
    raise RuntimeError("Could not find getFilteredLabRecords..getLabCatCounts")

new_filter_js = r'''function fmtLabTat(days) {
  if (days === undefined || days === null || days < 0) return "";
  if (days === 0) return "Same Day";
  if (days === 1) return "1 Day";
  return `${days} Days`;
}

function getFilteredLabRecords() {
  const q = (state.labQuery || "").trim().toLowerCase();
  const catIdx = Number(state.labCat) || 0;
  const tp = state.labType;
  const lt = (state.labLetter || "").toUpperCase();

  let list = LAB_CATALOG.filter(r => {
    if (catIdx !== 0 && r[2] !== catIdx) return false;
    if (tp === "priced") {
      if (!r[6] || r[6] <= 0) return false;
    } else if (tp !== "all" && String(r[3]) !== String(tp)) {
      return false;
    }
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
  } else if (state.labSort === "price_asc") {
    list = list.slice().sort((a, b) => {
      const pa = a[6] > 0 ? a[6] : 1e9;
      const pb = b[6] > 0 ? b[6] : 1e9;
      return (pa - pb) || a[1].localeCompare(b[1]);
    });
  } else if (state.labSort === "price_desc") {
    list = list.slice().sort((a, b) => ((b[6] || 0) - (a[6] || 0)) || a[1].localeCompare(b[1]));
  } else {
    // Featured order: Priced Core Tests/Panels first -> Clinic -> Packages -> Unpriced Tests -> Extended
    list = list.slice().sort((a, b) => {
      const hasP = r => (r[6] > 0 ? 0 : 1);
      const rank = r => (r[3] === 0 && r[6] > 0 ? 0 : r[3] === 1 && r[6] > 0 ? 1 : r[3] === 2 ? 2 : r[3] === 1 ? 3 : r[3] === 0 ? 4 : r[6] > 0 ? 5 : 6);
      const d = rank(a) - rank(b);
      if (d !== 0) return d;
      if (a[3] === 1 && b[3] === 1) return (b[4] - a[4]) || a[1].localeCompare(b[1]);
      return (hasP(a) - hasP(b)) || a[1].localeCompare(b[1]);
    });
  }
  return list;
}

function getLabCounts() {
  let pkg = 0, tst = 0, cln = 0, ext = 0, priced = 0;
  for (let i = 0; i < LAB_CATALOG.length; i++) {
    const r = LAB_CATALOG[i];
    if (r[6] > 0) priced++;
    if (r[3] === 1) pkg++;
    else if (r[3] === 0) tst++;
    else if (r[3] === 2) cln++;
    else ext++;
  }
  return { all: LAB_CATALOG.length, pkg, tst, cln, ext, priced };
}

'''
src = src[:fi] + new_filter_js + src[fe:]

# 4. Update renderLabCardCreative() to show exact ₹ price + TAT pill when priced, blank/"Rate updating soon" when unpriced
cs = src.find("function renderLabCardCreative(r) {")
ce = src.find("function renderLabResultsInner() {")
if cs == -1 or ce == -1:
    raise RuntimeError("Could not find renderLabCardCreative..renderLabResultsInner")

new_card_js = r'''function renderLabCardCreative(r) {
  const [id, name, catIdx, tcode, markers, bcode, price, vial, reportDays] = r;
  const catMeta = LAB_CATEGORIES[catIdx] || LAB_CATEGORIES[0];
  const badge = LAB_BADGES[bcode] || "";
  const inQuote = Array.isArray(state.labQuote) && state.labQuote.includes(id);
  const hasPrice = Number(price) > 0;
  const tat = fmtLabTat(reportDays);

  // Creative left spine & accent colors (original Osudh24 palette)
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
          ${tat ? `<span class="px-1.5 py-[2px] rounded-md bg-[#f0f5ff] text-[#1e40af] text-[9.5px] font-semibold">${labEsc(tat)}</span>` : (badge ? `<span class="px-1.5 py-[2px] rounded-md bg-[#fff3ea] text-[#c2410c] text-[9.5px] font-semibold">${labEsc(badge)}</span>` : "")}
        </div>
        <div class="text-[13.5px] font-semibold text-[#0f172a] leading-snug line-clamp-2">${labEsc(name)}</div>
        <div class="flex items-center flex-wrap gap-x-2 gap-y-0.5 text-[11px] text-[#64748b] mt-1">
          <span>${labEsc(catMeta[1])}</span>
          ${markers > 0 ? `<span>· <strong class="text-[#334155]">${markers}</strong> ${markers === 1 ? "Marker" : "Markers"}</span>` : ""}
          ${vial ? `<span>· ${labEsc(vial)}</span>` : `<span>· Home Pickup</span>`}
        </div>
        <div class="flex items-center gap-1.5 mt-2">
          ${hasPrice ? `
            <span class="text-[16px] font-extrabold text-[#0f172a] tab-num leading-none">₹${Number(price).toLocaleString("en-IN")}</span>
            <span class="px-1.5 py-[2px] rounded-full bg-[#fff3ea] text-[#c2410c] text-[9.5px] font-bold">Lab Rate</span>
          ` : `
            <span class="inline-flex items-center gap-1 px-2 py-[3px] rounded-full bg-[#f8fafc] border border-[#e2e8f0] text-[10px] font-semibold text-[#475569]">
              <span class="w-1.5 h-1.5 rounded-full bg-[#f97316]"></span>
              Rate updating soon
            </span>
          `}
        </div>
      </div>
      <div class="flex flex-col items-end justify-between self-stretch shrink-0 gap-2">
        <button onclick="toggleLabQuote('${id}', event)" class="px-3 py-1.5 rounded-xl text-[11.5px] font-bold cursor-pointer transition whitespace-nowrap ${inQuote ? "bg-[#2757bd] text-white shadow-sm" : hasPrice ? "bg-[#f97316] hover:bg-[#ea580c] text-white shadow-[0_2px_8px_-3px_rgba(249,115,22,0.5)]" : "bg-[#fff3ea] text-[#c2410c] border border-[#fed7aa] hover:bg-[#ffedd5]"}">
          ${inQuote ? "✓ Added" : hasPrice ? "+ Book" : "+ Quote"}
        </button>
        <span class="text-[10.5px] font-semibold text-[#2757bd]">Details ›</span>
      </div>
    </div>
  `;
}

'''
src = src[:cs] + new_card_js + src[ce:]

# 5. Update renderLabQuoteBar() to show subtotal when priced items exist
bs = src.find("function renderLabQuoteBar() {")
be = src.find("function updateLabQuoteBarDom() {")
if bs == -1 or be == -1:
    raise RuntimeError("Could not find renderLabQuoteBar..updateLabQuoteBarDom")

new_bar_js = r'''function renderLabQuoteBar() {
  const q = Array.isArray(state.labQuote) ? state.labQuote : [];
  if (!q.length) return "";
  let total = 0, unpriced = 0;
  q.forEach(id => {
    const r = LAB_CATALOG.find(x => x[0] === id);
    if (r) {
      if (r[6] > 0) total += Number(r[6]);
      else unpriced++;
    }
  });
  const priceLine = total > 0
    ? `Est. ₹${total.toLocaleString("en-IN")}${unpriced > 0 ? ` + ${unpriced} quote pending` : ""}`
    : "Tap to get exact rates via WhatsApp or Call";
  return `
    <div id="lab-quote-bar" class="shrink-0 bg-[#1e3a8a] text-white px-4 py-2.5 flex items-center justify-between gap-3 border-t border-white/15 shadow-[0_-6px_18px_rgba(15,23,42,0.18)]">
      <div class="min-w-0">
        <div class="text-[12.5px] font-bold leading-tight">${q.length} ${q.length === 1 ? "Test" : "Tests"} Selected</div>
        <div class="text-[10.5px] text-[#dbeafe] truncate tab-num">${priceLine}</div>
      </div>
      <button onclick="openLabQuoteSheet()" class="px-3.5 py-1.5 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[12px] font-bold shrink-0 cursor-pointer transition">${total > 0 && unpriced === 0 ? "Proceed ›" : "Ask Rates ›"}</button>
    </div>
  `;
}

'''
src = src[:bs] + new_bar_js + src[be:]

# 6. Update openLabDetailSheet() & openLabQuoteSheet() to display price, vial, and reportDays when present
ds = src.find("function openLabDetailSheet(id) {")
de = src.find("// ============================================================================\n// 5. OSUDH24 DIAGNOSTICS HUB")
if ds == -1 or de == -1:
    raise RuntimeError("Could not find openLabDetailSheet..section 5")

new_sheets_js = r'''function openLabDetailSheet(id) {
  const r = LAB_CATALOG.find(x => x[0] === id);
  if (!r) return;
  const [rid, name, catIdx, tcode, markers, bcode, price, vial, reportDays] = r;
  const catMeta = LAB_CATEGORIES[catIdx] || LAB_CATEGORIES[0];
  const badge = LAB_BADGES[bcode] || "";
  const inQuote = Array.isArray(state.labQuote) && state.labQuote.includes(rid);
  const hasPrice = Number(price) > 0;
  const tat = fmtLabTat(reportDays);
  const typeLabel = tcode === 2 ? "Clinic Preventive Program" : tcode === 1 ? "Curated Health Panel" : tcode === 0 ? "Individual Lab Test" : "Extended Specialty Test";

  const nl = name.toLowerCase();
  const fastingHint = (nl.includes("fasting") || nl.includes("lipid") || nl.includes("full body") || nl.includes("complete vitality") || nl.includes("homa") || nl.includes("fbs") || nl.includes("insulin"))
    ? "8–12 hrs overnight fasting usually advised (plain water allowed)."
    : "No special fasting usually needed unless advised by your doctor.";
  const sampleHint = vial ? `Vial / Container: ${vial}`
    : nl.includes("urine") ? "Urine sample container"
    : nl.includes("stool") ? "Sterile stool container"
    : (nl.includes("swab") || nl.includes("covid") || nl.includes("rtpcr") || nl.includes("rt-pcr")) ? "Nasal / throat swab"
    : nl.includes("sputum") ? "Sterile sputum cup"
    : "Safe venous blood draw";

  const waMsg = encodeURIComponent(
    hasPrice
      ? `Hello Osudh24, I want to book:\n• ${name} (₹${price}${tat ? `, ${tat}` : ""})\nPlease share the next available home collection slot.`
      : `Hello Osudh24, please share the latest price and home collection slot for:\n• ${name}${markers > 0 ? ` (${markers} markers)` : ""}`
  );

  openSheet(`
    <div class="bg-white rounded-t-[28px] p-5 anim-slide-up max-h-[86vh] overflow-y-auto">
      <div class="w-10 h-1 rounded-full bg-[#cbd5e1] mx-auto mb-3"></div>
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <div class="flex items-center flex-wrap gap-1.5 mb-1.5">
            <span class="px-2 py-0.5 rounded-md bg-[#eef4ff] text-[#1e40af] text-[10px] font-bold">${typeLabel}</span>
            <span class="px-2 py-0.5 rounded-md bg-[#f1f5f9] text-[#475569] text-[10px] font-semibold">${labEsc(catMeta[0])}</span>
            ${tat ? `<span class="px-2 py-0.5 rounded-md bg-[#f0f5ff] text-[#1e40af] text-[10px] font-bold">${labEsc(tat)} Report</span>` : (badge ? `<span class="px-2 py-0.5 rounded-md bg-[#fff3ea] text-[#c2410c] text-[10px] font-bold">${labEsc(badge)}</span>` : "")}
          </div>
          <h3 class="text-[16px] font-extrabold text-[#0f172a] leading-snug">${fmtHeading(name)}</h3>
        </div>
        <button onclick="closeSheet()" class="p-1.5 rounded-full bg-[#f1f5f9] text-[#334155] cursor-pointer shrink-0">${iconSvg("close", "w-4 h-4")}</button>
      </div>

      <div class="grid grid-cols-3 gap-2 mt-4">
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Markers</div>
          <div class="text-[13px] font-extrabold text-[#1e3a8a] mt-0.5">${markers > 0 ? markers : "Std"}</div>
        </div>
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Vial / Sample</div>
          <div class="text-[10.5px] font-bold text-[#0f172a] mt-0.5 leading-tight">${labEsc(vial || sampleHint.split(" ").slice(0, 2).join(" "))}</div>
        </div>
        <div class="bg-[#f8fafd] border border-[#e6ecf4] rounded-xl p-2.5 text-center">
          <div class="text-[9.5px] uppercase font-bold text-[#64748b]">Report Time</div>
          <div class="text-[10.5px] font-bold text-[#c2410c] mt-0.5 leading-tight">${tat || "Confirmed"}</div>
        </div>
      </div>

      <div class="mt-3.5 bg-[#f8fafd] border border-[#e6ecf4] rounded-2xl p-3 space-y-2 text-[12px] text-[#334155]">
        <div><strong class="text-[#0f172a]">About this test:</strong> Processed via Osudh24 partner diagnostic lab with safe sample handling and digital report delivery.</div>
        <div><strong class="text-[#0f172a]">Preparation guide:</strong> ${fastingHint}</div>
        <div><strong class="text-[#0f172a]">Collection:</strong> ${sampleHint} · Ref ID: <span class="font-mono text-[10.5px] text-[#64748b]">${rid}</span></div>
      </div>

      ${hasPrice ? `
        <div class="mt-3.5 rounded-2xl bg-[#f0f5ff] border border-[#c7d7f7] p-3 flex items-center justify-between gap-2">
          <div>
            <div class="text-[10px] font-extrabold text-[#1e40af] uppercase tracking-wider">Confirmed Lab Rate</div>
            <div class="text-[22px] font-extrabold text-[#0f172a] tab-num leading-tight mt-0.5">₹${Number(price).toLocaleString("en-IN")}</div>
          </div>
          <span class="px-2.5 py-1 rounded-full bg-white border border-[#dbe7fc] text-[10.5px] font-bold text-[#1e40af]">${tat ? `${tat} Report` : "Home Pickup"}</span>
        </div>
      ` : `
        <div class="mt-3.5 rounded-2xl bg-[#fff3ea] border border-[#fed7aa] p-3 flex items-center justify-between gap-2">
          <div>
            <div class="text-[11px] font-extrabold text-[#c2410c] uppercase tracking-wider">Pricing Updating Soon</div>
            <div class="text-[11.5px] text-[#7c2d12] mt-0.5">Exact partner rate will be added shortly. Ask our lab desk for today's best price.</div>
          </div>
        </div>
      `}

      <div class="grid grid-cols-2 gap-2 mt-4">
        <a href="https://wa.me/919242427072?text=${waMsg}" target="_blank" class="py-2.5 rounded-xl bg-[#f97316] hover:bg-[#ea580c] text-white text-[12.5px] font-bold flex items-center justify-center gap-1.5 no-underline">
          ${labIconSvg("wa", "w-4 h-4")} ${hasPrice ? "Book on WhatsApp" : "Ask on WhatsApp"}
        </a>
        <a href="tel:+919242427072" class="py-2.5 rounded-xl border border-[#2757bd] text-[#2757bd] hover:bg-[#eef4ff] text-[12.5px] font-bold flex items-center justify-center gap-1.5 no-underline">
          ${iconSvg("phone", "w-4 h-4")} Call Lab Desk
        </a>
      </div>

      <button onclick="toggleLabQuote('${rid}');closeSheet();" class="w-full mt-2.5 py-2.5 rounded-xl text-[12.5px] font-bold cursor-pointer transition ${inQuote ? "bg-[#f1f5f9] text-[#334155]" : "bg-[#2757bd] text-white"}">
        ${inQuote ? "Remove from Basket" : hasPrice ? `+ Add to Basket (₹${Number(price).toLocaleString("en-IN")})` : "+ Add to Quote Basket"}
      </button>
    </div>
  `);
}

function openLabQuoteSheet() {
  const q = Array.isArray(state.labQuote) ? state.labQuote : [];
  const items = q.map(id => LAB_CATALOG.find(x => x[0] === id)).filter(Boolean);
  let total = 0, unpriced = 0;
  items.forEach(r => { if (r[6] > 0) total += Number(r[6]); else unpriced++; });
  const waList = items.map((r, i) => `${i + 1}. ${r[1]}${r[6] > 0 ? ` — ₹${r[6]}` : " (rate requested)"}`).join("\n");
  const waHref = `https://wa.me/919242427072?text=${encodeURIComponent(`Hello Osudh24, please confirm booking/rates and home collection slot for:\n${waList}${total > 0 ? `\nEstimated Subtotal (priced tests): ₹${total}` : ""}`)}`;

  openSheet(`
    <div class="bg-white rounded-t-[28px] p-5 anim-slide-up max-h-[85vh] overflow-y-auto">
      <div class="flex items-center justify-between mb-3">
        <div>
          <h3 class="text-[16px] font-extrabold text-[#0f172a]">${fmtHeading("Your Lab Basket")}</h3>
          <p class="text-[11px] text-[#64748b] tab-num">${items.length} ${items.length === 1 ? "test" : "tests"}${total > 0 ? ` · Est. ₹${total.toLocaleString("en-IN")}` : ""}${unpriced > 0 ? ` · ${unpriced} rate pending` : ""}</p>
        </div>
        <button onclick="closeSheet()" class="p-1.5 rounded-full bg-[#f1f5f9] cursor-pointer">${iconSvg("close", "w-4 h-4")}</button>
      </div>
      ${items.length ? `
        <div class="divide-y divide-[#edf1f6] max-h-[42vh] overflow-y-auto mb-4">
          ${items.map(r => `
            <div class="py-2.5 flex items-center justify-between gap-2">
              <div class="min-w-0">
                <div class="text-[12.5px] font-semibold text-[#0f172a] truncate">${labEsc(r[1])}</div>
                <div class="text-[10.5px] text-[#64748b] tab-num">${labEsc(LAB_CATEGORIES[r[2]][1])}${r[6] > 0 ? ` · <strong class="text-[#0f172a]">₹${Number(r[6]).toLocaleString("en-IN")}</strong>` : " · Rate updating soon"}</div>
              </div>
              <button onclick="state.labQuote=state.labQuote.filter(x=>x!=='${r[0]}');updateLabResultsDom();updateLabQuoteBarDom();openLabQuoteSheet();" class="px-2 py-1 rounded-lg bg-[#f1f5f9] text-[#64748b] text-[10.5px] font-semibold cursor-pointer shrink-0">Remove</button>
            </div>
          `).join("")}
        </div>
        ${total > 0 ? `
          <div class="rounded-xl bg-[#f0f5ff] border border-[#c7d7f7] px-3 py-2 flex items-center justify-between mb-3 text-[12.5px]">
            <span class="font-semibold text-[#1e3a8a]">Estimated Subtotal (Priced)</span>
            <strong class="text-[#0f172a] tab-num">₹${total.toLocaleString("en-IN")}</strong>
          </div>
        ` : ""}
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

'''
src = src[:ds] + new_sheets_js + src[de:]

# 7. Update Hero copy, Priced filter tab, and Price sort options in renderVitals()
src = src.replace(
    'Explore <strong class="text-white">1,578</strong> lab tests, health panels &amp; specialty checks. Individual rates are being finalized — tap any test to request today\'s quote.',
    'Explore <strong class="text-white">1,578</strong> diagnostics — <strong class="text-white">${counts.priced}</strong> tests now priced directly from our partner sheet. Others show blank until finalized.'
)
src = src.replace(
    '<div class="text-[10.5px] font-bold text-[#0f172a] leading-tight">Rates Coming Soon</div>',
    '<div class="text-[10.5px] font-bold text-[#0f172a] leading-tight">${counts.priced} Priced Live</div>'
)
src = src.replace(
    '''              ["all", `All (${counts.all.toLocaleString()})`],
              ["1", `Panels (${counts.pkg})`],''',
    '''              ["all", `All (${counts.all.toLocaleString()})`],
              ["priced", `Priced (${counts.priced})`],
              ["1", `Panels (${counts.pkg})`],'''
)
src = src.replace(
    '''              <option value="markers" ${state.labSort === "markers" ? "selected" : ""}>Sort: Most Markers</option>''',
    '''              <option value="markers" ${state.labSort === "markers" ? "selected" : ""}>Sort: Most Markers</option>
              <option value="price_asc" ${state.labSort === "price_asc" ? "selected" : ""}>Sort: Price Low → High</option>
              <option value="price_desc" ${state.labSort === "price_desc" ? "selected" : ""}>Sort: Price High → Low</option>'''
)

with open(APP_PATH, "w", encoding="utf-8") as f:
    f.write(src)

print(f"Patched {APP_PATH} ({len(src):,} chars)")
