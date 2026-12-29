#!/usr/bin/env python3
"""Parse all extracted Apollo 24|7 Lab Tests JSON files into clean CSV, JSON, and print-ready PDF HTML."""

import csv
import html
import json
import os
import re
from collections import defaultdict

RAW = "/Users/raj/.gemini/antigravity/scratch/Osudh24/apollo_raw_data"
OUT = "/Users/raj/.gemini/antigravity/scratch/Osudh24"


def load(fn):
    return json.load(open(os.path.join(RAW, fn), encoding="utf-8"))["value"]


def norm_slug(slug):
    s = slug.strip().lower()
    s = re.sub(r"^/lab-tests/", "", s)
    s = s.split("?")[0].strip("/")
    s = re.sub(r"-c-delhi$", "", s)
    return s


def slug_to_title(slug):
    words = slug.replace("-", " ").split()
    acr = {
        "cbc", "hba1c", "fbs", "ppbs", "rbs", "lft", "kft", "rft", "tsh", "t3", "t4",
        "ft3", "ft4", "crp", "esr", "ecg", "eeg", "mri", "ct", "usg", "pcr", "rt",
        "dna", "rna", "hiv", "hbsag", "hcv", "hav", "hbv", "hev", "hdv", "vdrl", "rpr",
        "tpha", "igg", "igm", "iga", "ige", "psa", "cea", "afp", "ca", "hcg", "lh",
        "fsh", "amh", "dhea", "acth", "pth", "shbg", "dht", "ana", "anf", "anca",
        "ccp", "aslo", "aso", "ada", "ldh", "cpk", "ck", "mb", "sgot", "sgpt", "ast",
        "alt", "alp", "ggt", "ggtp", "bun", "egfr", "gfr", "acr", "tibc", "uibc",
        "mcv", "mch", "mchc", "rdw", "pcv", "tlc", "dlc", "rbc", "wbc", "mpv", "inr",
        "pt", "aptt", "bt", "ct", "bnp", "nt", "pro", "il", "tnf", "igg4", "hla",
        "b27", "pcod", "pcos", "std", "sti", "tb", "afb", "zn", "ihc", "fish", "ngs",
        "brca", "egfr", "kras", "nras", "braf", "alk", "ros1", "her2", "er", "pr",
        "cmv", "ebv", "hsv", "vzv", "hpv", "rsv", "h1n1", "covid", "sars", "cov",
        "igg", "igm", "elisa", "clia", "hplc", "gcms", "lcms", "feno", "homa", "ir",
        "vldl", "hdl", "ldl", "lp", "pla2", "ra", "rf", "sle", "apl", "apla", "b2g",
        "g6pd", "dmd", "sma", "cftr", "pdw", "cbp", "fbc", "vma", "hiia", "5hiaa",
        "usg", "fnac", "pap", "lbc", "dvt", "d", "b12", "b6", "b1", "b2", "vit",
        "tpo", "tg", "tsi", "tbg", "hb", "ii", "iii", "iv", "vi", "vii", "viii", "ix",
        "x", "xi", "xii", "xiii", "25oh", "oh", "24h", "hrs", "hr", "gm", "mg",
        "dd", "cd3", "cd4", "cd8", "cd19", "cd20", "cd45", "cd68", "cd99", "cd138",
        "kda", "mpo", "pr3", "ss", "ssa", "ssb", "scl", "ro", "la", "sm", "rnp",
    }
    out = []
    for w in words:
        if w in acr or re.match(r"^(cd\d+|ca\d+|b\d+|t\d+|ft\d+|h\d+n\d+|covid\d+)$", w):
            out.append(w.upper())
        else:
            out.append(w.capitalize())
    return " ".join(out)


def parse_card_text(text):
    t = re.sub(r"\s+", " ", text).strip()
    t = re.sub(r"\s+Add\s*$", "", t, flags=re.I)

    # Extract price / MRP / discount
    price = mrp = disc = None
    m_p = re.search(r"₹\s*([\d,]+)\s*\(\s*₹\s*([\d,]+)\s*\)\s*(\d+%)\s*off", t, flags=re.I)
    if m_p:
        price = int(m_p.group(1).replace(",", ""))
        mrp = int(m_p.group(2).replace(",", ""))
        disc = m_p.group(3)
        t = t[:m_p.start()].strip()
    else:
        m_p2 = re.search(r"₹\s*([\d,]+)", t)
        if m_p2:
            price = int(m_p2.group(1).replace(",", ""))
            t = t[:m_p2.start()].strip()

    # Extract tests included
    params = None
    m_cnt = re.search(r"(\d+)\s+Tests?\s+Included", t, flags=re.I)
    if m_cnt:
        params = int(m_cnt.group(1))
        name = t[:m_cnt.start()].strip()
        rest = t[m_cnt.end():].strip()
    else:
        # fallback badge split
        m_b = re.search(r"(10-Hour Report Guarantee|Earliest reports?|LIMITED PERIOD ONLY|VALUE FOR MONEY|RECOMMENDED FOR|Smart Report|TOP DEAL|BEST SELLER)", t, flags=re.I)
        if m_b:
            name = t[:m_b.start()].strip()
            rest = t[m_b.start():].strip()
        else:
            name = t
            rest = ""

    # Clean leading tags if any
    badge = rest.strip()
    badge = re.sub(r"\s+", " ", badge)
    if len(badge) > 55:
        badge = badge[:52] + "..."

    # Detect clean type heuristic
    name = re.sub(r"\s+", " ", name).strip(" -|")
    return {
        "name": name,
        "params": params,
        "price": price,
        "mrp": mrp,
        "discount": disc,
        "badge": badge,
    }


# 1. Load all 784 priced items from all-lab-tests (pages 1..66)
all_files = [
    "step_85.json", "step_87.json", "step_89.json", "step_91.json", "step_93.json",
    "step_98.json", "step_100.json", "step_102.json", "step_104.json", "step_106.json",
]

items_by_slug = {}
raw_card_total = 0

def upsert_item(slug_raw, text, is_pkg_hint=False, category=None, source=None):
    slug = norm_slug(slug_raw)
    if not slug:
        return
    parsed = parse_card_text(text)
    if slug not in items_by_slug:
        items_by_slug[slug] = {
            "slug": slug,
            "name": parsed["name"] or slug_to_title(slug),
            "params": parsed["params"],
            "price": parsed["price"],
            "mrp": parsed["mrp"],
            "discount": parsed["discount"],
            "badge": parsed["badge"],
            "is_package": bool(is_pkg_hint),
            "categories": set(),
            "sources": set(),
            "priced": parsed["price"] is not None,
        }
    else:
        rec = items_by_slug[slug]
        if (not rec["priced"]) and parsed["price"] is not None:
            rec["price"] = parsed["price"]
            rec["mrp"] = parsed["mrp"]
            rec["discount"] = parsed["discount"]
            rec["priced"] = True
        if rec["params"] is None and parsed["params"] is not None:
            rec["params"] = parsed["params"]
        if not rec["badge"] and parsed["badge"]:
            rec["badge"] = parsed["badge"]
        if is_pkg_hint:
            rec["is_package"] = True
        if parsed["name"] and len(parsed["name"]) > len(rec["name"]) and "₹" not in parsed["name"]:
            rec["name"] = parsed["name"]

    if category:
        items_by_slug[slug]["categories"].add(category)
    if source:
        items_by_slug[slug]["sources"].add(source)


for fn in all_files:
    val = load(fn)
    pages = val.get("pages", [])
    for p in pages:
        for entry in p.get("items", []):
            raw_card_total += 1
            if isinstance(entry, list):
                slug_raw, txt = entry[0], entry[1]
                is_pkg = bool(entry[2]) if len(entry) > 2 else False
                upsert_item(slug_raw, txt, is_pkg_hint=is_pkg, source="all-lab-tests")
            elif isinstance(entry, dict):
                upsert_item(entry.get("slug") or entry.get("href", ""), entry.get("text", ""), is_pkg_hint=entry.get("isPkgImg", False), source="all-lab-tests")

print(f"All-Lab-Tests raw cards: {raw_card_total}, unique slugs so far: {len(items_by_slug)}")

# 2. Load curated listings (Popular Packages 33, Top Booked 44, Full Body 25, Women Wellness 12, Popular Tests 14)
d22 = load("step_22.json")
for pg in d22.get("pkgPages", []):
    for it in pg.get("items", []):
        upsert_item(it.get("href", ""), it.get("text", ""), is_pkg_hint=True, category="Popular Packages", source="popular-packages")

d28 = load("step_28.json")
for pg in d28.get("topPages", []):
    for it in pg.get("items", []):
        if isinstance(it, dict):
            upsert_item(it.get("href") or it.get("slug", ""), it.get("text", ""), category="Top Booked", source="top-booked")
        elif isinstance(it, list):
            upsert_item(it[0], it[1], category="Top Booked", source="top-booked")

d44 = load("step_44.json")
for pg in d44.get("fbPages", []):
    for it in pg.get("items", []):
        if isinstance(it, dict):
            upsert_item(it.get("href") or it.get("slug", ""), it.get("text", ""), is_pkg_hint=True, category="Full Body Checkup", source="full-body")
        elif isinstance(it, list):
            upsert_item(it[0], it[1], is_pkg_hint=True, category="Full Body Checkup", source="full-body")

for it in d44.get("wwItems", []):
    if isinstance(it, dict):
        upsert_item(it.get("href") or it.get("slug", ""), it.get("text", ""), category="Women Wellness", source="women-wellness")
    elif isinstance(it, list):
        upsert_item(it[0], it[1], category="Women Wellness", source="women-wellness")

d157 = load("step_157.json")
pt = d157.get("popularTests", {})
for pk in ("p1", "p2"):
    for entry in pt.get(pk, []):
        if isinstance(entry, list):
            is_pkg = len(entry) > 1 and str(entry[1]).upper() == "PACKAGE"
            txt = entry[2] if len(entry) > 2 else entry[1]
            upsert_item(entry[0], txt, is_pkg_hint=is_pkg, category="Popular Tests", source="popular-tests")

# 3. Load all 46 category JSONs
cat_files = ["step_116.json", "step_118.json", "step_128.json", "step_130.json", "step_132.json", "step_134.json", "step_136.json", "step_151.json", "step_153.json"]
cat_counts = {}
for fn in cat_files:
    val = load(fn)
    for k, v in val.items():
        if k in ("apolloProhealth", "delhiLanding"):
            continue
        if not isinstance(v, dict):
            continue
        cat_name = k.replace("-", " ").title()
        cat_items_seen = 0
        pages_list = v.get("pages", [])
        if pages_list:
            for pg in pages_list:
                for it in pg.get("items", []):
                    cat_items_seen += 1
                    if isinstance(it, dict):
                        upsert_item(it.get("slug") or it.get("href", ""), it.get("text", ""), is_pkg_hint=it.get("isPkgImg", False), category=cat_name, source="category")
                    elif isinstance(it, list):
                        upsert_item(it[0], it[1], category=cat_name, source="category")
        elif "items" in v:
            for it in v["items"]:
                cat_items_seen += 1
                if isinstance(it, dict):
                    upsert_item(it.get("slug") or it.get("href", ""), it.get("text", ""), is_pkg_hint=it.get("isPkgImg", False), category=cat_name, source="category")
                elif isinstance(it, list):
                    upsert_item(it[0], it[1], category=cat_name, source="category")
        if cat_items_seen > 0:
            cat_counts[cat_name] = cat_counts.get(cat_name, 0) + cat_items_seen

# Detect packages from naming too if not already marked
for rec in items_by_slug.values():
    nl = rec["name"].lower()
    if any(w in nl for w in ["package", "checkup", "check-up", "panel", "wellness", "profile", "screen", "care", "combo"]) and (rec["params"] or 0) >= 6:
        # keep careful distinction: single clinical profiles like Lipid Profile (8) can be called Test/Profile
        if any(w in nl for w in ["package", "checkup", "check-up", "wellness", "annual health", "full body", "tax saver", "senior citizen", "festive", "wintercare", "good health", "prime", "platinum", "superior", "master", "comprehensive"]):
            rec["is_package"] = True

# 4. Load full diagnostic sitemap slugs (page 1 & page 2)
sitemap_slugs = []
def add_slugs(lst):
    for s in lst:
        if isinstance(s, str):
            sitemap_slugs.append(norm_slug(s))
        elif isinstance(s, list) and s:
            sitemap_slugs.append(norm_slug(s[0]))

add_slugs(load("step_66.json").get("slice_0_220", []))
for fn, key in [
    ("step_68.json", None), ("step_70.json", None), ("step_72.json", None),
    ("step_74.json", "p1_900_end"), ("step_74.json", "p2_0_150"),
    ("step_76.json", None), ("step_79.json", "p2_370_end"),
]:
    v = load(fn)
    if key:
        add_slugs(v.get(key, []))
    else:
        for vk, vv in v.items():
            if isinstance(vv, list) and ("slice" in vk or "p1_" in vk or "p2_" in vk or vk == "items"):
                add_slugs(vv)

sitemap_unique = sorted(set(s for s in sitemap_slugs if s and not s.startswith("http")))

# Merge sitemap-only slugs
sitemap_only = []
for s in sitemap_unique:
    if s not in items_by_slug:
        sitemap_only.append({"slug": s, "name": slug_to_title(s)})

# 5. ProHealth hospital programs
prohealth = [
    {"name": "Apollo ProHealth Super", "price": 8200, "note": "Hospital-based preventive health check"},
    {"name": "Apollo ProHealth Executive Health Program", "price": 10200, "note": "Hospital-based executive checkup"},
    {"name": "Apollo ProHealth Regal Whole Body Program", "price": 16600, "note": "Hospital-based comprehensive whole body program"},
]

priced_items = sorted([r for r in items_by_slug.values() if r["priced"]], key=lambda x: (0 if x["is_package"] else 1, x["name"].lower()))
unpriced_items = sorted([r for r in items_by_slug.values() if not r["priced"]], key=lambda x: x["name"].lower())

pkg_items = [r for r in priced_items if r["is_package"]]
test_items = [r for r in priced_items if not r["is_package"]]

print(f"Total unique slugs in priced+category dataset: {len(items_by_slug)}")
print(f"  Priced total: {len(priced_items)} (Packages: {len(pkg_items)}, Individual Tests/Profiles: {len(test_items)})")
print(f"  Unpriced from categories: {len(unpriced_items)}")
print(f"Total diagnostic sitemap unique slugs: {len(sitemap_unique)}")
print(f"  Sitemap-ONLY (not in priced catalog): {len(sitemap_only)}")
print(f"  Categories parsed: {len(cat_counts)}")
print(f"GRAND TOTAL unique Apollo lab tests/packages/slugs: {len(items_by_slug) + len(sitemap_only)}")

# Check parse anomalies (any name with ₹ or empty)
bad = [r for r in priced_items if not r["name"] or "₹" in r["name"]]
print(f"Parse anomalies in priced items: {len(bad)}")
if bad:
    print("Sample bad:", bad[:3])

# Save clean JSON & CSV
out_json = {
    "source": "https://www.apollo247.com/lab-tests (Delhi default pricing)",
    "extracted_date": "2026-12-29",
    "summary": {
        "priced_total": len(priced_items),
        "packages_count": len(pkg_items),
        "individual_tests_count": len(test_items),
        "category_listings_count": len(cat_counts),
        "sitemap_unique_total": len(sitemap_unique),
        "sitemap_only_count": len(sitemap_only),
        "grand_total_unique": len(items_by_slug) + len(sitemap_only) + len(prohealth),
    },
    "prohealth_hospital_programs": prohealth,
    "categories_summary": dict(sorted(cat_counts.items())),
    "priced_catalog": [
        {
            "slug": r["slug"],
            "name": r["name"],
            "type": "Package" if r["is_package"] else "Test",
            "params": r["params"],
            "price_inr": r["price"],
            "mrp_inr": r["mrp"],
            "discount": r["discount"],
            "badge": r["badge"],
            "categories": sorted(r["categories"]),
        }
        for r in priced_items
    ],
    "sitemap_only_catalog": sitemap_only,
}
with open(os.path.join(OUT, "Apollo247_All_Lab_Tests.json"), "w", encoding="utf-8") as f:
    json.dump(out_json, f, indent=2, ensure_ascii=False)

with open(os.path.join(OUT, "Apollo247_All_Lab_Tests.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Name", "Type", "Params", "Price (INR)", "MRP (INR)", "Discount", "Badge / TAT", "Categories", "Source", "Slug"])
    for r in priced_items:
        w.writerow([r["name"], "Package" if r["is_package"] else "Test", r["params"] or "", r["price"] or "", r["mrp"] or "", r["discount"] or "", r["badge"], "; ".join(sorted(r["categories"])), "Priced Catalog", r["slug"]])
    for r in unpriced_items:
        w.writerow([r["name"], "Package" if r["is_package"] else "Test", r["params"] or "", "", "", "", r["badge"], "; ".join(sorted(r["categories"])), "Category Listing", r["slug"]])
    for r in sitemap_only:
        w.writerow([r["name"], "Test/Listing", "", "", "", "", "", "", "Diagnostic Sitemap", r["slug"]])
    for r in prohealth:
        w.writerow([r["name"], "Hospital Program", "", r["price"], "", "", r["note"], "Apollo ProHealth", "ProHealth", ""])

print("Saved Apollo247_All_Lab_Tests.json and Apollo247_All_Lab_Tests.csv")