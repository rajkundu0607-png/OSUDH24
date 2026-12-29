#!/usr/bin/env python3
"""Match Sushrusha (Phylax) PDF retail rates, vials, and report days to Osudh24's 1,578 lab catalog.

Strict precision policy:
- Excludes LIC corporate rows, internal codes (gn, hx*, NN, PROFILE 1, visit health cash 1, Apollo Homecare).
- Never assigns a single-test price to a multi-marker package/panel.
- Uses curated exact clinical aliases + strict normalized exact matching.
- Leaves unmatched items cleanly blank (price=0) as requested.
"""

import json
import os
import re

OUT = "/Users/raj/.gemini/antigravity/scratch/Osudh24"
CAT_PATH = os.path.join(OUT, "osudh24_lab_catalog_1578.json")
OUT_PATH = os.path.join(OUT, "osudh24_lab_catalog_1578_priced.json")

# All 8 pages of Sushrusha (Phylax) Diagnostic Centre Price List (21.05.2026)
SUSHRUSHA_RAW = """
17 hydroxy-corticosteriod (24 hrs urine)	CONTAINER	7	2600
24 hrs MicroProtein	CONTAINER	0	400
24 hrs Urine Chloride	CONTAINER	2	200
24 hrs. Urinary Uric Acid	CONTAINER	1	240
5 HIAA ( 24 Hrs Urine)	CONTAINER	7	3500
A G Ratio (Serum)	CLOT	0	350
A S SOLUTION		0	800
Abnormal Cell	EDTA	0	120
Absolute Eosinophil count	EDTA	0	120
Absolute Lymphocyte count	EDTA	0	120
Absolute Monocyte count	EDTA	0	120
Absolute Neutrophil count	EDTA	0	120
ACE (Angiotensin Converting Enzyme)	CLOT	3	1500
Acetylcholine Receptor (ACHR) Binding	CLOT	6	4200
Ach Receptor Antibody	CLOT	5	4200
Acid Phosphatase Prostatic	CLOT	1	650
Acid Phosphatase Total	CLOT	0	500
ACPA (Anti-Citrullinated Peptide Antibody_	CLOT	2	1800
ACTH (Adrenocorticotropic hormone)	EDTA	1	1000
ACTIN (ANA &LKM)	CLOT	2	2200
ADA (Adenosine Deaminase Activity)	Clot / Container	1	650
Adeno Virus	Clot / Container	3	4000
ADH (Anti-Diunetic Hormone	EDTA	5	2900
Adrenal gland hormone profile		1	4800
AFB (Z-N Stain)	CONTAINER	1	150
AFB (Z-N Stain) 1st Day	CONTAINER	1	150
AFB (Z-N Stain) 2nd Day	CONTAINER	1	150
AFB (Z-N Stain) 3rd Day	CONTAINER	1	150
AFB Antibiotic Sensitivity ( 10 parameter)		30	700
AFB Antibiotic Sensitivity ( 11 parameter)		30	800
AFB Antibiotic Sensitivity ( 12 parameter)		30	900
AFB Antibiotic Sensitivity ( 15 parameter)		30	1000
AFB Antibiotic Sensitivity ( 16 parameter)		23	1200
AFB Antibiotic Sensitivity ( 5 parameter)		30	500
AFB Antibiotic Sensitivity Cul		7	1000
AFB Culture aerobic (Bactec method)		41	1200
AFB Culture anaerobic (Bactec method)		41	1200
AFB Culture, Bacted (2nd Day)		46	1200
AFB Culture, Bacted (3rd Day)		46	1200
AFB Culture, Bacted (Any Specimen)		46	1200
AFB Sensitivity (Bactec method per drug)		45	500
AFP (Alpha Feto Protein)	CLOT	1	650
AIH (AUTOIMMUNE HEPATITIS		5	5800
Albert Stain of Smears for KLB		0	400
Albumin (Serum)	CLOT	0	150
Alcohol	CLOT	1	3200
Aldehyde Test (AT)	CLOT	2	200
Aldolase	CLOT	2	400
Aldosterone	EDTA & CLOT	5	1650
Aldosterone/Plasma Renin Activity Ratio	EDTA & CLOT	5	6900
Allergy (Blood)	CLOT	8	1600
Allergy (Drug) Each Group		7	2700
Allergy Dust Panel	CLOT	7	2800
ALP (Alkaline Phosphatase)	CLOT	0	180
Alpha 1 Antitrypsin	CLOT	7	1500
Alpha Thalassemia (HBA)		10	15000
AMA (Antimitochondrial antibodies)	CLOT	5	3200
AMH	CLOT	2	1750
Aminolevulinic Acid (5-Ala) Quantitative,		7	1000
AMMONIA EDTA (NH3)	EDTA	1	500
AMOEBIC SEROLOGY IGG, SERUM	CLOT	5	1500
Amylase	CLOT	0	400
ANA (Anti Nuclear AntiBody)	CLOT	1	650
ANA Profile	CLOT	6	3280
ANA/ANF(Anti Nuclear AntiBody / Factor)	CLOT	2	900
ANC(Antenatal Care) profile		1	3800
Androgen Index		4	1200
Androstenedione (A4)	CLOT	5	2200
Anemia Profile		1	1800
ANF(Anti Nuclear Factor)	CLOT	1	650
Anti Auto Antibodies		3	1200
Anti Cardiolipin AntiBody IgA	CLOT	5	800
Anti Cardiolipin AntiBody IgG	CLOT	2	600
Anti Cardiolipin AntiBody IgM	CLOT	2	600
Anti CCP Antibody	CLOT	1	1200
Anti Chlamydia AntiBody IgG		8	1350
Anti Chlamydia Antibody IgM	CLOT	3	1050
Anti desmoglein 1 (Dsg1) and 3 (Dsg3)	CLOT	10	6200
Anti DNase B Titre	CLOT	4	1950
Anti Ds DNA AntiBody	CLOT	4	750
Anti Endomysial Antibody IgA	CLOT	5	3000
Anti HCV Quantitative	CLOT	0	550
Anti Insulin AntiBody		4	1200
Anti intrinsic factor antibody(N)	CLOT	5	3000
Anti Jo1	CLOT	7	900
Anti LA	CLOT	7	1500
Anti Parietal Cell AntiBody- IFA in	CLOT	5	3200
Anti RO	CLOT	7	2300
Anti SCL 70	CLOT	7	2400
ANTI SLA (SOLUBLE LIVER ANTIGEN)	CLOT	7	2800
Anti Smith (SM) Antibody IgG	CLOT	7	1500
Anti Smooth Muscle Antibody(ASMA)	CLOT	5	1600
Anti Sperm AntiBody		5	1500
Anti SSA Antibody	CLOT	5	1900
Anti SSB Antibody	CLOT	5	1900
Anti Tg (Anti Thyroglobulin) Antibody	CLOT	2	900
Anti Thrombin Activity, Functional		7	2900
Anti Thrombine (3) Functional		7	4200
Anti TPO/microsomal (Anti Thyroid	CLOT	1	750
Anti-MAG antibody	CLOT	7	8600
Anti-platelet antibody		0	9800
Any Fluid for Calcium	CONTAINER	1	200
Any Fluid for PAP		7	500
Any Fluid HSV 1 & 2 PCR	CONTAINER	7	3500
Any Fluid RE	CONTAINER	1	300
ANY SWAB CULTURE	SWAB STICK	4	400
APLA PROFILE (LA,ACA,APLA,B2G)		3	5700
Apolipoprotien A1 & B		3	1400
Apolipoprotien B		3	700
APTT (Activated Partial Thromboplastin	SOD. CITRATE	0	350
AQUAPORIN-4 Antibodies	CLOT	7	5200
Arsenic Level (N)	EDTA	5	3000
Arthritis Profile		0	1800
ASCA IgG		5	1500
ASCA-IgA	CLOT	5	1500
ASO (Anti Streptolysin- O) Quantitative	CLOT	0	300
Aspergillus Antibody IgG & IgM Panel	CLOT	5	3000
Aspergillus Antibody IgM	CLOT	5	1500
Aspergillus Fumigatus - IgE	CLOT	5	1500
Aspergillus fumigatus IgG	CLOT	5	1500
AUTO IMMUNE LIVER PROFILE		4	5500
AUTOIMMUNE ENCEPHALITIS	CLOT	8	16000
B.PERTUSSIS ANTIBODIES	CLOT	5	2200
BCR-ABL RT-PCR Quantitative (P-210)	EDTA	10	7900
Beta -2 Microglobulin (Beta - 2M)	Clot / Container	8	1700
Beta 2 Glycoprotein 1, IgA	CLOT	7	1500
Beta 2 Glycoprotein 1, IgG	CLOT	7	900
Beta 2 Glycoprotein 1, IgM	CLOT	7	900
Beta 2 Glycoprotein 1, Panel IgA,IgM,IgG	CLOT	7	3000
BETA CAROTENE LEVEL	CLOT	10	2500
Beta Galactomannan Antigen	CLOT	5	1500
Beta Globin Gene Mutation(PCR BETA	EDTA	5	7000
BETA GLUCAN	CLOT	7	8500
Beta hCG (Beta human Chorionic	CLOT	1	700
Beta Hcg (Urine)	CONTAINER	1	700
Beta Hydroxybutyrate/Acetone Serum	CLOT	3	1400
Bicarbonate (HCO3)	CLOT	0	200
Bile Acid	CLOT	3	810
Bilirubin Total	CLOT	0	150
Biofire Gastrointestinal panel (Fecal		0	17500
Biopsy (Large)		10	2800
Biopsy (Medium)		10	2200
Biopsy (Small)		10	1800
Blast cell		0	120
Blood Culture & Sensitivity		7	700
Blood Culture, Automated , Anaerobic	CONTAINER	7	1200
Blood Culture, Automated, Aerobic		7	1200
Blood Group (A, B & O) & Rh (D) factor	EDTA	0	120
Blood Grouping And Antibody Titre(Gel	EDTA	1	600
BMP		1	1800
BNP	EDTA	2	2200
BOH Profile		3	5700
Bone marrow cytogenetics (karyotyping)		10	12000
Bone Marrow Cytology		7	8000
BP 180 & BP 230 (Bullous Pemphigoid)	CLOT	7	13800
BRCA 1 & BRCA 2 Mutation Advanced	EDTA	20	17000
Brucellla Antibodies IgG & IgM	CLOT	5	3200
Brucellla Antibody IgG	CLOT	5	1600
Brucellla Antibody IgM	CLOT	5	1600
BT & CT (Bleeding Time & Clotting Time)		0	100
BT (Bleeding Time)	EDTA	0	50
Buccal Smear For Barr Body		3	700
BUN (Blood Urea Nitrogen)	CLOT	0	160
Bun / Creatinine Ratio		0	300
c-ANCA (PR-3)	CLOT	4	1400
C-Peptide Level	CLOT	1	700
C-Peptide Level Post Prandial	CLOT	1	700
C1 Esterase Inhibitor	CLOT	5	3900
C2 ( complement 2)	CLOT	30	3500
C3 (Complement - 3)	CLOT	5	900
C4 (Complement - 4)	CLOT	2	900
CA 125 (Overian Cancer Marker)	CLOT	1	700
CA 15.3 (Breast Cancer Marker)	CLOT	3	700
CA 19.9 (Pancreatic Cancer Marker)	CLOT	2	900
CA 72.4 (Gastric Cancer Marker)	CLOT	7	1900
Calcitonin	CLOT	7	2100
Calcium	CLOT	0	200
Calcium Phosphate Ratio	CLOT	0	450
Calcium(Ionized)	CLOT	8	600
Calcium, 24hrs Urine		0	200
Calretinin Antibody	CLOT	8	7500
Carbamazepine	CLOT	1	1200
Cardiac Enzyme Profile		0	1500
Cardiac Injury Profile		0	2800
Catecholamines Blood	EDTA	10	3500
Catecholamines Urine		10	3500
Catecholamines, 24 Hour Urine	CONTAINER	12	5900
CBP (Complete Blood Picture)	EDTA	0	450
CCT (Creatinine Clearance Test) 24 hrs.	CONTAINER	0	300
CD 19 & CD 20(U)	EDTA	4	4800
CD 19(U)	EDTA	7	3200
CD 20(U)	EDTA	7	3300
CD 3	EDTA	7	2000
CD 4 (U)	EDTA	7	3600
CD 45	TISSUE	7	3500
CD 68	TISSUE	10	8200
CD 99	TISSUE	10	8000
CD-138		15	7400
CD-20	TISSUE	15	4000
CEA (Carcino Embryonic Antigen)	CLOT	2	600
Cell Free DNA - EGFR (By DD PCR)	EDTA	0	16000
Centromere Antibody	CLOT	9	2500
Ceruloplasmin	CLOT	2	900
Cervical TB DNA PCR	CONTAINER	4	3800
CFTR GENE(CYSTIC Fibrosis , PCR)	EDTA	12	7600
Chikungunya IgM & IgG	CLOT	1	800
Chikungunya IgM (ELISA)	CLOT	1	850
Chikungunya Real-Time PCR	EDTA	2	2800
Chloride	CLOT	0	200
CHOLESTEROL HDL RATIO	CLOT	0	400
Cholesterol Total	CLOT	0	190
Chromium		3	400
Chromogranin (Blood)	EDTA	7	9500
Citrate, 24 Hrs Urine		5	450
CMP (Comprehensive Metabolic Panel)		1	2100
CMV (Cytomegalovirus ) IgG	CLOT	2	500
CMV (Cytomegalovirus ) IgG & IgM	CLOT	2	1000
CMV (Cytomegalovirus ) IgM	CLOT	2	500
CMV PCR	EDTA	5	3800
Coagulation Profile		0	1850
Cobalt		3	400
COMPLETE BLOOD COUNT (CBC)	EDTA	0	450
Complete HaemoGram	EDTA	0	400
Comprehensive Allergy Panel		10	10120
Coombs Test Direct	EDTA	0	300
Coombs Test Indirect	CLOT	1	300
Copper (Serum)	CLOT	5	700
Copper 24 hrs. Urine		6	1600
Copper Random Urine	CONTAINER	6	1600
Cortisol (Evening)	CLOT	1	600
Cortisol (Morning)	CLOT	1	600
Cortisol (Random)	CLOT	1	600
Cortisol Free (24 hrs urine)	CONTAINER	8	2500
CPK (Creatine Phosphokinase)	CLOT	0	300
CPK ISOENZYME ELECTROPHORESIS	CLOT	6	1100
CPK-MB	CLOT	0	300
CPK-MM,Serum	CLOT	1	500
Creatinine	CLOT	0	200
Creatinine (Urine)		0	200
Creatinine( 24 hrs. urine)		0	250
CRP (C-Reactive Protein) Test	CLOT	0	350
Cryoglobulins Screening Test	EDTA	8	900
CSF Fluid for AFB Stain		1	150
CSF Fluid for Cell Type & Cell Count		0	300
CSF Fluid for Chloride		0	200
CSF Fluid for Gram stain		1	300
CSF Fluid for Sugar		0	60
CSF for Protein		0	150
CT (Clotting Time)	EDTA	0	50
Culture, Clostridium Difficile (Stool)	CONTAINER	5	500
CULTURE, WOUND	CONTAINER	7	500
Cyclosporine Level	EDTA	7	1200
Cystatin-C	CLOT	5	2500
Cysticercosis IgG	CLOT	5	900
Cytogenetics (Single)	HEPARIN	11	3500
Cytology (Liquid Based)	Special lal	5	1800
D-DIMER, Quantitative	SOD. CITRATE	1	900
DC (Differential Count)	EDTA	0	60
Dengue IgG Elisa	CLOT	0	500
DENGUE IgG&IgM by elisa	CLOT	0	800
Dengue IgM(MAC) Elisa	CLOT	0	500
Dengue NS 1 ELISA	CLOT	0	900
Dengue Profile (NS1,IgG & IgM) ELISA	CLOT	1	1400
Dengue Virus (PCR) Qualitative	EDTA & CLOT	2	3900
DHEA (Dehydroepiandrosterone)	CLOT	7	1700
DHEA - S (Dehydroepiandrosterone -	CLOT	1	700
Digoxin	CLOT	1	800
Dihydrotestosteron (DHT)	CLOT	3	3000
Direct HDL Test	CLOT	0	400
Direct LDL Test	CLOT	0	400
DNA Fragmentation Index PCR	CONTAINER	7	7800
Double Marker Pregnancy Screen Dual	CLOT	2	2200
DPD Gene Mutations (5-FU toxicity)	EDTA	15	15000
Drug Abuse Cannabinoids (Urine)		2	1200
E histolytica(Entamoeba histolytica)	CLOT	7	4500
EBV (EPSTEIN-BARR) VCA, IGG		7	1500
EBV (EPSTEIN-BARR) VCA, IGM	CLOT	7	1500
EBV (EPSTEIN-BARR) VCA, IGM & IGG	CLOT	10	3000
EGFR/GFR (Glomerular Filtration Rate)	Clot / Container	1	300
Electrolyte Profile	CLOT	0	600
EMA Binding Test for Hereditary	EDTA	7	6500
Eosinophil Cationic Protein (ECP)	EDTA	3	1280
EPINEPHRINE(ADRENALIN )	EDTA	4	4800
ER/PR/HER 2 NEW		7	6500
Erythropoietin, EPO	CLOT	4	1100
ESR (Erythrocyte Sedimentation Rate)	EDTA	0	60
Estriol (E3)	CLOT	5	900
Estrogen / Estradiol (E2)	CLOT	0	750
EVEROLIMUS	EDTA	7	5400
Exome Whole Sequencing		40	42000
EXTRACTABLENUCLEAR ANTIGENS	CLOT	5	6800
F-T3 & F-T4	CLOT	1	550
F-T3 (Free Tri-iodothyronine)	CLOT	0	350
F-T3, F-T4 & TSH(Ultrasensitive, 3rd	CLOT	0	800
F-T4 (Free Thyroxine)	CLOT	0	350
Factor II Functional	SOD. CITRATE	8	2000
Factor IX Functional	SOD. CITRATE	7	2200
Factor V Functional		7	2300
Factor V Leiden Mutation Analysis	EDTA	5	5700
Factor VII Functional	SOD. CITRATE	10	4300
Factor VIII studies	SOD. CITRATE	10	2110
Factor XIII	SOD. CITRATE	5	1200
Faecal Antigen for H. Pylori (Stool)	CONTAINER	4	700
FDP (Fibrinogen Degradation Products)	SOD. CITRATE	7	700
Fecal (stool) Electrolyte	CONTAINER	1	1000
Fecal Elastase(U)	CONTAINER	9	5500
FeNO (fractional exhaled nitric oxide)	CLOT	4	2200
Ferritin	CLOT	0	600
Fibrinogen	SOD. CITRATE	1	400
FILARIA ANTIBODIES PANEL, IgG & IgM	CLOT	1	1400
Filaria Antigen	HEPARIN	1	1400
Filaria Parasites	EDTA	0	350
FISH For MDS Panel		0	12000
FNAC (any part)		5	1200
Foetal Haemoglobin by HPLC	EDTA	3	600
Folate Serum	CLOT	2	900
Folate, RBC	EDTA	1	1100
Folic Acid	CLOT	2	900
Food Intolerance Test		5	2200
Free Androgen Index	CLOT	4	2500
Free Beta hCG quantitative	CLOT	1	700
Free P S A	CLOT	2	700
Free PSA %	CLOT	1	700
FREE T4 & TSH (ULTRA SENSITIVE,3RD	CLOT	1	600
Free Testosterone	CLOT	2	700
FreeLight Chains (Kappa /		5	7600
Fructosamine	FLUORIDE	1	500
FSH (Follicle Stimulating Hormone)	CLOT	0	400
FSH, LH, PRL		0	1200
FTA_ABS(Fluorescent Treponemal	CLOT	5	800
Fungus Culture		30	300
Fungus Stain		1	450
G6PD Quantitative	EDTA	0	400
GAD-65	CLOT	10	5200
GALACTOSE	FLUORIDE	4	1200
Gastrin Level	CLOT	5	2000
GCT (Glucose Challenge Test )		0	300
GFAP	TISSUE	10	1700
GGT (Gamma GT )	CLOT	1	300
GH (Growth Hormone)	CLOT	7	600
Gliadin Antibody IgA & IgG	CLOT	7	2000
Gliadin Antibody IgA	CLOT	7	1000
Gliadin Antibody IgG	CLOT	7	1000
Globulin (Serum)	CLOT	0	200
Glomerular Basement Membrane (GBM)	CLOT	2	1600
Glucagon		10	1800
Glucose Fasting (Plasma )	FLUORIDE	0	70
Glucose Fasting(Urine)	CONTAINER	0	70
Glucose PP	FLUORIDE	0	70
Glucose PP (Urine)		0	70
Glucose Random (Plasma )	FLUORIDE	0	70
Glycosylated Haemoglobin - HbA1c	EDTA	0	600
GRAM STAIN FOR (ANY SPECIMEN)	CONTAINER	1	200
GTT (Glucose Tolerance Test)	FLUORIDE	0	400
Haemoglobin Electrophoresis(BIORAD)	EDTA	2	600
Haptoglobin(N)		5	4500
Hb% (Haemoglobin)	EDTA	0	60
HBDH		0	600
HBsAg (Hepatitis B surface Antigen) CLIA	CLOT	0	250
HCV RNA PCR & GENOTYPE		8	7200
HCV RNA PCR (Quantitative)	CLOT	2	4700
HCV RNA, Genotype	CLOT	8	7200
HDL Cholesterol	CLOT	0	250
HE4	CLOT	1	900
Heavy Metal , EDTA(N)	EDTA	10	10500
Helicobacter pylori IgA	Clot / Container	4	900
Helicobacter pylori IgG	Clot / Container	4	900
Helicobacter Pylori, IgM	Clot / Container	4	900
Hematocrit	EDTA	0	300
Hepatitis A Virus (HAV) IgG / Total	CLOT	1	700
Hepatitis A Virus (HAV) IgM	CLOT	1	700
Hepatitis B core AntiBody (HBcAb) IgG	CLOT	2	700
Hepatitis B core AntiBody (HBcAb) IgM	CLOT	2	700
Hepatitis B core Antigen (HBcAg) Total	CLOT	2	700
Hepatitis B envelope AntiBody (HBeAb)	CLOT	2	700
Hepatitis B envelope Antigen (HBeAg)	CLOT	2	700
Hepatitis B Profile	CLOT	2	3200
Hepatitis B surface AntiBody (HBsAb)	CLOT	2	700
Hepatitis B Viral DNA /HBV DNA PCR	EDTA & CLOT	2	3800
Hepatitis Delta Antibody (HDV), IgM		7	4500
Hepatitis E Virus (HEV) AntiBody IgG	CLOT	1	700
Hepatitis E Virus (HEV) AntiBody IgM	CLOT	1	700
Hepatitis Profile		2	6500
HER-2 neu	TISSUE	10	3600
Herpes Simplex Virus PCR Detection	CONTAINER	5	3800
Herpes Simplex Virus-1+2(HSV-1+2) IgG	CLOT	3	500
Herpes Simplex Virus-1+2(HSV-1+2) IgM	CLOT	3	500
HIV 1 & 2 ANTIBODIES, SCREENING	SST (JEL	3	550
HIV 1 & 2 Antibodies, Western Blot	CLOT	3	2600
HIV I & II CLIA	CLOT	3	500
HIV I&II & p24 antigen	CLOT	3	1200
HLA TYPING	EDTA	0	22000
HLA - AB (Class 1) Typing	EDTA	2	11000
HLA - DR (class ii) typing	EDTA	2	11000
HLA B27	EDTA	3	1300
HLA B27 PCR	EDTA	3	2000
HLA B5		0	7900
HLA cw6 PCR	EDTA	7	7600
HLAB 51 PCR	EDTA	5	5800
hMPV ( Human Metapneumovirus )	VLM VIAL	1	3500
Homa B	Clot & Fluoride	1	900
Homa IR		1	900
Homa IR & Homa B profile	Clot & Fluoride	2	1000
Homo cysteine	CLOT	2	1700
Homovanillic Acid (HVA) 24 hrs		7	3000
HPV DNA PCR	CONTAINER	7	3500
HPV, High risk detection by Real time PCR	SWAB STICK	7	3500
HS-CRP (High-Sensitivity C-Reactive	CLOT	2	500
IA-2 ANTIBODY	CLOT	7	5400
IGF BINDING PROTEIN - 3; IGFBP - 3	CLOT	7	1900
IGF-1 & Growth Hormone Panel	CLOT	4	2500
IgLON5 Antibody	CLOT	7	12200
IHC (Immunohistochemistry)		10	12500
IL-6(Interleukin 6)	CLOT	2	2800
IMMUNOFIXATION COMPLETE PANEL		8	9000
Immunofixation Electrophoresis	Clot / Container	8	8700
Immunoglobulin (IgA) + (IgG) + (IgM)	CLOT	4	1800
Immunoglobulin A - (IgA)	CLOT	8	600
Immunoglobulin E - (IgE)	CLOT	0	600
Immunoglobulin G - (IgG)	CLOT	2	600
Immunoglobulin IGG Subclass 4	CLOT	5	2100
Immunoglobulin M - (IgM)	CLOT	8	600
INFLUENZA PANEL	VTM VIAL	4	4000
Inhibin (Individual Marker)	CLOT	5	3800
Inhibin - A (Pregnancy)	CLOT	2	2200
Inhibin B	SST (JEL	7	2900
Inorganic Phosphorus	CLOT	0	250
Insulin ( Fasting )	CLOT	1	600
Insulin ( Free)	CLOT	3	700
Insulin ( PP )	CLOT	1	600
Insulin (Random)	Clot / Container	1	600
Insulin Antibody	CLOT	4	1200
IODINE , SERUN	CLOT	2	1000
Ionic Calcium	CLOT	1	600
IPF(Immature Platelet Fraction)	EDTA	1	350
Iron & TIBC	CLOT	0	700
Iron - Serum	CLOT	0	400
IRON PROFILE		1	1300
ISLET - CELL ANTIBODY	CLOT	8	5500
JAK2 V617F	EDTA	7	6100
JEV IgM (japanese encephalitis virus	CLOT	0	1700
Kala Azar (rK39)	CLOT	2	800
Karyotyping (Chromosomal Analysis)	HEPARIN	14	3000
Karyotyping (product of conception)	CONTAINER	18	6000
KETONE BODY (SERUM)	CLOT	1	800
KFT(Kidney function tests)		0	1400
KOH Preparation for fungus	CONTAINER	1	400
L E Cell		0	500
Lactate	FLUORIDE	1	910
LDH (Lactate Dehydrogenase)	CLOT	0	400
LDL Cholesterol	CLOT	0	400
Lead Level	EDTA	7	2500
Legionella pneumophila IgM	CLOT	4	3100
Leishmania / Kala-Azar AntiBody IgG	CLOT	2	1750
Leptin		3	450
Leptospira AntiBody IgG & Igm	CLOT	3	2200
Leptospira AntiBody IgG - Serum	CLOT	3	1100
Leptospira AntiBody IgM - Serum	CLOT	3	1100
Leptospira Antigen - urine	CONTAINER	3	2200
LFT (Liver Function Test)	CLOT	0	700
LFT with GGT	CLOT	0	800
LH & FSH		0	800
LH & PRL	CLOT	0	900
LH (Lutenising Hormone)	CLOT	0	400
Lipase	CLOT	0	400
Lipid Profile	CLOT	0	750
Lipoprotein (A)	CLOT	3	700
Lithium	CLOT	2	350
LKM - Liver Kidney Microsomal Antibody	CLOT	4	2200
Lupus Anticoagulent	SOD. CITRATE	4	1500
Magnesium (Mg)	CLOT	1	500
Malaria Antibody	CLOT	0	550
Malaria Pf & Pv Antigen	EDTA	0	550
Manganese (Blood/24 hrs urine/random		2	500
Mantoux 1 : 1000 / 2 TU PPD		3	200
MCH (Mean Corpuscular Haemoglobin)	EDTA	0	120
MCHC (Mean Corpuscular Haemoglobin	EDTA	0	120
MCV (Mean Corpuscular Volume)	EDTA	0	120
Measles AntiBody IgG	CLOT	3	700
Measles AntiBody IgM	CLOT	3	700
Metanephrine (Urine 24 hrs)	CONTAINER	5	4800
Metanephrine Free (Plasma)	EDTA	5	4800
Metanephrines & Normetanephrines (24	CONTAINER	5	7200
METHHAEMOGLOBIN,SERUM	EDTA	0	1500
Micro Filaria Antigen	HEPARIN	1	950
Microalbumin (24 hrs. urine)		0	400
Microfilaria (Wet Preparation)		0	350
Mitochondrial Antibody	CLOT	5	2200
MLPA (Multiplex Ligation Dependent Probe	EDTA & CLOT	7	12500
MP (Malaria Parasites) Thick & Thin	EDTA	0	100
MPV(Mean Platelet Volume)	EDTA	0	350
MSI (Microsatellite Instability)	TISSUE	10	2800
MTB (GENEXPERT/CBNAAT/TrueNat	CONTAINER	5	3500
Mumps Virus Antibody IgG	CLOT	3	700
Mumps Virus Antibody IgM	CLOT	3	700
Mycoplasma Antibodies IgG	CLOT	9	2300
Mycoplasma Antibodies IgG & IgM	CLOT	8	4500
Mycoplasma Antibodies IgM	CLOT	9	2300
MYOGLOBIN , SERUM	CLOT	2	1600
MYOGLOBIN , URINE	CONTAINER	7	1800
MYOSITIS PROFILE (N)	CLOT	5	14700
Newborn Screening		4	4200
Nicotin	CONTAINER	3	400
NMO AND MOG ANTIBODY PROFILE		8	8600
Nor-Epinephrine		7	4800
Normetanephrines (24 Hrs Urine)	CONTAINER	5	4800
Nt Pro Bnp	CLOT	2	2200
NUDT 15 GENOTYPING	EDTA	16	11500
Occult Blood Test	SWAB STICK	0	150
Omega-3 fatty acids	EDTA	7	8100
Osmolality Serum	Clot & Fluoride	2	1000
Osmotic fragility Test	HEPARIN	4	1500
Oxalate		2	1080
p-Anca (Mpo)	CLOT	4	1400
P1NP (Procollagen Type 1 Amino Terminal	CLOT	8	2750
P24 antigen		7	1000
PAP SMEAR LBC	CONTAINER	7	2200
PAPP-A (Preg. Plasma protein A)	CLOT	2	2200
Parvovirus B19 Igg & Igm	CLOT	7	4500
Paul Bunnell (Infectious Mononucleosis)		7	900
PCR UGT1A1 MUTATION (GILBERT	EDTA	15	9500
PCR Y-Chromosome Microdeletion	EDTA	7	6000
PCT (Procalcitonin)	CLOT	2	2100
PCV (Packed Cell Volume)	EDTA	0	120
PDW	EDTA	1	250
Peripheral Smear	EDTA	0	200
Phenobarbitone	CLOT	1	900
Phenytoin / Dilantin	CLOT	2	980
Phosphatidylserine Antibody IgG	CLOT	9	900
Phosphatidylserine Antibody IgM	CLOT	9	900
Phospholipase A2 Receptor Antibody (	CLOT	7	4500
Phospholipid AntiBody IgA	CLOT	4	1200
Phospholipid AntiBody IgG (APLA - G)	CLOT	2	600
Phospholipid AntiBody IgM (APLA - M)	CLOT	2	600
Phosphorus	CLOT	0	250
PIVKA II Hepatocelluler carcinoma	CLOT	7	5900
Placental Growth Factor (PlGF)	CLOT	0	3500
Plasma Renin Activity (PRA)	EDTA	9	4500
Platelet / Thrombocyte Count	EDTA	0	120
PNH BY FLOW STUDY	EDTA	5	8400
Potassium	CLOT	0	200
Potassium (Urinary)		0	200
Pregnancy test (human chorionic	CONTAINER	0	100
PRL (Prolactin)	CLOT	0	400
PRO BNP	CLOT	2	2200
Progesterone	CLOT	1	600
Progesterone(17 - OH)	CLOT	5	1200
Proinsulin	CLOT	7	3500
Protein Electrophroesis , M Band	CLOT	3	1100
Protein-C Functional	SOD. CITRATE	7	3800
Protein-S Functional	SOD. CITRATE	7	3800
Protein-S, (Free ) Antigen	SOD. CITRATE	7	5500
Prothrombin time with INR	SOD. CITRATE	0	300
PSA (Prostate Specific Antigen)	CLOT	0	500
PTH (Para Thyroid Hormone) - (Intact	CLOT	2	1000
Pyruvic acid	CLOT	10	4000
Quadruple Test (14 - 22 )	CLOT	5	3200
RA (Rheumatoid Factor) Factor Test-	CLOT	0	300
Rapid HCV	CLOT	0	350
Rapid HIV(1&2)		3	350
RBC Count	EDTA	0	120
RBC Fragility Test		0	150
RDW	EDTA	0	250
RESPIRATORY PANEL BIOFIRE (Throat	CONTAINER	2	14500
Reticulocyte Count	EDTA	0	150
Rh (D) Factor		0	150
ROMA	CLOT	5	3000
Rota Virus	CONTAINER	2	1200
RPR (Rapid Plasma Reagin)	CLOT	1	250
RT-PCR test for Nipah	VTM VIAL	3	3500
Rubella IgG	CLOT	2	500
Rubella IgG & IgM	CLOT	2	1000
Rubella IgM	CLOT	2	500
SARS Cov2 igg Antibody		3	1200
SARS-COV-2(COVID 19) RT PCR	VTM VIAL	2	500
Scl-70 (Scleroderma) Antibody	CLOT	7	2400
Scleroderma Profile	CLOT	9	2950
Scrub Typhus (Tsutsugamushi),Igg	CLOT	1	1700
Scrub Typhus (Tsutsugamushi),IgM	CLOT	1	1700
Selenium, (24hrs urine/random		0	3500
Semen Analysis	CONTAINER	0	500
Serotonin	CLOT	15	6800
Serum Nicotine	CLOT	3	300
SGOT / AST	CLOT	0	170
SGPT / ALT	CLOT	0	170
SHBG (Sex Hormone Binding Globulin)		3	2500
Sickling, Screening Test	EDTA	2	700
Sm (SMITH ) Antibody, IgG		3	1400
SMA (Spinal Muscular Atrophy)	EDTA	22	15000
Sodium	CLOT	0	200
Sodium (Urine)	CONTAINER	1	200
Sodium Potassium	CLOT	0	400
Sputum Routine	CONTAINER	0	150
Stool Culture & Sensitivity	CONTAINER	3	400
Stool For Calprotectin	CONTAINER	7	3200
Stool For CD Toxin	CONTAINER	2	2100
Stool For Giardia Antigen	CONTAINER	3	1200
Stool for lactoferrin	CONTAINER	4	500
Stool OBT	CONTAINER	0	100
Stool pH	CONTAINER	0	120
Stool Reducing substance	CONTAINER	0	150
Stool Routine	CONTAINER	0	150
Swine flu (H1N1) Qualitative, real time	VLM VIAL	5	3500
T3 (Total Tri-iodothyronine)	CLOT	0	300
T3 , T4 & TSH(Ultrasensitive, 3rd	CLOT	0	600
T3 REVERSE	CLOT	4	400
T4 (Total Thyroxine)	CLOT	0	300
TB Gold Quantiferon (Interferon-Gamma	HEPARIN	5	2600
TB PLATINUM (IGRA)	HEPARIN	5	2800
TBG (Thyroxine Binding Globulin)		5	1800
TC (Total Count)	EDTA	0	100
Testosterone	CLOT	0	600
Thallium (24hrs urine/Random		0	3100
Thrombin Time	SOD. CITRATE	1	500
Thyroglobulin (Tg)	CLOT	3	900
Thyroid Anti Body	CLOT	1	2150
TIBC	CLOT	0	300
Torch Panel (IgG & IgM)	CLOT	5	2000
Torch Panel (IgG)	CLOT	5	1800
Torch Panel (IgM)	CLOT	5	1800
Total Protein	CLOT	0	200
Toxoplasma Avidity IGG	CLOT	0	1600
Toxoplasma IgG	CLOT	2	500
Toxoplasma IgM	CLOT	2	500
TPHA (Syphilis Antibodies Screening Test )		4	400
TPMT (Thiopurine Methyl Transferase ),	EDTA	10	7000
Transferrin	CLOT	1	450
Transferrin Saturation	CLOT	1	650
Triglycerides (Serum)	CLOT	0	300
Triple Marker (14 - 22.4)	CLOT	5	2400
Troponin - I	CLOT	0	1200
Troponin - T	EDTA	0	1200
Tryptase (Mast Cell)	CLOT	7	5800
TSH (ULTRA SENSITIVE,3RD	CLOT	1	300
TSH Receptor antibody	CLOT	7	5500
TSI (Thyroid stimulating immunoglobulin)		30	4900
tTG (Tissue transglut) IgA	CLOT	2	1200
tTG (Tissue transglut) IgG	CLOT	2	1200
Typhi Dot - IgG&IgM	CLOT	0	500
U1RNP	CLOT	5	3900
UIBC	CLOT	1	300
Urea	CLOT	0	170
Uric Acid	CLOT	0	170
Urinary ACR (Albumin Creatinine Ratio)	CONTAINER	0	550
Urinary Sodium	CONTAINER	0	200
Urine Bence Jones Protein (BJ)	CONTAINER	2	250
Urine Culture & Sensitivity	CONTAINER	3	400
Urine Drug Test	CONTAINER	0	3000
Urine Eosinophil count		0	120
Urine for Albumin	CONTAINER	0	150
Urine for Calcium	CONTAINER	0	200
Urine for Citrate	CONTAINER	2	200
Urine for Cytology		7	300
Urine for Microalbumin	CONTAINER	0	250
Urine for Oxalate	CONTAINER	2	450
Urine for Phosphorus	CONTAINER	0	200
Urine for Specific Gravity	CONTAINER	1	150
Urine for Uric acid	CONTAINER	0	170
Urine Glucose		0	70
URINE HEMOSIDERIN	CONTAINER	4	600
Urine KetoneBody / Acetone		0	120
Urine OBT		0	120
Urine pH		0	100
Urine Porphobilinogen (PBG) Qualitative	CONTAINER	5	200
Urine Protein 24 Hours	CONTAINER	1	300
Urine Protein Creatinine Ratio		1	300
Urine RE	CONTAINER	0	150
Urine Reducing substance	CONTAINER	0	150
Urine Sugar (Fasting)	CONTAINER	0	50
Urine sugar (PP)	CONTAINER	0	50
Urine Sugar Random	CONTAINER	0	50
Urine Urobilinogen	CONTAINER	0	120
Valproate	CLOT	2	750
Valproic Acid (Sodium valproate)	CLOT	2	750
Varicella Zoster Virus ( VZV) Antibody IgG	CLOT	2	1500
Varicella Zoster Virus ( VZV) Antibody IgM	CLOT	2	1500
Vascular Endothelial Growth Factor	CLOT	40	12500
VDRL- Rapid Test for Syphilis	CLOT	0	160
Vitamin - K	HEPARIN	7	6000
Vitamin A	CLOT	6	2800
Vitamin B1 (Thiamine)	CLOT	3	2500
Vitamin B12	CLOT	1	1000
Vitamin B6 , PYRIDOXINE	EDTA +	5	4300
Vitamin C	CLOT	5	2200
Vitamin D, 1,25 di-hydroxy	CLOT	5	3500
Vitamin D, 25 hydroxy(D3)	CLOT	1	1200
Vitamin D2, D3	CLOT	3	1900
Vitamin E	CLOT	7	2100
VLDL Cholesterol	CLOT	0	250
VMA Urine ( 24 Hrs)	CONTAINER	6	4500
VMA Urine ( Random)	CONTAINER	5	4500
vWF (VON WILLEBRAND FACTOR	SOD. CITRATE	7	6800
WEIL FELIX TEST	CLOT	7	1700
West Nile virus (WNV)	CLOT	4	2500
Widal Test	CLOT	0	150
Zika virus		4	2100
Zinc, 24-Hour Urine	Special lal	2	1050
Zinc, Random Urine	Special lal	2	1050
Zinc, Serum/Plasma		2	1050
ZnT8 antibody	CLOT	5	4500
"""

sush = []
for line in SUSHRUSHA_RAW.strip().splitlines():
    parts = line.split("\t")
    if len(parts) != 4:
        continue
    name, vial, days, rate = parts[0].strip(), parts[1].strip(), int(parts[2]), int(parts[3])
    sush.append({"name": name, "vial": vial, "days": days, "rate": rate})

print(f"Loaded {len(sush)} clean unique retail Sushrusha entries")

def norm(s):
    s = s.lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = s.replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    for drop in ["test", "serum", "plasma", "quantitative", "qualitative", "total", "level", "by", "method", "elisa", "clia", "automated", "profile", "screen", "panel", "random", "osudh24"]:
        pass
    return re.sub(r"\s+", " ", s).strip()

def core_key(s):
    t = norm(s)
    # Strip trailing generic words carefully (keep specificity like fasting/pp/urine/igg/igm/free!)
    t = re.sub(r"\b(test|serum|level|antibody|antibodies|factor|profile|activity|count)\b", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t

# Curated high-precision synonym map: regex on Osudh24 test name (lowercase) -> exact Sushrusha entry name substring
CURATED_MAP = [
    (r"^cbc test\b|^complete blood count\b|^cbp\b", "COMPLETE BLOOD COUNT (CBC)"),
    (r"^hemogram test$|^complete hemogram\b|^complete haemogram\b", "Complete HaemoGram"),
    (r"^hba1c\b(?!.*saver|.*pack|.*year|.*sugar free)|^glycosylated h(a)?emoglobin\b", "Glycosylated Haemoglobin - HbA1c"),
    (r"^fbs\b|^fasting blood sugar\b|^glucose[\s\-]*fasting\b(?!.*urine)", "Glucose Fasting (Plasma )"),
    (r"^ppbs\b|^post[\s\-]*prandial blood sugar\b|^glucose[\s\-]*pp\b(?!.*urine)", "Glucose PP"),
    (r"^rbs\b|^random blood sugar\b|^glucose[\s\-]*random\b(?!.*urine)", "Glucose Random (Plasma )"),
    (r"^glucose[\s\-]*\(urine\)|^urine glucose$", "Urine Glucose"),
    (r"^urine glucose\s*\(fasting\)", "Urine Sugar (Fasting)"),
    (r"^urine glucose\s*\(post prandial\)", "Urine sugar (PP)"),
    (r"^urine glucose\s*\(random\)", "Urine Sugar Random"),
    (r"^lipid profile\b|^lipid screen$", "Lipid Profile"),
    (r"^lft.*with ggt|^liver function test.*ggt", "LFT with GGT"),
    (r"^lft\b|^liver function test\b(?!.*ggt)|^liver function screen$", "LFT (Liver Function Test)"),
    (r"^kft\b|^kidney function test\b|^renal profile.*kft", "KFT(Kidney function tests)"),
    (r"^thyroid profile\s*\(t3\s*t4\s*tsh\)|^thyroid profile total\b", "T3 , T4 & TSH(Ultrasensitive, 3rd"),
    (r"^free and total thyroid profile|^thyroid profile free\b", "F-T3, F-T4 & TSH(Ultrasensitive, 3rd"),
    (r"^tsh test\b|^tsh\b(?!.*receptor|.*stimulat)", "TSH (ULTRA SENSITIVE,3RD"),
    (r"^t3 test\b|^total t3\b|^triiodothyronine\b", "T3 (Total Tri-iodothyronine)"),
    (r"^t4 test\b|^total t4\b|^thyroxine\b(?!.*binding)", "T4 (Total Thyroxine)"),
    (r"^free t3\b|^ft3\b", "F-T3 (Free Tri-iodothyronine)"),
    (r"^free t4\b|^ft4\b", "F-T4 (Free Thyroxine)"),
    (r"^reverse t3\b|^t3 reverse\b", "T3 REVERSE"),
    (r"^thyroglobulin\b(?!.*anti)", "Thyroglobulin (Tg)"),
    (r"^anti thyroglobulin\b", "Anti Tg (Anti Thyroglobulin) Antibody"),
    (r"^anti tpo\b|^thyroid peroxidase\b", "Anti TPO/microsomal (Anti Thyroid"),
    (r"^tsh receptor antibod", "TSH Receptor antibody"),
    (r"^thyroid stimulating immunoglobulin|^tsi\b", "TSI (Thyroid stimulating immunoglobulin)"),
    (r"^crp test\b|^c[\s\-]*reactive protein\b(?!.*hs|.*high)", "CRP (C-Reactive Protein) Test"),
    (r"^hs[\s\-]*crp\b|^high[\s\-]*sensitivity c[\s\-]*reactive", "HS-CRP (High-Sensitivity C-Reactive"),
    (r"^esr\b|^erythrocyte sedimentation", "ESR (Erythrocyte Sedimentation Rate)"),
    (r"^hb\s*\(haemoglobin\)|^h(a)?emoglobin test\b|^hb%?\b", "Hb% (Haemoglobin)"),
    (r"^blood group\b", "Blood Group (A, B & O) & Rh (D) factor"),
    (r"^urine routine test\b", "Urine RE"),
    (r"^urine protein creatinine ratio\b", "Urine Protein Creatinine Ratio"),
    (r"^urine acr\b|^urinary acr\b|^albumin.*creatinine ratio\b", "Urinary ACR (Albumin Creatinine Ratio)"),
    (r"^urine microalbumin\b|^microalbumin\b", "Urine for Microalbumin"),
    (r"^urine[\s\-]*bence jones", "Urine Bence Jones Protein (BJ)"),
    (r"^urine culture", "Urine Culture & Sensitivity"),
    (r"^urine ketone", "Urine KetoneBody / Acetone"),
    (r"^urine ph$", "Urine pH"),
    (r"^urine specific gravity$", "Urine for Specific Gravity"),
    (r"^urine urobilinogen$", "Urine Urobilinogen"),
    (r"^urine reducing substance", "Urine Reducing substance"),
    (r"^urine hemosiderin", "URINE HEMOSIDERIN"),
    (r"^urine osmolality", "Osmolality Serum"),  # skip — replaced below
    (r"^creatinine\s*(test|serum)?$", "Creatinine"),
    (r"^urea\s*(test|serum)?$|^blood urea\b", "Urea"),
    (r"^bun\b|^blood urea nitrogen\b", "BUN (Blood Urea Nitrogen)"),
    (r"^uric acid\s*(test|serum)?$", "Uric Acid"),
    (r"^egfr\b|^estimated glomerular", "EGFR/GFR (Glomerular Filtration Rate)"),
    (r"^cystatin[\s\-]*c\b", "Cystatin-C"),
    (r"^electrolyte[s]?\s*(test|panel|profile)?$", "Electrolyte Profile"),
    (r"^sodium\s*(test|serum)?$", "Sodium"),
    (r"^potassium\s*(test|serum)?$", "Potassium"),
    (r"^chloride\s*(test|serum)?$", "Chloride"),
    (r"^bicarbonate\b", "Bicarbonate (HCO3)"),
    (r"^calcium\s*(test|serum|total)?$", "Calcium"),
    (r"^calcium.*ionized|^ionized calcium", "Calcium(Ionized)"),
    (r"^phosphorus\b|^inorganic phosphorus", "Phosphorus"),
    (r"^magnesium\b(?!.*urine)", "Magnesium (Mg)"),
    (r"^total protein\b", "Total Protein"),
    (r"^albumin test$|^albumin serum$|^albumin$", "Albumin (Serum)"),
    (r"^globulin\b", "Globulin (Serum)"),
    (r"^bilirubin\s*total\b", "Bilirubin Total"),
    (r"^sgot\b|^ast test\b|^aspartate amino", "SGOT / AST"),
    (r"^sgpt\b|^alt test\b|^alanine amino", "SGPT / ALT"),
    (r"^alkaline phosphatase\b|^alp test\b", "ALP (Alkaline Phosphatase)"),
    (r"^ggt\b|^ggtp\b|^gamma gt\b", "GGT (Gamma GT )"),
    (r"^ldh test\b|^lactate dehydrogenase\b", "LDH (Lactate Dehydrogenase)"),
    (r"^amylase\s*(test|serum)?$", "Amylase"),
    (r"^lipase\s*(test|serum)?$", "Lipase"),
    (r"^cholesterol[\s\-]*total$|^total cholesterol\b", "Cholesterol Total"),
    (r"^hdl cholesterol\b|^direct hdl\b", "HDL Cholesterol"),
    (r"^ldl cholesterol\b|^direct ldl\b", "LDL Cholesterol"),
    (r"^vldl cholesterol\b", "VLDL Cholesterol"),
    (r"^triglycerides?\b(?!.*fluid)", "Triglycerides (Serum)"),
    (r"^lipoprotein\s*\(?a\)?\b", "Lipoprotein (A)"),
    (r"^apolipoprotein b\b", "Apolipoprotien B"),
    (r"^apolipoprotein a1.*b\b", "Apolipoprotien A1 & B"),
    (r"^homocysteine\b", "Homo cysteine"),
    (r"^troponin[\s\-]*i\b", "Troponin - I"),
    (r"^troponin[\s\-]*t\b", "Troponin - T"),
    (r"^nt[\s\-]*probnp\b|^nt pro bnp\b", "Nt Pro Bnp"),
    (r"^bnp\b", "BNP"),
    (r"^cpk[\s\-]*mb\b|^ck[\s\-]*mb\b", "CPK-MB"),
    (r"^cpk\b|^creatine phosphokinase\b|^ck total\b", "CPK (Creatine Phosphokinase)"),
    (r"^vitamin b12\s*(test)?$", "Vitamin B12"),
    (r"^vitamin d\s*(test)?$|^25[\s\-]*hydroxy vitamin d\b", "Vitamin D, 25 hydroxy(D3)"),
    (r"^vitamin d\s*\(1,25", "Vitamin D, 1,25 di-hydroxy"),
    (r"^vitamin b1\b", "Vitamin B1 (Thiamine)"),
    (r"^vitamin b6\b", "Vitamin B6 , PYRIDOXINE"),
    (r"^vitamin c\b", "Vitamin C"),
    (r"^vitamin e\b", "Vitamin E"),
    (r"^vitamin[\s\-]*a\b", "Vitamin A"),
    (r"^vitamin k1?\b", "Vitamin - K"),
    (r"^folic acid\b|^folate\s*(test|serum)?$", "Folic Acid"),
    (r"^iron[\s\-]*(test|serum)?$", "Iron - Serum"),
    (r"^tibc\b", "TIBC"),
    (r"^uibc\b", "UIBC"),
    (r"^ferritin\b", "Ferritin"),
    (r"^transferrin saturation\b", "Transferrin Saturation"),
    (r"^transferrin\b(?!.*sat)", "Transferrin"),
    (r"^iron profile\b|^iron studies\b", "IRON PROFILE"),
    (r"^insulin fasting\b|^insulin\s*\(?\s*fasting", "Insulin ( Fasting )"),
    (r"^insulin pp\b|^insulin\s*\(?\s*pp", "Insulin ( PP )"),
    (r"^insulin random\b", "Insulin (Random)"),
    (r"^insulin antibod", "Insulin Antibody"),
    (r"^c[\s\-]*peptide\b(?!.*post|.*pp)", "C-Peptide Level"),
    (r"^c[\s\-]*peptide.*(post|pp)", "C-Peptide Level Post Prandial"),
    (r"^homa[\s\-]*ir\b(?!.*b)", "Homa IR"),
    (r"^fructosamine\b", "Fructosamine"),
    (r"^proinsulin\b", "Proinsulin"),
    (r"^amh\b|^anti[\s\-]*mullerian", "AMH"),
    (r"^fsh\b(?!.*lh|.*prl)", "FSH (Follicle Stimulating Hormone)"),
    (r"^lh\b(?!.*fsh|.*prl)", "LH (Lutenising Hormone)"),
    (r"^prolactin\b|^prl\b", "PRL (Prolactin)"),
    (r"^progesterone\b(?!.*17)", "Progesterone"),
    (r"^17[\s\-]*alpha[\s\-]*hydroxyprogesterone|^17[\s\-]*ohp\b", "Progesterone(17 - OH)"),
    (r"^estradiol\b|^estrogen\b", "Estrogen / Estradiol (E2)"),
    (r"^estriol\b", "Estriol (E3)"),
    (r"^testosterone\s*(total|test)?$", "Testosterone"),
    (r"^free testosterone\b", "Free Testosterone"),
    (r"^dhea[\s\-]*s\b|^dehydroepiandrosterone sulphate", "DHEA - S (Dehydroepiandrosterone -"),
    (r"^dht\b|^dihydrotestosterone\b", "Dihydrotestosteron (DHT)"),
    (r"^shbg\b|^sex hormone binding", "SHBG (Sex Hormone Binding Globulin)"),
    (r"^acth\b", "ACTH (Adrenocorticotropic hormone)"),
    (r"^cortisol\s*\(?(morning|am)", "Cortisol (Morning)"),
    (r"^cortisol\s*\(?(evening|pm)", "Cortisol (Evening)"),
    (r"^cortisol\b(?!.*urine|.*24)", "Cortisol (Random)"),
    (r"^pth\b|^parathyroid hormone\b", "PTH (Para Thyroid Hormone) - (Intact"),
    (r"^growth hormone\b|^gh\b", "GH (Growth Hormone)"),
    (r"^aldosterone\b(?!.*renin)", "Aldosterone"),
    (r"^beta hcg\b(?!.*free|.*urine)", "Beta hCG (Beta human Chorionic"),
    (r"^free beta hcg\b", "Free Beta hCG quantitative"),
    (r"^pregnancy test\b", "Pregnancy test (human chorionic"),
    (r"^ca[\s\-]*125\b", "CA 125 (Overian Cancer Marker)"),
    (r"^ca[\s\-]*15\.?3\b", "CA 15.3 (Breast Cancer Marker)"),
    (r"^ca[\s\-]*19\.?9\b", "CA 19.9 (Pancreatic Cancer Marker)"),
    (r"^ca[\s\-]*72\.?4\b", "CA 72.4 (Gastric Cancer Marker)"),
    (r"^cea\b|^carcino embryonic", "CEA (Carcino Embryonic Antigen)"),
    (r"^afp\b|^alpha feto", "AFP (Alpha Feto Protein)"),
    (r"^psa\s*(total|test)?$|^prostate specific antigen\b(?!.*free|.*urine)", "PSA (Prostate Specific Antigen)"),
    (r"^free psa\b", "Free P S A"),
    (r"^he4\b", "HE4"),
    (r"^roma\b", "ROMA"),
    (r"^d[\s\-]*dimer\b", "D-DIMER, Quantitative"),
    (r"^pt[\s\-]*inr\b|^prothrombin time\b", "Prothrombin time with INR"),
    (r"^aptt\b|^activated partial thromboplastin", "APTT (Activated Partial Thromboplastin"),
    (r"^fibrinogen\b(?!.*degrad)", "Fibrinogen"),
    (r"^platelet count\b", "Platelet / Thrombocyte Count"),
    (r"^reticulocyte count\b", "Reticulocyte Count"),
    (r"^absolute eosinophil\b|^aec test\b", "Absolute Eosinophil count"),
    (r"^absolute lymphocyte\b|^alc\b", "Absolute Lymphocyte count"),
    (r"^absolute monocyte\b", "Absolute Monocyte count"),
    (r"^absolute neutrophil\b", "Absolute Neutrophil count"),
    (r"^mpv\b|^mean platelet volume\b", "MPV(Mean Platelet Volume)"),
    (r"^rdw\b", "RDW"),
    (r"^mcv\b", "MCV (Mean Corpuscular Volume)"),
    (r"^mch\b(?!c)", "MCH (Mean Corpuscular Haemoglobin)"),
    (r"^mchc\b", "MCHC (Mean Corpuscular Haemoglobin"),
    (r"^pcv\b|^packed cell volume\b", "PCV (Packed Cell Volume)"),
    (r"^rbc count\b", "RBC Count"),
    (r"^widal test\b", "Widal Test"),
    (r"^typhidot\b|^typhi dot\b", "Typhi Dot - IgG&IgM"),
    (r"^dengue ns1\b", "Dengue NS 1 ELISA"),
    (r"^dengue igg\b(?!.*igm)", "Dengue IgG Elisa"),
    (r"^dengue igm\b(?!.*igg)", "Dengue IgM(MAC) Elisa"),
    (r"^dengue igg and igm|^dengue igg & igm", "DENGUE IgG&IgM by elisa"),
    (r"^dengue profile\b", "Dengue Profile (NS1,IgG & IgM) ELISA"),
    (r"^malaria.*antigen\b|^malaria pf", "Malaria Pf & Pv Antigen"),
    (r"^malaria\b|^mp\b", "MP (Malaria Parasites) Thick & Thin"),
    (r"^chikungunya.*igm\b(?!.*igg)", "Chikungunya IgM (ELISA)"),
    (r"^chikungunya.*pcr\b", "Chikungunya Real-Time PCR"),
    (r"^covid[\s\-]*19.*rt[\s\-]*pcr\b|^rt[\s\-]*pcr.*covid|^sars[\s\-]*cov[\s\-]*2.*rt[\s\-]*pcr", "SARS-COV-2(COVID 19) RT PCR"),
    (r"^hbsag\b", "HBsAg (Hepatitis B surface Antigen) CLIA"),
    (r"^anti hcv\b|^hcv antibody\b", "Anti HCV Quantitative"),
    (r"^hiv 1 and 2\b|^hiv i\s*&\s*ii\b", "HIV I & II CLIA"),
    (r"^vdrl\b", "VDRL- Rapid Test for Syphilis"),
    (r"^rpr\b", "RPR (Rapid Plasma Reagin)"),
    (r"^tpha\b", "TPHA (Syphilis Antibodies Screening Test )"),
    (r"^aso\b|^anti streptolysin", "ASO (Anti Streptolysin- O) Quantitative"),
    (r"^ra factor\b|^rheumatoid factor\b", "RA (Rheumatoid Factor) Factor Test-"),
    (r"^anti ccp\b", "Anti CCP Antibody"),
    (r"^ana\b(?!.*profile)|^anti nuclear antibod(?!.*profile)", "ANA (Anti Nuclear AntiBody)"),
    (r"^ana profile\b", "ANA Profile"),
    (r"^anti ds[\s\-]*dna\b", "Anti Ds DNA AntiBody"),
    (r"^hla[\s\-]*b27\s*pcr\b", "HLA B27 PCR"),
    (r"^hla[\s\-]*b27\b", "HLA B27"),
    (r"^ace test\b|^angiotensin converting enzyme", "ACE (Angiotensin Converting Enzyme)"),
    (r"^ada\b|^adenosine deaminase", "ADA (Adenosine Deaminase Activity)"),
    (r"^ceruloplasmin\b", "Ceruloplasmin"),
    (r"^copper\s*(test|serum)?$", "Copper (Serum)"),
    (r"^zinc\s*(test|serum)?$", "Zinc, Serum/Plasma"),
    (r"^zinc.*random.*urine|^zinc.*urine.*random", "Zinc, Random Urine"),
    (r"^lead\b(?!.*poison)", "Lead Level"),
    (r"^lithium\b", "Lithium"),
    (r"^digoxin\b", "Digoxin"),
    (r"^carbamazepine\b", "Carbamazepine"),
    (r"^phenytoin\b", "Phenytoin / Dilantin"),
    (r"^phenobarbitone\b", "Phenobarbitone"),
    (r"^valproic acid\b|^valproate\b", "Valproic Acid (Sodium valproate)"),
    (r"^tacrolimus\b", "Tacrolimus"),  # not in Sushrusha, safely ignored
    (r"^cyclosporine\b", "Cyclosporine Level"),
    (r"^everolimus\b", "EVEROLIMUS"),
    (r"^procalcitonin\b|^pct\b", "PCT (Procalcitonin)"),
    (r"^il[\s\-]*6\b|^interleukin[\s\-]*6\b", "IL-6(Interleukin 6)"),
    (r"^immunoglobulin e\b|^ige\b|^total ige\b", "Immunoglobulin E - (IgE)"),
    (r"^immunoglobulin a\b|^iga\b", "Immunoglobulin A - (IgA)"),
    (r"^immunoglobulin g\b(?!.*4)|^igg\b", "Immunoglobulin G - (IgG)"),
    (r"^immunoglobulin m\b|^igm\b", "Immunoglobulin M - (IgM)"),
    (r"^immunoglobulin.*g4\b|^igg4\b|^igg subclass 4", "Immunoglobulin IGG Subclass 4"),
    (r"^complement c3\b|^c3\b", "C3 (Complement - 3)"),
    (r"^complement c4\b|^c4\b", "C4 (Complement - 4)"),
    (r"^coombs.*direct\b", "Coombs Test Direct"),
    (r"^coombs.*indirect\b", "Coombs Test Indirect"),
    (r"^g6pd\b", "G6PD Quantitative"),
    (r"^haptoglobin\b", "Haptoglobin(N)"),
    (r"^semen analysis\b", "Semen Analysis"),
    (r"^stool routine\b", "Stool Routine"),
    (r"^stool occult blood\b|^stool obt\b", "Stool OBT"),
    (r"^stool calprotectin\b|^fecal calprotectin\b", "Stool For Calprotectin"),
    (r"^fecal elastase\b", "Fecal Elastase(U)"),
    (r"^stool reducing\b", "Stool Reducing substance"),
    (r"^stool.*giardia\b", "Stool For Giardia Antigen"),
    (r"^sputum routine\b", "Sputum Routine"),
    (r"^double marker\b", "Double Marker Pregnancy Screen Dual"),
    (r"^triple marker\b", "Triple Marker (14 - 22.4)"),
    (r"^quadruple marker\b|^quadruple test\b", "Quadruple Test (14 - 22 )"),
    (r"^pap smear.*lbc\b|^liquid based cytology", "PAP SMEAR LBC"),
    (r"^tb gold\b|^quantiferon\b|^interferon gamma\b", "TB Gold Quantiferon (Interferon-Gamma"),
    (r"^genexpert\b|^cbnaat\b|^truenat\b", "MTB (GENEXPERT/CBNAAT/TrueNat"),
    (r"^ttg[\s\-]*iga\b|^tissue transglutaminase.*iga", "tTG (Tissue transglut) IgA"),
    (r"^ttg[\s\-]*igg\b|^tissue transglutaminase.*igg", "tTG (Tissue transglut) IgG"),
    (r"^rubella igg\b(?!.*igm)", "Rubella IgG"),
    (r"^rubella igm\b(?!.*igg)", "Rubella IgM"),
    (r"^toxoplasma igg\b(?!.*igm)", "Toxoplasma IgG"),
    (r"^toxoplasma igm\b(?!.*igg)", "Toxoplasma IgM"),
    (r"^cmv igg\b(?!.*igm)", "CMV (Cytomegalovirus ) IgG"),
    (r"^cmv igm\b(?!.*igg)", "CMV (Cytomegalovirus ) IgM"),
    (r"^varicella.*igg\b", "Varicella Zoster Virus ( VZV) Antibody IgG"),
    (r"^varicella.*igm\b", "Varicella Zoster Virus ( VZV) Antibody IgM"),
    (r"^herpes.*1.*2.*igg\b|^hsv.*1.*2.*igg\b", "Herpes Simplex Virus-1+2(HSV-1+2) IgG"),
    (r"^herpes.*1.*2.*igm\b|^hsv.*1.*2.*igm\b", "Herpes Simplex Virus-1+2(HSV-1+2) IgM"),
    (r"^torch.*igg.*igm\b", "Torch Panel (IgG & IgM)"),
    (r"^torch.*igg\b(?!.*igm)", "Torch Panel (IgG)"),
    (r"^torch.*igm\b(?!.*igg)", "Torch Panel (IgM)"),
    (r"^acetylcholine receptor\b|^achr\b", "Acetylcholine Receptor (ACHR) Binding"),
    (r"^aldolase\b", "Aldolase"),
    (r"^1,3 beta[\s\-]*d[\s\-]*glucan\b|^beta[\s\-]*d[\s\-]*glucan\b", "BETA GLUCAN"),
    (r"^beta 2 microglobulin\b|^beta[\s\-]*2 microglobulin", "Beta -2 Microglobulin (Beta - 2M)"),
    (r"^von willebrand factor\b|^vwf\b", "vWF (VON WILLEBRAND FACTOR"),
    (r"^weil felix\b", "WEIL FELIX TEST"),
    (r"^znt8\b", "ZnT8 antibody"),
    (r"^gad[\s\-]*65\b", "GAD-65"),
    (r"^ia[\s\-]*2\b", "IA-2 ANTIBODY"),
    (r"^serotonin\b", "Serotonin"),
    (r"^vma.*urine.*24\b", "VMA Urine ( 24 Hrs)"),
    (r"^vma.*urine.*random\b|^vma.*spot\b", "VMA Urine ( Random)"),
    (r"^metanephrine.*24\b", "Metanephrine (Urine 24 hrs)"),
    (r"^metanephrine.*free\b", "Metanephrine Free (Plasma)"),
    (r"^normetanephrine.*24\b", "Normetanephrines (24 Hrs Urine)"),
    (r"^5[\s\-]*hiaa\b", "5 HIAA ( 24 Hrs Urine)"),
    (r"^pla2 receptor antibod\b|^phospholipase a2 receptor antibod", "Phospholipase A2 Receptor Antibody ("),
    (r"^calcitonin\b", "Calcitonin"),
    (r"^lactate\b(?!.*dehydrogenase)", "Lactate"),
    (r"^ammonia\b", "AMMONIA EDTA (NH3)"),
    (r"^bile acid\b", "Bile Acid"),
    (r"^allergy dust panel\b", "Allergy Dust Panel"),
    (r"^anti[\s\-]*ccp\b", "Anti CCP Antibody"),
    (r"^anti[\s\-]*ro\b", "Anti RO"),
    (r"^anti[\s\-]*la\b", "Anti LA"),
    (r"^anti[\s\-]*jo1\b", "Anti Jo1"),
    (r"^anti[\s\-]*scl[\s\-]*70\b|^scl[\s\-]*70\b", "Scl-70 (Scleroderma) Antibody"),
    (r"^anti[\s\-]*smooth muscle\b|^asma\b", "Anti Smooth Muscle Antibody(ASMA)"),
    (r"^anti[\s\-]*mitochondrial\b|^ama\b", "AMA (Antimitochondrial antibodies)"),
    (r"^anti[\s\-]*lkm\b|^lkm\b", "LKM - Liver Kidney Microsomal Antibody"),
    (r"^lupus anticoagulant\b", "Lupus Anticoagulent"),
    (r"^c[\s\-]*anca\b", "c-ANCA (PR-3)"),
    (r"^p[\s\-]*anca\b", "p-Anca (Mpo)"),
    (r"^protein c\b", "Protein-C Functional"),
    (r"^protein s.*free\b", "Protein-S, (Free ) Antigen"),
    (r"^protein s\b", "Protein-S Functional"),
    (r"^factor v leiden\b", "Factor V Leiden Mutation Analysis"),
    (r"^jak2 v617f\b", "JAK2 V617F"),
    (r"^karyotyping\b", "Karyotyping (Chromosomal Analysis)"),
    (r"^west nile virus.*igg\b|^west nile virus.*igm\b|^west nile virus\b", "West Nile virus (WNV)"),
    (r"^zika virus\b", "Zika virus"),
    (r"^thallium\b", "Thallium (24hrs urine/Random"),
    (r"^selenium\b", "Selenium, (24hrs urine/random"),
    (r"^arterial.*|acid phosphatase.*prostatic", "Acid Phosphatase Prostatic"),
    (r"^activated protein c", None),  # skip accidental match
    (r"^alcohol[\s\-]*blood\b", "Alcohol"),
    (r"^aldehyde.*kala azar", "Aldehyde Test (AT)"),
    (r"^beta[\s\-]*2 glycoprotein.*iga\b", "Beta 2 Glycoprotein 1, IgA"),
    (r"^beta[\s\-]*2 glycoprotein.*igg\b", "Beta 2 Glycoprotein 1, IgG"),
    (r"^beta[\s\-]*2 glycoprotein.*igm\b", "Beta 2 Glycoprotein 1, IgM"),
    (r"^anti cardiolipin.*iga\b", "Anti Cardiolipin AntiBody IgA"),
    (r"^anti cardiolipin.*igg\b", "Anti Cardiolipin AntiBody IgG"),
    (r"^anti cardiolipin.*igm\b", "Anti Cardiolipin AntiBody IgM"),
    (r"^pcod profile\b", "PCOD profile"),
    (r"^hiv 1 and 2.*western blot", "HIV 1 & 2 Antibodies, Western Blot"),
    (r"^h\.?\s*pylori.*igg\b|^helicobacter pylori igg\b", "Helicobacter pylori IgG"),
    (r"^h\.?\s*pylori.*igm\b|^helicobacter pylori igm\b", "Helicobacter Pylori, IgM"),
    (r"^h\.?\s*pylori.*iga\b|^helicobacter pylori iga\b", "Helicobacter pylori IgA"),
    (r"^h\.?\s*pylori.*stool|^faecal antigen for h", "Faecal Antigen for H. Pylori (Stool)"),
    (r"^nmo.*mog\b", "NMO AND MOG ANTIBODY PROFILE"),
    (r"^scrub typhus.*igg\b", "Scrub Typhus (Tsutsugamushi),Igg"),
    (r"^scrub typhus.*igm\b", "Scrub Typhus (Tsutsugamushi),IgM"),
    (r"^leptospira.*igg\b(?!.*igm)", "Leptospira AntiBody IgG - Serum"),
    (r"^leptospira.*igm\b(?!.*igg)", "Leptospira AntiBody IgM - Serum"),
    (r"^brucella.*igg\b(?!.*igm)", "Brucellla Antibody IgG"),
    (r"^brucella.*igm\b(?!.*igg)", "Brucellla Antibody IgM"),
    (r"^measles.*igg\b", "Measles AntiBody IgG"),
    (r"^measles.*igm\b", "Measles AntiBody IgM"),
    (r"^mumps.*igg\b", "Mumps Virus Antibody IgG"),
    (r"^mumps.*igm\b", "Mumps Virus Antibody IgM"),
    (r"^mycoplasma.*igg\b(?!.*igm)", "Mycoplasma Antibodies IgG"),
    (r"^mycoplasma.*igm\b(?!.*igg)", "Mycoplasma Antibodies IgM"),
    (r"^b\.?\s*pertussis\b|^bordetella pertussis", "B.PERTUSSIS ANTIBODIES"),
    (r"^aspergillus.*igm\b", "Aspergillus Antibody IgM"),
    (r"^aspergillus.*ige\b", "Aspergillus Fumigatus - IgE"),
    (r"^aspergillus.*igg\b", "Aspergillus fumigatus IgG"),
    (r"^anca.*pr[\s\-]*3\b", "c-ANCA (PR-3)"),
    (r"^anca.*mpo\b", "p-Anca (Mpo)"),
    (r"^erythropoietin\b|^epo\b", "Erythropoietin, EPO"),
    (r"^plasma renin activity\b", "Plasma Renin Activity (PRA)"),
    (r"^pivka[\s\-]*ii\b", "PIVKA II Hepatocelluler carcinoma"),
    (r"^p1np\b", "P1NP (Procollagen Type 1 Amino Terminal"),
    (r"^omega[\s\-]*3\b", "Omega-3 fatty acids"),
    (r"^vascular endothelial growth factor\b", "Vascular Endothelial Growth Factor"),
    (r"^iglon5\b", "IgLON5 Antibody"),
    (r"^immature platelet fraction\b|^ipf\b", "IPF(Immature Platelet Fraction)"),
    (r"^peripheral smear\b", "Peripheral Smear"),
    (r"^reticulocyte\b", "Reticulocyte Count"),
    (r"^sickling\b", "Sickling, Screening Test"),
    (r"^osmotic fragility\b", "Osmotic fragility Test"),
    (r"^hplc\b|^haemoglobin electrophoresis\b|^hemoglobin electrophoresis\b", "Haemoglobin Electrophoresis(BIORAD)"),
    (r"^methemoglobin\b|^methhaemoglobin\b", "METHHAEMOGLOBIN,SERUM"),
    (r"^feno\b", "FeNO (fractional exhaled nitric oxide)"),
    (r"^thrombin time\b", "Thrombin Time"),
    (r"^bt\s*(&|and)\s*ct\b", "BT & CT (Bleeding Time & Clotting Time)"),
    (r"^serum osmolality$|^osmolality serum$", "Osmolality Serum"),
    (r"^urea.*24", "Urea ( 24 hrs urine)"),
    (r"^calcium.*24", "Calcium, 24hrs Urine"),
    (r"^cortisol.*24", "Cortisol Free (24 hrs urine)"),
    (r"^copper.*24", "Copper 24 hrs. Urine"),
    (r"^copper.*random.*urine", "Copper Random Urine"),
    (r"^creatinine.*24", "Creatinine( 24 hrs. urine)"),
    (r"^urine.*protein.*24", "Urine Protein 24 Hours"),
]

# Filter out the accidental placeholders above
CURATED_MAP = [(p, t) for p, t in CURATED_MAP if t is not None and p not in (r"^urine osmolality$", r"^arterial.*|acid phosphatase.*prostatic")]
CURATED_MAP.append((r"^acid phosphatase.*prostatic", "Acid Phosphatase Prostatic"))

# Build lookup tables for Sushrusha
sush_by_exact = {s["name"]: s for s in sush}
sush_by_norm = {}
sush_by_core = {}
for s in sush:
    nk = norm(s["name"])
    ck = core_key(s["name"])
    if nk and nk not in sush_by_norm:
        sush_by_norm[nk] = s
    if ck and len(ck) >= 4 and ck not in sush_by_core:
        sush_by_core[ck] = s


def find_sushrusha_match(osudh_name, tcode, markers):
    # NEVER price-match big multi-marker packages/clinic programs to single tests
    if tcode == 2:
        return None
    if tcode == 1 and markers >= 15:
        return None

    nl = osudh_name.lower().strip()

    # Guard against matching annual/saver/maxi/mini/advance/comprehensive packs to a single test
    if any(w in nl for w in ["saver pack", "year saver", "full year", "maxi ", "mini ", "super ", "ultra ", "platinum", "sovereign", "executive", "annual", "advance", "essential", "master", "comprehensive", "complete vitality", "combo", "with doctor", "+ doctor"]):
        return None
    # Guard against matching urine/stool/fluid/spot/24-hr test names against a serum test
    def sample_conflict(a, b):
        al, bl = a.lower(), b.lower()
        for tok in ["urine", "urinary", "stool", "fecal", "faecal", "sputum", "csf", "fluid", "swab", "24 hr", "24-hr", "24h", "24 hour", "spot"]:
            in_a = tok in al
            in_b = tok in bl
            if in_a != in_b:
                # allow "urine re" vs "urine routine"
                if tok in ("urine", "urinary") and ("urine" in al or "urinary" in al) and ("urine" in bl or "urinary" in bl):
                    continue
                if tok in ("stool", "fecal", "faecal") and any(x in al for x in ("stool", "fecal", "faecal")) and any(x in bl for x in ("stool", "fecal", "faecal")):
                    continue
                if tok in ("24 hr", "24-hr", "24h", "24 hour") and any(x in al for x in ("24 hr", "24-hr", "24h", "24 hour", "24hrs")) and any(x in bl for x in ("24 hr", "24-hr", "24h", "24 hour", "24hrs")):
                    continue
                return True
        return False

    # Stage 1: Curated high-precision synonym map (only for individual/small tests)
    if tcode in (0, 3) or markers <= 14:
        for pat, target_name in CURATED_MAP:
            if re.search(pat, nl):
                # Avoid matching multi-test panels with single test regexes when markers > 5
                if markers > 5 and target_name not in (
                    "COMPLETE BLOOD COUNT (CBC)", "Complete HaemoGram", "Lipid Profile",
                    "LFT (Liver Function Test)", "LFT with GGT", "KFT(Kidney function tests)", "Urine RE",
                    "IRON PROFILE", "Electrolyte Profile", "PCOD profile", "ANA Profile",
                    "Allergy Dust Panel", "Torch Panel (IgG & IgM)",
                ):
                    continue
                if target_name in sush_by_exact and not sample_conflict(osudh_name, target_name):
                    return sush_by_exact[target_name]

    # Stage 2: Strict normalized exact match
    nk = norm(osudh_name)
    if nk in sush_by_norm:
        cand = sush_by_norm[nk]
        if (tcode in (0, 3) or (markers <= 5)) and not sample_conflict(osudh_name, cand["name"]):
            return cand

    # Stage 3: Strict core key match (requires exact remaining medical words, min 7 chars)
    if tcode in (0, 3):
        ck = core_key(osudh_name)
        if len(ck) >= 7 and ck in sush_by_core:
            cand = sush_by_core[ck]
            if not sample_conflict(osudh_name, cand["name"]):
                return cand

    return None


data = json.load(open(CAT_PATH, encoding="utf-8"))
matched_count = 0
matched_samples = []
unmatched_count = 0

new_records = []
for r in data["records"]:
    # r = [id, name, catIdx, typeCode, markers, badgeIdx]
    rec_id, nm, cat_idx, tcode, markers, bcode = r
    m = find_sushrusha_match(nm, tcode, markers)
    if m:
        matched_count += 1
        # Append [price, vial, reportDays]
        new_records.append([rec_id, nm, cat_idx, tcode, markers, bcode, m["rate"], m["vial"], m["days"]])
        matched_samples.append((nm, m["name"], m["rate"], m["vial"], m["days"]))
    else:
        unmatched_count += 1
        new_records.append([rec_id, nm, cat_idx, tcode, markers, bcode, 0, "", -1])

print(f"\nMatched with Sushrusha PDF: {matched_count} / {len(new_records)}")
print(f"Left blank (no Sushrusha match): {unmatched_count}")

# Spot-check for any questionable matches (e.g. Osudh24 name differs wildly from Sushrusha)
print("\n--- First 25 matched ---")
for nm, sn, rate, vial, days in matched_samples[:25]:
    print(f"  ₹{rate:<5} | {days:2d}d | {nm:<42} <= {sn}")

print("\n--- Random/key core matches ---")
for key in ["cbc", "hba1c", "lipid", "lft", "kft", "thyroid", "tsh", "vitamin d", "vitamin b12", "urine routine", "fbs", "fasting blood", "iron", "ferritin", "dengue", "widal", "beta hcg", "ca 125", "psa"]:
    hits = [x for x in matched_samples if key in x[0].lower()][:2]
    for nm, sn, rate, vial, days in hits:
        print(f"  ₹{rate:<5} | {days:2d}d | {nm:<42} <= {sn}")

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump({
        "categories": data["categories"],
        "badges": data["badges"],
        "records": new_records,
    }, f, ensure_ascii=False, separators=(",", ":"))

print(f"\nSaved {OUT_PATH} ({os.path.getsize(OUT_PATH):,} bytes)")
