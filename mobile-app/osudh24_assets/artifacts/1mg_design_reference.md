# Tata 1mg — Mobile Design & Architecture Reference

> Captured from **https://www.1mg.com** at a **390×844** mobile viewport (including `/search/all?name=Paracetamol` and `/categories/diabetes-1`).  
> *Purpose:* Reference benchmark to guide **Osudh24**'s UX, category taxonomy, typography hierarchy, and product-card patterns while preserving Osudh24's own brand identity (`#2255a6` blue & `#0f8d45` green).

---

## 1. Typography & Font System

**Loaded Webfonts:**
- **`Poppins`** (`300` Light, `400` Regular/Italic, `500` Medium, `600` SemiBold, `700` Bold) — primary UI & headings
- **`Figtree`** (`100–800` variable)
- **`Cabinet Grotesk`** (variable)

**Type Scale (Base `14px`, line-height `1.5`):**

| Role | Size | Weight | Usage |
| :--- | :--- | :--- | :--- |
| Display / Hero | `24–48px` | `700` | Promotional banners |
| H1 (Page Title) | `20px` (`1.43rem`) | `700` | Main platform/category title |
| H2 (Section Header) | `18px` (`1.29rem`) | `600` | *Popular categories*, *Trending now* |
| H3 (Subheading) | `16px` (`1.14rem`) | `500–600` | Sub-sections, card groups |
| Body / Product Title / Price | `14px` (`1rem`) | `400–700` | Product names, `₹` selling price, delivery ETA |
| Small | `12px` (`0.86rem`) | `400–600` | Pack sizes, review counts, strikethrough MRP, placeholders |
| Extra-Small | `11px` (`0.79rem`) | `400–600` | Badges (`SAFE`, `Ad`, `Bestseller`), `% off`, unit price pills, `See all` |

**Button Casing:**
- **Uppercase:** `ADD`, top nav tabs (`MEDICINES`, `LAB TESTS`, `DOCTORS`, `CANCER CARE`)
- **Sentence case:** `See all`, `Sort`, `All filters`, `Add to cart`, `Sign Up`

---

## 2. Color System & Semantic Tokens

| Role | Color | Usage |
| :--- | :--- | :--- |
| Primary Surface | `#ffffff` | Page background, cards, modals |
| Input / Subtle Surface | `#f1f4f6` / `#f8f8f8` | Search bar, location input, table rows |
| Primary Accent (1mg) | `#ff6f61` (coral red) | Active tabs, `ADD` text, `See all`, links, active sort ring |
| Success / Discount / Rating | `#208376` (teal-green) | `% off` labels, 5-star ratings, rating score |
| Generic Alt Highlight | Soft mint (`#e6f7ef`) | `"32% CHEAPER"` substitute comparison card |
| Unit Price Pill | Pale ice-blue | `"₹1.4 per tablet"` micro-pill |
| Bestseller Badge | Pale warm peach | `"Bestseller +"` top-left tag |
| Safety Shield Badge | Soft cream/amber | `"SAFE"` lab test badge |
| Sponsored Tag | Muted medium grey | `"Ad"` marker |
| Error / Caution | `#e51f47` / `#d5410b` | Alerts and status cues |
| Text Hierarchy | `#181a1f` / `#414752` / `#4e5665` / `#626a7a` | Primary → Secondary → Neutral → Tertiary |
| Hairline Border | `#dbdbdb` | `1px` dividers & card outlines |

---

## 3. Header, Navigation & Entry Controls

- **Top Bar:** Hamburger menu (left), centered brand mark, outline shopping cart icon (right).
- **Hamburger Drawer (`~82%` width):**
  - Top greeting (`Hi Guest`) + outlined `Sign Up` button
  - Quick links: *Order Medicines*, *Book Lab Tests*, *Consult Doctor*, *Ayurveda Articles*, *Hindi Articles*, *Contact Us*, *Need Help?*, Policies, *Login*
- **Top Service Tabs (4 horizontal tabs):** `MEDICINES` | `LAB TESTS` | `DOCTORS` | `CANCER CARE`
- **Location Bar:** Full-width light-grey box — pin icon (left), bold city name (center), GPS crosshair (right)
- **Search Bar:** Full-width light-grey box — `"Search for Medicines and Health Products"` + search icon (right)
- **Bottom Area:** No standard bottom tab bar on web; instead uses a sticky **`Order Medicines on Call`** callback bar (`+91` phone input + toll-free hotline)
  - *Note:* 1mg's mobile web bundle retains some desktop-width grids on `390×844` (causing horizontal overflow in search filters and tiny category tiles), which native apps and **Osudh24** should avoid.

---

## 4. Home Screen Section Order (Top to Bottom)

1. Header + 4 Service Tabs + Location Bar + Search Bar
2. Auto-scrolling Hero Banner Carousel (13 promo slides, dots/pause/chevrons) + regulatory QR card
3. Platform H1 Heading
4. Membership / Care Plan Promo Strip (`₹165 for 3 months` + `Know More`)
5. **Popular categories** (24 tiles)
6. **Shop by health concerns** (9 tiles)
7. **Full body health checkups** (6 lab package cards)
8. **Featured brands** (9 brand tiles)
9. **Personal care** (9 category tiles)
10. **Pathology Tests | Up to 70% off** (8 lab test cards)
11. **Trending now** (15 product cards)
12. **Skin care products** (17 product cards)
13. **Supplement of the week** (e.g., Collagen, 12 cards)
14. **Radiology Tests | Up to 60% off** (9 test cards)
15. **Explore something new** (12 cards)
16. **In the spotlight** (multiple curated 12-card carousels)
17. **Ayurveda top brands** (9 brand tiles)
18. **Deals of the day** (14 cards)
19. Targeted collections (*Skincare Picks*, *Pain Relief Essentials*, *Healthy Hair*)
20. **Health Checkups** (4 packages)
21. Brand top sellers (e.g., *Uv Doux*, 10 cards)
22. **Ayurveda** herbs & educational articles (12 cards)
23. Inline **"Order Medicines on Call"** callback box
24. **Footer:** Scale metrics (`260m+ Visitors`, `31m+ Orders`, `1800+ Cities`), links, Trust Pillars (*Reliable / Secure / Affordable*), LegitScript & ISO/IEC 27001:2022 badges, expandable SEO info, payment icons.

---

## 5. Complete Medicine & Wellness Category Taxonomy

### Top-Level Services
- `MEDICINES` · `LAB TESTS` · `DOCTORS` · `CANCER CARE`

### Popular Categories (24)
- Pollution Essentials · Vitamins & Nutrition · Homeopathy · Fitness & Health
- Medical Devices · Sexual Wellness · Ayurveda · Pet Care
- Food & Beverages · Skin Care · Men Care · Women Care
- Elderly Care · Pain Relief · Supports & Braces · Gut Care
- Diabetes · Hair Care · Heart Care · Cold / Cough / Fever
- First Aid · Mind Care · Baby Care · Respiratory Care

### Shop by Health Concerns (9)
- Diabetes · Heart Care · Stomach Care · Liver Care
- Bone, Joint & Muscle Care · Kidney Care · Derma Care · Respiratory Care · Eye Care

### Personal Care (9)
- Skin Care · Hair Care · Sexual Wellness · Oral Care
- Elderly Care · Baby Care · Women Care · Men Grooming · Pet Care

### Featured Brands Benchmark (9)
- CIR · Mamaearth · The Derma Co · Goodcare · Protinex · Cetaphil · Moov · In-house Healthcare · Tejasya

---

## 6. Product Card, Lab Card & Iconography Anatomy

### Homepage Carousel Card (`180×314px`, ~`0.57` ratio)
- White background, `~8px` radius, `1px solid #dbdbdb`, flat elevation
- Order: Studio product photo → 2-line bold title → grey pack size → 5 filled teal stars + rating + `(count)` → bold delivery ETA (`Get by 11pm, Today`) → bold `₹` price + strikethrough MRP + `% off`

### Category Listing Card (`~334px` tall)
- Same anatomy + optional warm peach **`Bestseller +`** badge (top-left) + full-width **`44px` tall rounded `ADD` button** with subtle shadow and accent text

### Search Result & Generic Substitute Pattern
- Sponsored **`Ad`** grey tag
- Horizontal **Generic drugs (salts)** cards above product grid
- **High-trust mint-green substitute comparison card:** `"Generic alternative available with 32% savings!"` · `"32% CHEAPER ↓"` · `"Contains same composition"` · ice-blue unit price pill (`₹1.4 per tablet`)

### Lab & Radiology Test Card
- Wide white rounded card: Test name → `"Contains N tests"` → `1px` divider → Lab logo + cream **`SAFE`** shield badge → Price / MRP / `% off`

### Iconography & Visual Style
- **Navigation/Inputs:** Thin-stroke crisp outline icons (menu, cart, map pin, GPS crosshair, search, `Sort ⇅`, `All filters` sliders)
- **Trust Pillars:** Soft pastel/gradient filled vector icons (Reliable, Secure, Affordable)
- **Photography:** Clean studio packshots on pure white backgrounds; lifestyle doctor/product composites on pastel/gradient banners
- **Elevation:** Flat `1px` hairline cards for density; drop shadows reserved strictly for floating dropdowns, modals, `ADD` buttons, carousel chevrons, and sticky bars

---

## 7. Search & Category Filter Patterns

- **Category Header:** Breadcrumb → Title → Two rounded pill controls (`Sort ⇅` and `All filters`)
- **Sort Dropdown (6 options):** *Relevance*, *Popularity*, *Average customer rating*, *Price: low to high*, *Price: high to low*, *Discount*
- **All Filters Modal:** Split-pane overlay with category tabs (Brand, Product form, Prescription required, Uses, Age, Country of origin), searchable checkboxes, `Clear all`, and `Apply`

---

## 8. Recommendations to Apply to **Osudh24**

| Adopt from 1mg | Upgrade / Keep Unique for Osudh24 |
| :--- | :--- |
| **`Poppins` + `Figtree`** font pairing and `14px` / `12px` / `11px` crisp type hierarchy | Keep **Osudh24's `#2255a6` Royal Blue & `#0f8d45` Care Green** (no coral red) |
| Rich **24 Popular Categories** + **9 Health Concerns** (*Heart/BP, Diabetes, Stomach, Liver, Bone/Joint, Kidney, Derma, Respiratory, Eye*) | Keep **Prescription Upload** prominently at the top of Home (1mg hides it on mobile web) |
| **Generic Alternative Comparison Card** (mint highlight, `% cheaper`, *same composition*, unit price pill `₹/tablet`) | Keep **Doorstep BP & Vitals Checkup** booking + BP Trend Log directly in the Home & dedicated tab |
| **Rating stars + delivery ETA (`Get by 11pm, Today`) + `Bestseller +` + `SAFE` lab shield** | Keep a true **5-tab mobile bottom navigation bar** & responsive mobile-first `All filters` sheet (no desktop sidebar collision) |
| **Order Medicines on Call** callback option & **Trust Pillars** (*Reliable · Secure · Affordable*) | Keep **Osudh24 Care+** membership strip & clean white studio product cards |
