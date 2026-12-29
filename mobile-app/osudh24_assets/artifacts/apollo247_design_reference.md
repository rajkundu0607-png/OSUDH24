# Apollo 24|7 Mobile Design Reference (Anti-Congestion Benchmark)

Inspected `https://www.apollo247.com` and `https://www.apollopharmacy.in` at `390×844` on 2026-12-26 (no login wall or bot check).

## Core Principle: Calm, Airy, Uncongested
- **Pure white `#FFFFFF` canvas** throughout (no heavy gray page soup, no stacked drop shadows).
- **Hairline `1px solid #E6EBF2` borders** and **generous `16px` horizontal margins** + **`24px–28px` vertical section breathing room**.
- **Soft pastel surface fills** (`#E8F6EC` mint, `#FDF4D7` butter, `#FBEBF2` blush, `#FCECE4` peach, `#EFEBFD` lavender, `#F4F6F9` soft grey) ONLY on top-level quick-service tiles and icon containers.
- **Strict text discipline:** Max 1–2 lines per card title, dot-separated metadata (`7 YRS • MBBS`), max 1 pill badge per card so nothing feels crowded.
- **Corner radius:** `12px–16px` cards/tiles/inputs, `10px` buttons, `999px` chips & status pills, `50%` circular category/condition icons.

## Adapted Osudh24 Brand Mapping (Apollo Structure + Osudh24 Colors)
- **Primary Action / Trust Blue:** `#2255a6` (deep `#133163`, soft `#eef4fc`) — replaces Apollo ocean teal.
- **Brand Growth / Discount Green:** `#0f8d45` (soft `#e8f6ec`) — replaces Apollo mint-teal & rating green.
- **Warm Accent:** `#ea580c` (sparingly for subtle guarantee/offer pills) & `#6d28d9` (doctor credentials line `12 YRS • MD`).
- **Neutral Scale:** `#111827` headings/prices, `#4b5563` secondary copy, `#6b7280` muted meta, `#e6ebf2` hairline dividers, `#f4f6f9` soft icon/image stage.

## Section Rhythm (Home Screen — Airy, Fewer & Calmer Sections)
1. **Minimal Sticky White Header (`56px`)**: Menu drawer trigger, crisp Osudh24 logo, compact delivery address pill (`Salt Lake ▼`), Cart icon with badge.
2. **Clean Rounded Search Bar**: Single full-width rounded input (`Search medicines, doctors, BP tests...`).
3. **4 Pastel Quick-Service Tiles (2×2 or 4-col calm row)**:
   - `Buy Medicines` (`2-HR DELIVERY` — soft mint `#e8f6ec`)
   - `Upload Rx` (`GET 20% OFF` — soft blue `#eef4fc`)
   - `Doctor Consult` (`BOOK NOW` — soft butter `#fdf4d7`)
   - `BP & Lab Tests` (`AT HOME` — soft blush `#fbebf2`)
4. **Clean Prescription Upload Strip** (compact, calm mint/blue surface, single clear `Upload Rx` CTA — zero dashed visual noise).
5. **Single Promotional Hero Banner Carousel** (generous rounding, concise 2-line message, slim pill dots).
6. **Browse by Category (4×2 airy grid)** with soft `#f4f6f9` rounded-2xl icon tiles & short 1–2 word labels (expandable).
7. **Top Booked BP & Lab Checkups (Horizontal Carousel)**: Clean white hairline cards (`Test Name`, `30 Tests`, bold price + green `% off` + solid `#2255a6` `Add` button).
8. **Popular Medicines & Wellness (Horizontal Carousel)**: Clean `1px` hairline cards, calm `#f4f6f9` image stage, tiny green `★ 4.8` pill, crisp 2-line title, price + outlined `#2255a6` `Add` button.
9. **Featured Doctors (Clean Stacked List Preview)**: Soft-blue `ON TIME` pill, rounded headshot, purple uppercase `EXP • DEGREE`, full-width outlined `#2255a6` `Online Consult · ₹399` button.
10. **Calm 3-Column Trust Row** (circular double-ring outline icons: `Secure Payment`, `100% Genuine`, `Licensed Pharmacy`).
11. **Compact Footer + Clean Floating/Sticky Assistance Link** (Order on Call / Pharmacist Help).

## Subpage Patterns (Apollo Clean Standard)
- **Doctors:** Horizontal pill filters (`All`, `Cardiology`, `Physician`, etc.) + 1-column airy stacked rows separated by `1px` dividers, purple uppercase credentials, centered fee, full-width outlined `Online Consult` button with availability subtext.
- **BP & Lab Checkups:** Segmented toggle (`Home Checkups | BP Log`), 1-column rows with `64×64` bordered icon tile, test count, single cream `6-Hr Report` pill, bold price + green `% off` + solid `#2255a6` `Add` / `Book` button.
- **Pharmacy / Shop:** Clean header + search + minimal horizontal category pills + sort/filter row + airy **2-column product grid** (`#f4f6f9` rounded image box, optional single green rating pill, bottom-right clean outlined `Add` / `− qty +` stepper, 2-line title, price + discount).
- **Bottom Navigation Bar (`60px`):** Pure white, subtle `1px` top border, crisp outline icons, clean active `#2255a6` dot/tint indicator (5 calm tabs: `Home`, `Medicines`, `Doctors`, `BP & Labs`, `Orders`).
