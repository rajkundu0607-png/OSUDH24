#!/usr/bin/env python3
"""Generate complete print-ready HTML & PDF for ALL 1,578 Apollo 24|7 Lab Tests & Packages."""

import html
import json
import os
import re

OUT = "/Users/raj/.gemini/antigravity/scratch/Osudh24"
DATA_PATH = os.path.join(OUT, "Apollo247_All_Lab_Tests.json")
HTML_PATH = os.path.join(OUT, "osudh24_assets/artifacts/apollo247_complete_lab_tests_catalog.html")

d = json.load(open(DATA_PATH, encoding="utf-8"))
priced = d["priced_catalog"]
sitemap_only = d["sitemap_only_catalog"]
prohealth = d["prohealth_hospital_programs"]
cats = d["categories_summary"]


def clean_display_name(name):
    # Trim overly long embedded description suffixes (e.g., "60 Tests: GLUCOSE, ...")
    n = re.sub(r"\s+\d+\s+Tests?:\s+.*$", "", name, flags=re.I)
    n = re.sub(r"\s+Also Known As.*$", "", n, flags=re.I)
    n = re.sub(r"\s+", " ", n).strip()
    if len(n) > 78:
        n = n[:75].rstrip() + "..."
    return n


def esc(s):
    return html.escape(str(s or ""))


def fmt_inr(v):
    if v is None or v == "":
        return "—"
    return f"₹{int(v):,}"


packages = [r for r in priced if r["type"] == "Package"]
tests = [r for r in priced if r["type"] != "Package"]

# Render category chips
cat_rows = "".join(
    f'<div class="cat-chip"><span>{esc(k)}</span><strong>{v}</strong></div>'
    for k, v in sorted(cats.items())
)

# Render ProHealth cards
ph_rows = "".join(
    f'''<tr>
      <td><strong>{esc(p["name"])}</strong></td>
      <td>{esc(p["note"])}</td>
      <td class="right"><strong>{fmt_inr(p["price"])}</strong></td>
    </tr>'''
    for p in prohealth
)

# Render Packages table
pkg_rows = []
for i, r in enumerate(packages, 1):
    nm = clean_display_name(r["name"])
    badge_txt = ""
    if r.get("badge"):
        badge_txt = f'<span class="b">{esc(r["badge"][:28])}</span>'
    cat_txt = ", ".join(r.get("categories", [])[:2])
    if cat_txt:
        cat_txt = f'<div class="sub">{esc(cat_txt)}</div>'
    pkg_rows.append(
        f'''<tr>
          <td class="idx">{i}</td>
          <td><strong>{esc(nm)}</strong>{cat_txt}</td>
          <td class="center">{r["params"] if r["params"] else "—"}</td>
          <td class="right"><strong>{fmt_inr(r["price_inr"])}</strong></td>
          <td class="right mrp">{fmt_inr(r["mrp_inr"])}</td>
          <td class="center disc">{esc(r["discount"] or "—")}</td>
          <td>{badge_txt or "—"}</td>
        </tr>'''
    )

# Render Individual Tests table
test_rows = []
for i, r in enumerate(tests, 1):
    nm = clean_display_name(r["name"])
    badge_txt = ""
    if r.get("badge"):
        bt = r["badge"]
        if "10-Hour" in bt:
            badge_txt = '<span class="b blue">10-Hr Guar.</span>'
        elif "12" in bt:
            badge_txt = '<span class="b">12-Hr</span>'
        elif "LIMITED" in bt.upper():
            badge_txt = '<span class="b orange">Limited</span>'
        elif "VALUE" in bt.upper():
            badge_txt = '<span class="b orange">Value</span>'
        else:
            badge_txt = f'<span class="b">{esc(bt[:22])}</span>'
    test_rows.append(
        f'''<tr>
          <td class="idx">{i}</td>
          <td>{esc(nm)}</td>
          <td class="center">{r["params"] if r["params"] else "—"}</td>
          <td class="right"><strong>{fmt_inr(r["price_inr"])}</strong></td>
          <td class="right mrp">{fmt_inr(r["mrp_inr"])}</td>
          <td class="center disc">{esc(r["discount"] or "—")}</td>
          <td>{badge_txt}</td>
        </tr>'''
    )

# Render 685 Sitemap-only entries in compact 3-column list
sm_items = "".join(
    f'<div class="sm-item">{i}. {esc(clean_display_name(r["name"]))}</div>'
    for i, r in enumerate(sitemap_only, 1)
)

doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Apollo 24|7 — Complete Lab Tests &amp; Packages Catalog ({len(priced) + len(sitemap_only) + len(prohealth):,} Items)</title>
<style>
  @page {{
    size: A4;
    margin: 9mm 9mm 11mm 9mm;
    @bottom-left {{
      content: "Apollo 24|7 Complete Lab Tests Catalog · Extracted 29 Dec 2026 (Delhi Pricing)";
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      font-size: 6.6pt;
      color: #6b7280;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      font-size: 6.6pt;
      color: #6b7280;
    }}
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #111827;
    font-size: 6.8pt;
    line-height: 1.25;
    margin: 0;
    padding: 0;
    background: #fff;
  }}
  .hero {{
    background: linear-gradient(135deg, #1e3a8a 0%, #2757bd 72%, #3b6fd8 100%);
    color: #fff;
    padding: 18px 22px;
    border-radius: 12px;
    margin-bottom: 11px;
    position: relative;
    overflow: hidden;
  }}
  .hero-accent {{
    position: absolute; right: -30px; top: -30px;
    width: 145px; height: 145px; border-radius: 50%;
    background: rgba(249, 115, 22, 0.25);
  }}
  .hero-badge {{
    display: inline-block; background: #f97316; color: #fff;
    font-size: 6.8pt; font-weight: 700; letter-spacing: 0.08em;
    text-transform: uppercase; padding: 2.5px 9px; border-radius: 999px; margin-bottom: 7px;
  }}
  .hero h1 {{
    font-size: 20pt; font-weight: 800; margin: 0 0 4px 0; letter-spacing: -0.02em;
  }}
  .hero h1 em {{
    font-family: Georgia, "Times New Roman", serif; font-style: italic; font-weight: 600; color: #ffedd5;
  }}
  .hero p {{ margin: 0; font-size: 8.3pt; color: #dbeafe; }}
  .meta-strip {{
    display: flex; flex-wrap: wrap; gap: 14px; margin-top: 10px; padding-top: 8px;
    border-top: 1px solid rgba(255,255,255,0.22); font-size: 7.2pt; color: #eff6ff;
  }}
  .kpi-row {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 11px;
  }}
  .kpi {{
    border: 1px solid #e5e7eb; border-radius: 8px; padding: 8px 10px; background: #f8fafc;
  }}
  .kpi.orange {{ background: #fff7ed; border-color: #fed7aa; }}
  .kpi.blue {{ background: #f0f5ff; border-color: #c7d7f7; }}
  .kpi-num {{ font-size: 15pt; font-weight: 800; color: #2757bd; line-height: 1.1; }}
  .kpi.orange .kpi-num {{ color: #ea580c; }}
  .kpi-label {{
    font-size: 6.5pt; color: #4b5563; text-transform: uppercase;
    letter-spacing: 0.04em; font-weight: 700; margin-top: 2px;
  }}
  h2 {{
    font-size: 10.6pt; font-weight: 800; color: #1e3a8a;
    border-bottom: 2px solid #2757bd; padding-bottom: 2.5px;
    margin: 10px 0 5px 0; break-after: avoid;
  }}
  h2 .tag {{
    display: inline-block; background: #2757bd; color: #fff;
    font-size: 7.4pt; font-weight: 700; padding: 1px 6px; border-radius: 4px;
    margin-right: 6px; vertical-align: middle;
  }}
  h2 em {{
    font-family: Georgia, "Times New Roman", serif; font-style: italic;
    font-weight: 600; color: #ea580c;
  }}
  .note {{
    font-size: 7pt; color: #374151; background: #fff7ed;
    border-left: 3px solid #f97316; padding: 6px 10px;
    border-radius: 0 6px 6px 0; margin: 6px 0 10px 0; break-inside: avoid;
  }}
  .cat-grid {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin: 5px 0 10px 0;
  }}
  .cat-chip {{
    display: flex; justify-content: space-between; align-items: center;
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 5px;
    padding: 3px 6px; font-size: 6.45pt; break-inside: avoid;
  }}
  .cat-chip strong {{
    background: #dbeafe; color: #1e40af; padding: 0.5px 4.5px;
    border-radius: 999px; font-size: 6.1pt; margin-left: 4px;
  }}
  table {{
    width: 100%; border-collapse: collapse; margin: 2px 0 8px 0; font-size: 6.35pt;
  }}
  thead {{ display: table-header-group; }}
  tr {{ break-inside: avoid; }}
  th {{
    background: #1e40af; color: #fff; text-align: left;
    padding: 3.5px 4.5px; font-weight: 700; font-size: 6.2pt;
    border: 1px solid #1e40af;
  }}
  th.center, td.center {{ text-align: center; }}
  th.right, td.right {{ text-align: right; }}
  td {{
    padding: 2.15px 4.5px; border: 1px solid #e5e7eb; vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: #f8fafc; }}
  td.idx {{ color: #6b7280; text-align: center; font-size: 5.9pt; width: 22px; }}
  td.mrp {{ color: #6b7280; text-decoration: line-through; }}
  td.disc {{ color: #ea580c; font-weight: 700; }}
  .sub {{ font-size: 5.7pt; color: #64748b; margin-top: 0.5px; }}
  .b {{
    display: inline-block; font-size: 5.6pt; font-weight: 700;
    padding: 0.8px 4px; border-radius: 999px; background: #f1f5f9; color: #334155;
    white-space: nowrap;
  }}
  .b.blue {{ background: #dbeafe; color: #1e40af; }}
  .b.orange {{ background: #ffedd5; color: #c2410c; }}
  .sm-grid {{
    column-count: 3; column-gap: 10px; font-size: 6.1pt; line-height: 1.32;
  }}
  .sm-item {{
    padding: 1.4px 0; border-bottom: 0.5px dotted #e5e7eb; break-inside: avoid;
  }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="hero">
  <div class="hero-accent"></div>
  <div class="hero-badge">Complete Live Catalog Extract</div>
  <h1>Apollo 24|7 — Complete <em>Lab Tests</em> Catalog</h1>
  <p>Every lab test, health checkup package, category listing, Apollo ProHealth hospital program, and diagnostic sitemap entry extracted directly from Apollo 24|7's Lab Tests section.</p>
  <div class="meta-strip">
    <div><strong>Source:</strong> apollo247.com/lab-tests · all-lab-tests · diagnostic-sitemap</div>
    <div><strong>Pricing Baseline:</strong> Delhi (default location)</div>
    <div><strong>Extracted:</strong> 29 Dec 2026</div>
  </div>
</div>

<div class="kpi-row">
  <div class="kpi blue">
    <div class="kpi-num">{len(priced) + len(sitemap_only) + len(prohealth):,}</div>
    <div class="kpi-label">Total Unique Entries</div>
  </div>
  <div class="kpi">
    <div class="kpi-num">{len(priced):,}</div>
    <div class="kpi-label">Priced Tests &amp; Packages</div>
  </div>
  <div class="kpi orange">
    <div class="kpi-num">{len(packages)} + 3</div>
    <div class="kpi-label">Packages + ProHealth</div>
  </div>
  <div class="kpi">
    <div class="kpi-num">{len(sitemap_only):,}</div>
    <div class="kpi-label">Extra Sitemap Listings</div>
  </div>
</div>

<div class="note">
  <strong>How this complete list was compiled:</strong>
  (1) All <strong>784</strong> cards paginated across all <strong>66 pages</strong> of <code>/lab-tests-category/all-lab-tests</code>;
  (2) All curated nav-bar lists (<code>Top Booked 44</code>, <code>Popular Packages 33</code>, <code>Full Body 25</code>, <code>Women Wellness 12</code>, <code>Popular Tests 14</code>, <code>ProHealth 3</code>);
  (3) All <strong>44</strong> populated diagnostic category pages from <code>/static/diagnostic-categories/1</code>; and
  (4) Both diagnostic sitemaps (<code>/static/diagnostic-sitemap/1</code> &amp; <code>/2</code> — <strong>1,575 unique URLs</strong> total). Merging &amp; deduplicating gives <strong>{len(priced):,} priced items</strong> + <strong>{len(sitemap_only):,} additional sitemap-only entries</strong> + <strong>3 ProHealth hospital programs</strong>.
</div>

<h2><span class="tag">1</span> Apollo ProHealth — <em>Hospital Health Check Programs (3)</em></h2>
<table>
  <thead>
    <tr><th style="width: 38%;">Program Name</th><th style="width: 47%;">Description</th><th class="right" style="width: 15%;">Starting Price</th></tr>
  </thead>
  <tbody>{ph_rows}</tbody>
</table>

<h2><span class="tag">2</span> All Diagnostic Categories Extracted — <em>{len(cats)} Categories</em></h2>
<div class="cat-grid">{cat_rows}</div>

<h2 class="page-break"><span class="tag">3</span> Health Checkup Packages &amp; Curated Panels — <em>{len(packages)} Priced Packages</em></h2>
<table>
  <thead>
    <tr>
      <th class="center" style="width: 4%;">#</th>
      <th style="width: 44%;">Package Name &amp; Category</th>
      <th class="center" style="width: 7%;">Tests</th>
      <th class="right" style="width: 10%;">Price</th>
      <th class="right" style="width: 10%;">MRP</th>
      <th class="center" style="width: 8%;">Off</th>
      <th style="width: 17%;">Badge / TAT</th>
    </tr>
  </thead>
  <tbody>{"".join(pkg_rows)}</tbody>
</table>

<h2 class="page-break"><span class="tag">4</span> All Priced Individual Lab Tests &amp; Profiles — <em>{len(tests)} Items (A–Z)</em></h2>
<table>
  <thead>
    <tr>
      <th class="center" style="width: 4%;">#</th>
      <th style="width: 49%;">Test / Profile Name</th>
      <th class="center" style="width: 7%;">Tests</th>
      <th class="right" style="width: 9%;">Price</th>
      <th class="right" style="width: 9%;">MRP</th>
      <th class="center" style="width: 7%;">Off</th>
      <th style="width: 15%;">TAT / Badge</th>
    </tr>
  </thead>
  <tbody>{"".join(test_rows)}</tbody>
</table>

<h2 class="page-break"><span class="tag">5</span> Additional Diagnostic Sitemap Listings — <em>{len(sitemap_only)} Entries (A–Z)</em></h2>
<p style="font-size:6.6pt; color:#4b5563; margin:0 0 6px 0;">Additional unique <code>/lab-tests/&lt;slug&gt;</code> entries listed in Apollo 24|7's official diagnostic sitemaps (specialty, allergy, genetic, regional, or historical tests not displayed in the priced Delhi listing cards above).</p>
<div class="sm-grid">{sm_items}</div>

</body>
</html>
"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(doc)

print(f"Wrote {HTML_PATH} ({len(doc):,} bytes)")
print(f"Packages: {len(packages)} | Tests: {len(tests)} | ProHealth: {len(prohealth)} | Sitemap-only: {len(sitemap_only)} | TOTAL: {len(packages)+len(tests)+len(prohealth)+len(sitemap_only)}")
