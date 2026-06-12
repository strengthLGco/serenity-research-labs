# Serenity Label + Packaging System

Status: V3 design direction active. V1 print-ready vial labels remain archived; new supplier-facing direction uses a 40×20mm vial label assumption plus abstract watercolor outer carton, no QR/COA packaging, and social/contact back-panel copy.

## Existing assets
- Vial label generator: `labels/generate_labels.py`
- Label preview: `labels/preview.html`
- Output format: SVG vector labels
- V1 trim size: 70mm × 25mm
- V2 active label assumption: **40mm × 20mm** rounded rectangle; final safe area depends on supplier/printer confirmation
- V2 concept label SVGs: `labels_v2_40x20/`
- V2 presentation assets: `docs/packaging-concepts/`
- Current style: abstract blue watercolor outer carton + reversed Serenity-blue vial label with white Inter/Helvetica-style typography

## Compliance baseline
Use research-only language everywhere:
- `FOR RESEARCH USE ONLY — NOT FOR HUMAN CONSUMPTION`
- Include MFG/EXP placeholder
- Include storage instruction: `Store at 2–8°C` unless supplier-specific storage differs
- Include website/social/contact: `serenityresearchlabs.com`, Instagram/TikTok `@serenityresearchlabs`, and `support@serenityresearchlabs.com` where carton space allows
- Avoid dose, treatment, cure, prevention, therapy, patient, or human-use claims

## Current vial label content
- Brand: SERENITY RESEARCH LABS
- Product name
- Amount / purity / form
- Research-use disclaimer
- Lot placeholder
- Storage instruction
- Website

## Packaging direction
Visual lane: premium clinical/lab luxury, not supplement/gym-bro.

V2 direction:
- Outer carton: abstract watercolor / blue ink-in-water artwork with white negative space.
- Vial label: Serenity blue background, white clinical typography.
- Text should be deterministic/vector, not generated directly by image AI.
- AI-generated backgrounds are acceptable for texture/art only.

### Front panel
- Serenity Research Labs logo/wordmark
- Product name
- Net quantity / size
- `For Research Use Only` badge
- Abstract watercolor blue/white artwork or white clinical text panel

### Side panel
- Storage instructions
- Lot / batch / MFG / EXP placeholders
- Lot / batch / MFG / EXP placeholders if supplier/printer requires them

### Back panel
- Short Serenity Research Labs brand bio
- Research-use disclaimer
- Company/domain/support contact
- Instagram and TikTok handle/link text
- No QR/COA language on first-run packaging
- No human-consumption language

## First SKUs to package
Use current active/core products first:
- BPC-157 5mg
- TB-500 5mg
- CJC-1295 / Ipamorelin 5mg
- GHK-Cu 50mg
- Melanotan II 10mg
- IGF-1 LR3 1mg
- Retatrutide 5mg
- G-LOW compound set — 70mg total
- Bacteriostatic Water 3mL

Upcoming / quote-ahead catalog can be added as Out of Stock / Notify Me until inventory and exact sizes are locked: Tirzepatide, NAD+, PT-141, Semaglutide, AOD-9604, Tesamorelin, MOTS-c, Epitalon, DSIP, Selank, Semax, KPV, LL-37, and Thymosin Alpha-1. Josh mentioned “Terazepatide”; standardized spelling is Tirzepatide unless corrected.

## Supplier-ready checklist
Before ordering labels/boxes:
- [ ] Confirm exact vial size and label printable area
- [ ] Confirm box dieline dimensions from supplier/printer
- [ ] Confirm product list and amounts
- [ ] Confirm storage requirements per supplier
- [ ] Confirm exact brand bio/social text before print
- [ ] Export print PDFs from SVG/source files
- [ ] Proof one physical label before bulk order

## Packaging concept pack
- Prepared: `docs/label-packaging-concept-pack-2026-05-01.md`
- Status: 3 concept lanes + image-gen prompt templates + supplier/printer questions are ready.
- No image-generation credits spent and no supplier/printer order placed.

## Packaging production brief
- Prepared: `docs/packaging-production-brief-2026-05-03.md`
- Status: supplier/printer quote checklist, SKU list, materials, vendor questions, V2 40×20mm direction, and Josh-ready outreach message are ready.
- Decision rule: gather quotes now; spend only after processor approval, vial dimensions, material/dieline confirmation, and compliance review.

## V2 concept assets
- Abstract background generated with FAL and saved locally: `docs/packaging-concepts/fal/abstract-watercolor-blue-01.jpg`
- Label concept sheet: `docs/packaging-concepts/serenity-label-sheet-40x20-v1.png`
- Outer carton schematic: `docs/packaging-concepts/outer-carton-schematic-v1.png`
- Supplier schematic markdown: `docs/packaging-concepts/supplier-packaging-schematic-2026-05-03.md`

## Open design tasks
- [ ] Add quote-ahead upcoming SKUs as out-of-stock/notify-me cards once final product naming and placeholder strengths are approved.
- [ ] Create box dieline once printer/supplier gives dimensions.
- [x] Create 2–3 packaging concepts before image-gen credit spend.
- [x] Create first-pass FAL abstract background and V2 label/carton schematic.


## Notify-me inventory lane
Upcoming products should be visible on the website as Out of Stock / Coming Soon with a Notify Me CTA. Capture email and optional SMS consent per product. Do not send SMS availability reminders until compliant SMS infrastructure is active with consent logs, STOP language, and A2P/10DLC readiness.
