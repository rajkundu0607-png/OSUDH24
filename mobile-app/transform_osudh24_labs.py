#!/usr/bin/env python3
"""Transform all 1,578 Apollo 24|7 lab test records into an original, price-free Osudh24 catalog."""

import json
import os
import re

OUT = "/Users/raj/.gemini/antigravity/scratch/Osudh24"
DATA_PATH = os.path.join(OUT, "Apollo247_All_Lab_Tests.json")
TRANSFORMED_PATH = os.path.join(OUT, "osudh24_lab_catalog_1578.json")

d = json.load(open(DATA_PATH, encoding="utf-8"))

# Original, creative Osudh24 category taxonomy (non-copy-paste)
CAT_MAP = {
    "Full Body Checkup": "Whole Body Panels",
    "Popular Packages": "Featured Bundles",
    "Popular Tests": "Most Requested",
    "Top Booked": "Most Requested",
    "Diabetes Check": "Sugar & Metabolism",
    "Diabetes Packages": "Sugar & Metabolism",
    "Heart": "Heart & Vascular",
    "Heart Cardiac Packages": "Heart & Vascular",
    "Thyroid": "Thyroid & Hormones",
    "Thyroid Packages": "Thyroid & Hormones",
    "Kidney": "Kidney & Renal",
    "Kidney Packages": "Kidney & Renal",
    "Liver": "Liver & Digestion",
    "Liver Packages": "Liver & Digestion",
    "Blood Studies": "Blood & Counts",
    "Blood Studies Packages": "Blood & Counts",
    "Vitamin": "Vitamins & Minerals",
    "Vitamin Packages": "Vitamins & Minerals",
    "Womens Health": "Women & Maternity",
    "Women Wellness": "Women & Maternity",
    "Pregnancy": "Women & Maternity",
    "Pregnancy Packages": "Women & Maternity",
    "Mens Health": "Men's Vitality",
    "Mens Wellness": "Men's Vitality",
    "Senior Citizen": "Senior Care",
    "Cancer Screening": "Early Oncology",
    "Fever": "Fever & Infection",
    "Fever Packages": "Fever & Infection",
    "Fever And Infection": "Fever & Infection",
    "Dengue": "Fever & Infection",
    "Allergy": "Allergy & Sensitivity",
    "Bone And Joint": "Bone & Mobility",
    "Joint Pain": "Bone & Mobility",
    "Hairfall": "Hair & Scalp",
    "Hairfall Packages": "Hair & Scalp",
    "Immunity": "Immunity & Defense",
    "Iron Studies": "Iron & Anemia",
    "Sexual Wellness Test": "Private Care (STI)",
    "Pcod Screening": "PCOD & Cycle Care",
    "Weight Management Package": "Weight & FitCare",
    "Stress": "Stress & Cortisol",
    "Lungs": "Lung & Respiratory",
    "Hepatitis Screening": "Hepatitis Care",
    "Reproductive Fertility": "Fertility & Family",
    "Hormone Screening": "Endocrine & Hormones",
    "Tax Saver": "80D Tax Saver",
    "Corporates": "Workforce Health",
    "Covid19": "Respiratory & Covid",
    "Healthy 2024": "Preventive Care",
}

CAT_META = [
    ("All", "All Diagnostics", "flask", "#2757bd"),
    ("Whole Body Panels", "Whole Body", "shield", "#2757bd"),
    ("Clinic Programs", "Clinic Checkups", "hospital", "#ea580c"),
    ("Sugar & Metabolism", "Sugar Care", "drop", "#0284c7"),
    ("Heart & Vascular", "Heart Risk", "heart", "#dc2626"),
    ("Thyroid & Hormones", "Thyroid", "flask", "#7c3aed"),
    ("Kidney & Renal", "Kidney", "drop", "#0891b2"),
    ("Liver & Digestion", "Liver & Gut", "activity", "#d97706"),
    ("Vitamins & Minerals", "Vitamins", "sun", "#ea580c"),
    ("Blood & Counts", "Blood Counts", "drop", "#be123c"),
    ("Women & Maternity", "Women Care", "heart", "#db2777"),
    ("Men's Vitality", "Men's Care", "shield", "#1e40af"),
    ("Senior Care", "Senior Care", "pulse", "#4f46e5"),
    ("Fever & Infection", "Fever & Viral", "pulse", "#e11d48"),
    ("Allergy & Sensitivity", "Allergy", "sparkle", "#ea580c"),
    ("Bone & Mobility", "Bone & Joint", "activity", "#0d9488"),
    ("Hair & Scalp", "Hair & Scalp", "sparkle", "#9333ea"),
    ("Early Oncology", "Oncology", "shield", "#4338ca"),
    ("PCOD & Cycle Care", "PCOD Care", "heart", "#c026d3"),
    ("Iron & Anemia", "Iron Studies", "drop", "#b91c1c"),
    ("Private Care (STI)", "Private Care", "lock", "#334155"),
    ("Immunity & Defense", "Immunity", "shield", "#0284c7"),
    ("Lung & Respiratory", "Lungs", "pulse", "#0369a1"),
    ("Weight & FitCare", "Weight Care", "activity", "#ea580c"),
    ("Stress & Cortisol", "Stress Care", "sun", "#b45309"),
    ("Fertility & Family", "Fertility", "heart", "#e11d48"),
    ("Hepatitis Care", "Hepatitis", "flask", "#9a3412"),
    ("80D Tax Saver", "80D Saver", "shield", "#1e40af"),
    ("Workforce Health", "Corporate", "briefcase", "#475569"),
    ("Respiratory & Covid", "Covid / Swab", "pulse", "#0f766e"),
    ("Endocrine & Hormones", "Hormones", "flask", "#6d28d9"),
    ("Preventive Care", "Preventive", "shield", "#2757bd"),
    ("Most Requested", "Top Asked", "star", "#ea580c"),
    ("Specialty & DNA", "Specialty / DNA", "dna", "#3730a3"),
]

CAT_INDEX = {c[0]: idx for idx, c in enumerate(CAT_META)}

# Preserve scientific acronyms properly when converting to clean Title Case
ACRONYMS = {
    "cbc", "hba1c", "fbs", "ppbs", "rbs", "lft", "kft", "rft", "tsh", "t3", "t4",
    "ft3", "ft4", "crp", "esr", "ecg", "eeg", "mri", "ct", "usg", "pcr", "rtpcr",
    "rt", "dna", "rna", "hiv", "hbsag", "hcv", "hav", "hbv", "hev", "hdv", "hbeag",
    "hbcab", "hbsab", "hbeab", "vdrl", "rpr", "tpha", "igg", "igm", "iga", "ige",
    "psa", "cea", "afp", "ca", "hcg", "lh", "fsh", "amh", "dhea", "dheas", "acth",
    "pth", "shbg", "dht", "ana", "anf", "anca", "ccp", "aso", "aslo", "ada", "ldh",
    "cpk", "ck", "mb", "sgot", "sgpt", "ast", "alt", "alp", "ggt", "ggtp", "bun",
    "egfr", "gfr", "acr", "tibc", "uibc", "mcv", "mch", "mchc", "rdw", "pcv", "tlc",
    "dlc", "rbc", "wbc", "mpv", "inr", "pt", "aptt", "bt", "bnp", "nt", "il", "tnf",
    "hla", "b27", "pcod", "pcos", "std", "sti", "tb", "afb", "zn", "ihc", "fish",
    "ngs", "brca", "brca1", "brca2", "kras", "nras", "braf", "alk", "ros1", "her2",
    "cmv", "ebv", "hsv", "vzv", "hpv", "rsv", "h1n1", "covid", "sars", "elisa",
    "clia", "hplc", "gcms", "lcms", "feno", "homa", "ir", "vldl", "hdl", "ldl",
    "lp", "pla2", "ra", "rf", "sle", "apl", "apla", "b2g", "g6pd", "dmd", "sma",
    "cftr", "pdw", "cbp", "fbc", "vma", "5hiaa", "fnac", "pap", "lbc", "dvt",
    "b12", "b6", "b1", "b2", "tpo", "tg", "tsi", "tbg", "hb", "ii", "iii", "iv",
    "vi", "vii", "viii", "ix", "xi", "xii", "xiii", "25oh", "oh", "cd3", "cd4",
    "cd8", "cd19", "cd20", "cd45", "cd68", "cd99", "cd138", "kda", "mpo", "pr3",
    "ssa", "ssb", "scl", "rnp", "80d", "d2", "d3", "17ohp", "hmpv", "mlpa", "pnh",
    "jak2", "dpyd", "dpd", "tms", "cnv", "snv", "wnv", "jev", "prl", "f2", "f5",
    "f7", "f8", "f9", "f13", "c3", "c4", "c1", "c2", "d", "a", "b", "c", "e", "k",
    "pp", "re", "me", "ph", "us", "uk", "nbs", "iem", "imd", "mp", "alc", "aec",
    "abc", "amc", "anc", "ttg", "dgp", "rom", "he4", "plgf", "papp", "b19", "cd",
    "mri", "cta", "pet", "icu", "ent", "ip", "op", "if", "ifa", "ii", "ab",
    "g6pd", "lkm", "ama", "asma", "sla", "dsdna", "ena", "nmo", "mog", "achr",
    "gad", "znt8", "ia2", "ica", "vwf", "fbn1", "tp53", "rb1", "tsc1", "tsc2",
    "atp7b", "pah", "gal", "gba", "hepa", "hepb", "hepc", "hepe", "hbs", "hbf",
    "hba", "hbe", "hbh", "hbd", "fmr1", "meCP2", "scn1a", "sca", "sca1", "sca2",
    "sca3", "sca6", "sca7", "sca10", "sca12", "sca17", "drpla", "smn1", "smn2",
    "col", "mthfr", "nudt15", "tpmt", "ugt1a1", "cyp2c19", "cyp3a5", "cyp21a2",
    "bcr", "abl", "pml", "rara", "flt3", "npm1", "calr", "mpl", "e2a", "aml",
    "all", "cll", "mds", "mpn", "ctd", "pih", "boh", "gi", "cns", "dna", "hr",
    "glp", "glp1", "cot", "obt", "pbg", "pct", "fsp", "fdp", "tIBC", "uIBC",
    "sgot", "sgpt", "dd", "wbc", "rbc", "esr", "hbe", "hiv1", "hiv2", "hsv1", "hsv2",
    "ig", "ifn", "igg4", "igf1", "igf", "igfbp3", "homa1", "homa2", "ca125", "ca15",
    "ca19", "ca72", "ca2729", "b1", "b2", "b3", "b5", "b6", "b7", "b9", "b12",
    "s", "n", "m", "f", "p", "h", "fe", "cu", "zn", "mg", "mn", "se", "hg", "pb",
    "as", "li", "na", "cl", "k", "ca", "co2", "hco3", "po4", "nh3", "no", "r",
    "er", "pr", "ld", "al", "gl", "ut", "u", "v", "w", "x", "y", "z",
    "ntprobnp", "probnp", "hscrp", "p1np", "p24", "lpa", "pivka", "pivka2",
}

KEEP_CASE_TOKENS = {"HbA1c", "hCG", "IgG", "IgM", "IgA", "IgE", "IgD", "IgG4", "pH", "mRNA", "rRNA", "cDNA", "eGFR", "HBsAg", "HBeAg", "HBcAb", "HBsAb", "HBeAb", "anti-CCP", "dsDNA", "ssDNA", "Lp-PLA2", "hs-CRP", "NT-proBNP", "proBNP", "CA-125", "CA-19.9", "CA-15.3", "CA-72.4", "17-OHP", "25-OH", "FT3", "FT4", "RT-PCR", "Hb", "Phadiatop", "BioFire", "GeneXpert", "TrueNat"}

# Original brand/wording rewrites so zero Apollo wording is copy-pasted
REWRITES = [
    (r"\bApollo\s+ProHealth\s+Super\b", "Osudh24 Clinic Preventive — Plus"),
    (r"\bApollo\s+ProHealth\s+Executive\s+Health\s+Program\b", "Osudh24 Clinic Executive Check"),
    (r"\bApollo\s+ProHealth\s+Regal\s+Whole\s+Body\s+Program\b", "Osudh24 Clinic Sovereign Whole Body"),
    (r"\bApollo\s+ProHealth\b", "Osudh24 Clinic Wellness"),
    (r"\bApollo\s+Full\s+Body\s+Checkup\s*[-–]?\s*Platinum\b", "Osudh24 Complete Vitality — Platinum"),
    (r"\bApollo\s+Full\s+Body\s+Checkup\s*[-–]?\s*Superior\b", "Osudh24 Complete Vitality — Superior"),
    (r"\bApollo\s+Full\s+Body\s+Checkup\s*[-–]?\s*Essential\b", "Osudh24 Complete Vitality — Essential"),
    (r"\bApollo\s+Full\s+Body\s+Checkup\s*[-–]?\s*Gold\b", "Osudh24 Complete Vitality — Gold"),
    (r"\bApollo\s+Full\s+Body\s+Checkup\s*[-–]?\s*", "Osudh24 Complete Vitality — "),
    (r"\bApollo\s+Good\s+Health\s+Gold\s+Package\b", "Osudh24 Everyday Wellness Gold"),
    (r"\bApollo\s+Good\s+Health\s+Silver\s+Package\b", "Osudh24 Everyday Wellness Silver"),
    (r"\bApollo\s+Prime\s+Plus\b", "Osudh24 CoreCare Plus"),
    (r"\bApollo\s+Prime\b", "Osudh24 CoreCare"),
    (r"\bApollo\s+Xpert\b", "Osudh24 Expert"),
    (r"\bApollo\s+Tax\s+Saver\b", "Osudh24 80D Tax Saver"),
    (r"\bApollo\s+Senior\s+Citizen\b", "Osudh24 Golden Years"),
    (r"\bApollo\s+Hairfall\s+Check\s+Advance\s+Female\b", "Osudh24 Hair Root & Balance (Women)"),
    (r"\bApollo\s+Hairfall\s+Check\s+Advance\s+Male\b", "Osudh24 Hair Root & Balance (Men)"),
    (r"\bApollo\s+Hairfall\s+Check\b", "Osudh24 Hair & Scalp Screen"),
    (r"\bApollo\s+Diabetic\s+Panel\b", "Osudh24 Sugar Guard Panel"),
    (r"\bApollo\s+Diabetes\s+Panel\b", "Osudh24 Sugar Guard Panel"),
    (r"\bApollo\s+Cardiac\s*\(Heart\)\s*Risk\s*Panel\b", "Osudh24 HeartBeat Risk Panel"),
    (r"\bApollo\s+Cardio\b", "Osudh24 HeartBeat"),
    (r"\bApollo\s+Kidney\s+Check\b", "Osudh24 Renal Care Check"),
    (r"\bApollo\s+Liver\s+Check\b", "Osudh24 HepaCare Check"),
    (r"\bApollo\s+Thyroid\s+Assessment\b", "Osudh24 Thyroid Balance Screen"),
    (r"\bApollo\s+Cancer\s+Checkup\b", "Osudh24 Early Oncology Screen"),
    (r"\bApollo\s+Weight\s+Management\b", "Osudh24 FitTrack Metabolic"),
    (r"\bApollo\s+Women\s+Wellness\b", "Osudh24 HerCare Wellness"),
    (r"\bApollo\s+Women\b", "Osudh24 HerCare"),
    (r"\bApollo\s+Male\b", "Osudh24 MenCare"),
    (r"\bApollo\s+Female\b", "Osudh24 HerCare"),
    (r"\bApollo\s+STD\s+Package\b", "Osudh24 PrivateCare STI Panel"),
    (r"\bApollo\s+Annual\s+Health\s+Check-?Up\b", "Osudh24 Yearly Health Review"),
    (r"\bApollo\s+Total\s+Wellness\s+Checkup\b", "Osudh24 Total Balance Screen"),
    (r"\bApollo\s+Ultimate\s+Wellness\s+Checkup\b", "Osudh24 Sovereign Balance Screen"),
    (r"\bApollo\s+Exclusive\s+Health\s+Checkup\b", "Osudh24 Signature Health Screen"),
    (r"\bApollo\s+Regular\s+Full\s+Body\s+Health\s+Check\b", "Osudh24 Routine Full Body Review"),
    (r"\bApollo\s+Arthritis\s+Prime\s+Panel\b", "Osudh24 Joint & Mobility Screen"),
    (r"\bApollo\s+Bone\s+Profile\s+Master\b", "Osudh24 Bone Strength Master"),
    (r"\bApollo\s+Fever\s+Panel\b", "Osudh24 Fever Guard Panel"),
    (r"\bApollo\s+India\s+Full\s+Body\s+Health\s+Check\b", "Osudh24 Bharat Full Body Check"),
    (r"\bApollo\s+India\s+Full\s+Health\s+Screen\b", "Osudh24 Bharat Health Screen"),
    (r"\bApollo\s+", "Osudh24 "),
    (r"\bPujo\s+Ready\b", "Seasonal Care"),
    (r"\bFestive\s+Ready\b", "Seasonal Wellness"),
    (r"\bHitachi\s+Health\s+Package\b", "Workforce Executive Panel"),
    (r"\bSbi\s+India\s+Full\s+Body\s+Health\s+Check\b", "Institutional Full Body Check"),
    (r"\bSmart\s+Report\b", "Insight Report"),
    (r"\bWith\s+Free\s+Doctor\s+Consult\b", "with Doctor Review"),
    (r"\bwith\s+Online\s+Doctor\s+Consult\b", "+ Doctor Review"),
    (r"\bXpert\b", "Expert"),
    (r"\b10-Hour\s+Report\s+Guarantee\b", "Rapid 10-Hr Release"),
    (r"\bLIMITED\s+PERIOD\s+ONLY\b", "Featured"),
    (r"\bBEST\s+PRICE\s+EVER\s*!?\b", "Popular Pick"),
    (r"\bVALUE\s+FOR\s+MONEY\b", "High Value"),
    (r"\bTOP\s+SELLING\b", "Most Chosen"),
    (r"\bAPOLLO'S\s+CHOICE\b", "Osudh24 Pick"),
    (r"\bRecommended\s+for\s+", "Ideal for "),
    (r"\bCheck-?Up\b", "Check"),
    (r"\bwith\s+Insight\s+Report\b", "· Insight Report"),
    (r"\bProHealth\b", "Clinic Care"),
    (r"\bCircle\b", "CarePlus"),
    (r"\bApollos\b", "Osudh24"),
]

# Remove ALL-CAPS shouting while preserving scientific acronyms
def smart_title(text):
    # First check if mostly uppercase
    letters = [c for c in text if c.isalpha()]
    is_shouty = letters and sum(1 for c in letters if c.isupper()) / len(letters) > 0.72

    def fix_word(w):
        # Preserve punctuation around word
        m = re.match(r"^([^A-Za-z0-9]*)([A-Za-z0-9\-\./]+)([^A-Za-z0-9]*)$", w)
        if not m:
            return w
        pre, core, post = m.groups()
        low = core.lower()
        # Keep special known casing
        for tok in KEEP_CASE_TOKENS:
            if tok.lower() == low:
                return pre + tok + post
        if core.startswith("Osudh24"):
            return pre + core + post
        if low in ("of", "and", "or", "for", "with", "in", "by", "to", "a", "an", "on", "at", "vs"):
            return pre + (low if is_shouty else core.lower()) + post
        if low in ACRONYMS and (is_shouty or core.isupper() or len(core) <= 4):
            return pre + core.upper() + post
        if re.match(r"^(ca|cd|b|t|ft|h\d+n|il)\d+[a-z]?$", low):
            return pre + core.upper() + post
        if is_shouty:
            return pre + core.capitalize() + post
        return w

    parts = text.split(" ")
    out = []
    for i, w in enumerate(parts):
        fw = fix_word(w)
        if i == 0 and fw and fw[0].islower() and fw.lower() not in ("pH", "eGFR", "hCG", "hs-CRP", "mRNA"):
            fw = fw[0].upper() + fw[1:]
        out.append(fw)
    return " ".join(out)


def rewrite_name(raw_name):
    n = str(raw_name or "").strip()
    # Remove long trailing ingredient dumps like "60 Tests: GLUCOSE, ..."
    n = re.sub(r"\s+\d+\s+Tests?:\s+.*$", "", n, flags=re.I)
    n = re.sub(r"\s+Also Known As.*$", "", n, flags=re.I)
    # Remove any stray ₹ or price snippets just in case
    n = re.sub(r"₹\s*[\d,]+.*$", "", n)
    # Apply creative brand/copy rewrites
    for pat, rep in REWRITES:
        n = re.sub(pat, rep, n, flags=re.I)
    # Normalize spacing & dash punctuation
    n = re.sub(r"\s{2,}", " ", n)
    n = re.sub(r"\s*[-–]\s*[-–]\s*", " — ", n)
    n = smart_title(n)
    # Final safety pass on stray "apollo"
    n = re.sub(r"apollo", "Osudh24", n, flags=re.I)
    n = re.sub(r"\s+", " ", n).strip(" -–|,:")
    return n


def _has(text, terms):
    for t in terms:
        if len(t) <= 4 and t.isalpha():
            if re.search(rf"\b{re.escape(t)}\b", text):
                return True
        else:
            if t in text:
                return True
    return False


def guess_category(name, raw_cats):
    # First check explicit mapped categories from source
    for rc in raw_cats or []:
        if rc in CAT_MAP:
            return CAT_MAP[rc]
    nl = name.lower()
    if _has(nl, ["clinic preventive", "clinic executive", "clinic sovereign"]):
        return "Clinic Programs"
    if _has(nl, ["full body", "complete vitality", "whole body", "everyday wellness", "corecare", "yearly health", "total balance", "sovereign balance", "signature health", "seasonal wellness", "seasonal care", "bharat"]):
        return "Whole Body Panels"
    if _has(nl, ["allergy", "phadiatop", "ige", "eczema", "asthma", "rhinitis", "pollen", "dust", "mould", "mold", "gluten"]):
        return "Allergy & Sensitivity"
    if _has(nl, ["thyroid", "tsh", "t3", "t4", "thyroglobulin", "tpo", "tsi"]):
        return "Thyroid & Hormones"
    if _has(nl, ["diabetes", "diabetic", "glucose", "sugar", "hba1c", "insulin", "c-peptide", "homa", "fructosamine", "glp"]):
        return "Sugar & Metabolism"
    if _has(nl, ["lipid", "cholesterol", "triglyceride", "cardiac", "heart", "troponin", "bnp", "cpk", "homocysteine", "lp-pla2", "apolipo", "cardio"]):
        return "Heart & Vascular"
    if _has(nl, ["kidney", "renal", "creatinine", "urea", "uric acid", "egfr", "urine", "urinary", "microalbumin", "cystatin", "electrolyte", "sodium", "potassium", "chloride"]):
        return "Kidney & Renal"
    if _has(nl, ["liver", "hepatic", "bilirubin", "sgot", "sgpt", "ast", "alt", "alp", "ggt", "albumin", "amylase", "lipase", "bile", "hepacare"]):
        return "Liver & Digestion"
    if _has(nl, ["vitamin", "folate", "folic", "biotin", "b12", "b6", "b1", "zinc", "magnesium", "calcium", "copper", "selenium"]):
        return "Vitamins & Minerals"
    if _has(nl, ["iron", "ferritin", "tibc", "uibc", "transferrin", "anemia", "haemoglobin", "hemoglobin", "hb%"]):
        return "Iron & Anemia"
    if _has(nl, ["blood count", "cbc", "hemogram", "platelet", "esr", "rbc", "wbc", "leucocyte", "lymphocyte", "neutrophil", "eosinophil", "monocyte", "basophil", "reticulocyte", "coagulation", "pt", "aptt", "fibrinogen", "d-dimer", "blood group", "coombs", "thalassemia"]):
        return "Blood & Counts"
    if _has(nl, ["pcod", "pcos", "ovarian"]):
        return "PCOD & Cycle Care"
    if _has(nl, ["pregnan", "maternal", "double marker", "triple marker", "quadruple", "nipt", "papp", "plgf", "antenatal", "hcg", "hercare", "women", "menopaus", "pap smear"]):
        return "Women & Maternity"
    if _has(nl, ["sperm", "semen", "fertility", "amh", "inhibin", "ivf"]):
        return "Fertility & Family"
    if _has(nl, ["mencare", "male", "psa", "prostate", "testosterone"]):
        return "Men's Vitality"
    if _has(nl, ["golden years", "senior"]):
        return "Senior Care"
    if _has(nl, ["hepatitis", "hbsag", "hcv", "hav", "hbv", "hev", "hdv"]):
        return "Hepatitis Care"
    if _has(nl, ["hiv", "syphilis", "vdrl", "rpr", "tpha", "chlamydia", "gonorr", "herpes", "hsv", "std", "sti", "privatecare"]):
        return "Private Care (STI)"
    if _has(nl, ["covid", "sars-cov", "rtpcr", "rt-pcr", "swine flu", "h1n1", "influenza", "rsv"]):
        return "Respiratory & Covid"
    if _has(nl, ["dengue", "malaria", "typhoid", "widal", "typhi", "chikungunya", "scrub typhus", "fever", "culture", "sepsis", "tb", "afb", "tuberculosis", "mantoux", "quantiferon", "igra", "leptospira", "brucella", "ebv", "cmv", "rubella", "toxoplasma", "measles", "mumps", "varicella", "zika", "nipah", "stool", "sputum"]):
        return "Fever & Infection"
    if _has(nl, ["cancer", "oncolog", "carcino", "tumor", "biopsy", "brca", "egfr", "braf", "kras", "nras", "her2", "ihc", "leukemia", "lymphoma", "myeloma", "ca-125", "ca 125", "ca-19", "ca 19", "cea", "afp", "roma", "pivka"]):
        return "Early Oncology"
    if _has(nl, ["arthritis", "bone", "joint", "ortho", "rheumat", "hla-b27", "hla b27", "p1np", "ccp", "ra factor"]):
        return "Bone & Mobility"
    if _has(nl, ["hair", "scalp", "alopecia"]):
        return "Hair & Scalp"
    if _has(nl, ["lung", "respiratory", "pneumonia", "feno"]):
        return "Lung & Respiratory"
    if _has(nl, ["cortisol", "stress", "acth", "adrenal", "serotonin", "catechol", "metanephrine"]):
        return "Stress & Cortisol"
    if _has(nl, ["weight", "fittrack", "obesity", "leptin"]):
        return "Weight & FitCare"
    if _has(nl, ["tax saver", "80d"]):
        return "80D Tax Saver"
    if _has(nl, ["immun", "autoimmune", "ana", "anf", "anca", "complement", "anti-"]):
        return "Immunity & Defense"
    if _has(nl, ["hormone", "fsh", "lh", "prolactin", "progesterone", "estradiol", "estriol", "dhea", "shbg", "dht", "gh", "igf", "aldosterone", "renin"]):
        return "Endocrine & Hormones"
    if _has(nl, ["workforce", "corporate", "pre-employment", "institutional"]):
        return "Workforce Health"
    if _has(nl, ["gene", "genetic", "mutation", "sequencing", "exome", "genome", "microarray", "karyotyp", "mlpa", "pcr", "fish", "chromosom", "syndrome", "ataxia", "dystrophy", "panel", "germline", "somatic", "carrier"]):
        return "Specialty & DNA"
    return "Specialty & DNA"


# Badge mapping (creative Osudh24 tags, NO Apollo names, NO price words)
def rewrite_badge(b):
    if not b:
        return 0
    bl = b.lower()
    if "10-hour" in bl or "10-hr" in bl:
        return 1  # Rapid 10-Hr
    if "12" in bl:
        return 2  # Fast 12-Hr
    if "smart" in bl or "insight" in bl:
        return 3  # Insight Report
    if "top" in bl or "best" in bl:
        return 4  # Popular Pick
    if "value" in bl:
        return 5  # High Value
    if "limited" in bl or "featured" in bl:
        return 6  # Featured
    return 0


BADGE_LABELS = ["", "Rapid 10-Hr", "Fast 12-Hr", "Insight Report", "Popular Pick", "High Value", "Featured"]
# Type codes: 0=Test/Profile, 1=Package/Bundle, 2=Clinic Program, 3=Extended Directory

records = []
seen_keys = set()

# 1. ProHealth -> Osudh24 Clinic Programs (3)
for idx, p in enumerate(d["prohealth_hospital_programs"], 1):
    nm = rewrite_name(p["name"])
    key = nm.lower()
    seen_keys.add(key)
    records.append([f"O{len(records)+1:04d}", nm, CAT_INDEX["Clinic Programs"], 2, 0, 3])

# 2. Priced Catalog (890 — NO PRICES INCLUDED!)
for r in d["priced_catalog"]:
    nm = rewrite_name(r["name"])
    cat_name = guess_category(nm, r.get("categories", []))
    tcode = 1 if r["type"] == "Package" else 0
    params = int(r["params"]) if r.get("params") else 0
    bcode = rewrite_badge(r.get("badge", ""))
    # Ensure insight report badge if name mentions it
    if bcode == 0 and "insight report" in nm.lower():
        bcode = 3
    records.append([f"O{len(records)+1:04d}", nm, CAT_INDEX.get(cat_name, CAT_INDEX["Specialty & DNA"]), tcode, params, bcode])

# 3. Sitemap-only entries (685)
for r in d["sitemap_only_catalog"]:
    nm = rewrite_name(r["name"])
    cat_name = guess_category(nm, [])
    tcode = 1 if any(w in nm.lower() for w in ["package", "check", "wellness", "panel", "vitality", "guard", "review", "screen", "saver"]) and not any(w in nm.lower() for w in ["gene panel", "mutation", "sequencing"]) else 3
    params = 0
    bcode = 0
    records.append([f"O{len(records)+1:04d}", nm, CAT_INDEX.get(cat_name, CAT_INDEX["Specialty & DNA"]), tcode, params, bcode])

# Sort nicely: Clinic Programs first, then Packages (by params desc), then Tests (A-Z), then Extended (A-Z)
# Actually keep stable ordering with Featured/Packages easy to browse, and JS supports instant sort!
print(f"Total Osudh24 Lab Catalog records: {len(records)}")

# Safety verification checks!
apollo_hits = [r for r in records if "apollo" in r[1].lower() or "prohealth" in r[1].lower() or "circle" in r[1].lower() or "smart report" in r[1].lower()]
price_hits = [r for r in records if "₹" in r[1]]
print(f"Residual Apollo/ProHealth/Circle/Smart Report hits: {len(apollo_hits)}")
if apollo_hits:
    print("  SAMPLE:", apollo_hits[:5])
print(f"Residual ₹ price hits: {len(price_hits)}")

# Count per type & top categories
from collections import Counter
tc = Counter(r[3] for r in records)
print("By type code (0=Test, 1=Package, 2=Clinic, 3=Extended):", dict(tc))
cc = Counter(CAT_META[r[2]][0] for r in records)
print("Top 12 categories:", cc.most_common(12))

print("\nSample 12 Packages:")
for r in [x for x in records if x[3] == 1][:12]:
    print(" ", r[0], "|", r[1], "|", CAT_META[r[2]][0], "| params:", r[4], "| badge:", BADGE_LABELS[r[5]])

print("\nSample 12 Individual Tests:")
for r in [x for x in records if x[3] == 0][:12]:
    print(" ", r[0], "|", r[1], "|", CAT_META[r[2]][0], "| params:", r[4], "| badge:", BADGE_LABELS[r[5]])

print("\nSample 8 Clinic/Extended:")
for r in [x for x in records if x[3] == 2] + [x for x in records if x[3] == 3][:5]:
    print(" ", r[0], "|", r[1], "|", CAT_META[r[2]][0])

with open(TRANSFORMED_PATH, "w", encoding="utf-8") as f:
    json.dump({
        "categories": CAT_META,
        "badges": BADGE_LABELS,
        "records": records,
    }, f, ensure_ascii=False, separators=(",", ":"))

print(f"\nSaved compact JSON: {TRANSFORMED_PATH} ({os.path.getsize(TRANSFORMED_PATH):,} bytes)")
