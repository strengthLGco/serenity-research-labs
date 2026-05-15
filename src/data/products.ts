import type { Product } from '@/types'

export const products: Product[] = [
  {
    id: 'bpc-157-5mg',
    slug: 'bpc-157-5mg',
    name: 'BPC-157 5mg',
    price: 44.99,
    category: 'Recovery',
    purity: '99%+',
    initials: 'BPC',
    sku: 'SRL-BPC-157-001',
    image: '/images/products/generated-exact/bpc-157-5mg.svg',
    hoverImage: '/images/products/generated-exact/bpc-157-5mg-hover.svg',
    vialLabel: '/assets/labels/vial/bpc-157-5mg.svg',
    packageLabel40x20: '/assets/labels/40x20/bpc-157-5mg.svg',
    gradient: 'from-blue-500 to-blue-700',
    shortDescription: 'Body Protection Compound. Research peptide studied for its role in tissue repair and recovery mechanisms.',
    description: `BPC-157 (Body Protection Compound-157) is a synthetic pentadecapeptide derived from a protective protein found in the stomach. With 15 amino acids, it has been the subject of extensive preclinical research examining its potential role in wound healing, tendon and ligament repair, and gastroprotective mechanisms.

Research studies have explored its interaction with growth hormone receptor expression, nitric oxide synthesis, and angiogenesis pathways. In vitro and in vivo models suggest it may modulate inflammatory cascades and promote fibroblast migration to sites of tissue damage.

This compound is supplied in lyophilized powder form for research applications only. Not for human consumption.`,
    specifications: {
      'Molecular Formula': 'C₆₂H₉₈N₁₆O₂₂',
      'Molecular Weight': '1419.5 g/mol',
      'Sequence': 'Gly-Glu-Pro-Pro-Pro-Gly-Lys-Pro-Ala-Asp-Asp-Ala-Gly-Leu-Val',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': 'Lyophilized powder, 5mg/vial',
      'CAS Number': '137525-51-0',
    },
  },
  {
    id: 'tb-500-5mg',
    slug: 'tb-500-5mg',
    name: 'TB-500 5mg',
    price: 49.99,
    category: 'Recovery',
    purity: '99%+',
    initials: 'TB',
    sku: 'SRL-TB-500-002',
    image: '/images/products/generated-exact/tb-500-5mg.svg',
    hoverImage: '/images/products/generated-exact/tb-500-5mg-hover.svg',
    vialLabel: '/assets/labels/vial/tb-500-5mg.svg',
    packageLabel40x20: '/assets/labels/40x20/tb-500-5mg.svg',
    gradient: 'from-indigo-500 to-indigo-700',
    shortDescription: 'Synthetic version of Thymosin Beta-4. Studied for its role in cellular migration and tissue repair signaling.',
    description: `TB-500 is a synthetic peptide fragment derived from Thymosin Beta-4, a naturally occurring 43 amino acid protein. Research has focused on its role in actin binding, cell migration, and angiogenesis — processes fundamental to tissue repair and regeneration.

Preclinical studies have investigated TB-500's potential to promote wound healing, reduce inflammation, and support recovery from musculoskeletal injuries. The peptide appears to work by upregulating cell-building proteins and promoting formation of new blood vessels in damaged tissue.

Available as a lyophilized powder for research use. Not intended for human use or therapeutic applications.`,
    specifications: {
      'Molecular Formula': 'C₂₁₂H₃₅₀N₅₆O₇₈S',
      'Molecular Weight': '4963.5 g/mol',
      'Sequence': 'LKKTETQ (Tβ4 fragment 17-23)',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': 'Lyophilized powder, 5mg/vial',
    },
  },
  {
    id: 'bpc-157-tb-500-stack',
    slug: 'bpc-157-tb-500-stack',
    name: 'BPC-157 / TB-500',
    price: 84.99,
    category: 'Stacks',
    purity: '99%+',
    initials: 'B+T',
    sku: 'SRL-BPC-157-TB-500-STA-003',
    image: '/images/products/real-vials/bpc-157-tb-500-stack.webp',
    vialLabel: '/assets/labels/vial/bpc-157-tb-500-stack.svg',
    packageLabel40x20: '/assets/labels/40x20/bpc-157-tb-500-stack.svg',
    gradient: 'from-blue-600 to-indigo-700',
    shortDescription: 'Lyophilized blend studied for complementary recovery and tissue-repair research pathways.',
    description: `The BPC-157 + TB-500 Research Stack provides both compounds for comparative and combinatorial preclinical studies. Researchers examining tissue repair mechanisms have noted that these peptides appear to operate through distinct but potentially synergistic pathways.

BPC-157 has been associated with local gastroprotective and wound-healing effects, while TB-500's actin-binding properties suggest a more systemic reach. This combination allows for experimental designs exploring cross-pathway interactions in in vitro and animal model settings.

Each vial is individually assayed and certified. Both compounds are provided as lyophilized powders at 99%+ purity. For research use only.`,
    specifications: {
      'Contents': '(5+5)mg · Lyophilized Blend',
      'Purity (each)': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': 'Lyophilized Blend',
    },
  },
  {
    id: 'ghk-cu-50mg',
    slug: 'ghk-cu-50mg',
    name: 'GHK-Cu 50mg',
    price: 39.99,
    category: 'Appearance',
    purity: '99%+',
    initials: 'GHK',
    sku: 'SRL-GHK-CU-004',
    image: '/images/products/real-vials/ghk-cu-50mg.webp',
    vialLabel: '/assets/labels/vial/ghk-cu-50mg.svg',
    packageLabel40x20: '/assets/labels/40x20/ghk-cu-50mg.svg',
    gradient: 'from-amber-500 to-orange-600',
    shortDescription: 'Copper tripeptide studied for skin biology, collagen synthesis signaling, and antioxidant mechanisms.',
    description: `GHK-Cu (Glycyl-L-Histidyl-L-Lysine:Copper) is a naturally occurring copper peptide complex first isolated from human plasma. Over decades of research, it has been studied for its potential roles in wound healing, anti-inflammatory activity, and skin biology.

Research suggests GHK-Cu may stimulate collagen, dermatan sulfate, and chondroitin sulfate synthesis in fibroblasts. Studies have also examined its potential as an antioxidant and its interaction with DNA repair mechanisms.

Supplied at 50mg per vial as blue-green lyophilized powder, suitable for laboratory research applications. Not for human or veterinary use.`,
    specifications: {
      'Molecular Formula': 'C₁₄H₂₄CuN₆O₄',
      'Molecular Weight': '403.9 g/mol',
      'Appearance': 'Blue-green lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': 'Lyophilized powder, 50mg/vial',
      'CAS Number': '89030-95-5',
    },
  },
  {
    id: 'the-glow-stack',
    slug: 'the-glow-stack',
    name: 'The Glow Stack',
    price: 69.99,
    category: 'Stacks',
    purity: '99%+',
    initials: 'GS',
    sku: 'SRL-THE-GLOW-STACK-005',
    image: '/images/products/real-vials/the-glow-stack.webp',
    vialLabel: '/assets/labels/vial/the-glow-stack.svg',
    packageLabel40x20: '/assets/labels/40x20/the-glow-stack.svg',
    gradient: 'from-amber-400 to-pink-500',
    shortDescription: 'GHK-Cu + MT-2 appearance research bundle. Complementary peptides studied for skin and pigmentation biology.',
    description: `The Glow Stack combines GHK-Cu (50mg) and MT-2 (10mg) for research programs examining appearance-related biological pathways. These compounds represent two distinct but potentially complementary areas of skin biology research.

GHK-Cu has been extensively studied in the context of collagen synthesis, wound healing, and antioxidant defense mechanisms in skin tissue. MT-2 (Melanotan II) has been researched for its interaction with melanocortin receptors and effects on melanogenesis.

Both compounds are provided at verified 99%+ purity with full COAs. For research use only — not for cosmetic, therapeutic, or human use.`,
    specifications: {
      'Contents': 'GHK-Cu 50mg + MT-2 10mg',
      'Purity (each)': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': '2 × lyophilized powder vials',
    },
  },
  {
    id: 'cjc-1295-ipamorelin-5mg',
    slug: 'cjc-1295-ipamorelin-5mg',
    name: 'CJC-1295 / Ipamorelin 20mg',
    price: 54.99,
    category: 'Growth',
    purity: '99%+',
    initials: 'CJC',
    sku: 'SRL-CJC-1295-IPAMORELI-006',
    image: '/images/products/real-vials/cjc-1295-ipamorelin-5mg.webp',
    vialLabel: '/assets/labels/vial/cjc-1295-ipamorelin-5mg.svg',
    packageLabel40x20: '/assets/labels/40x20/cjc-1295-ipamorelin-5mg.svg',
    gradient: 'from-emerald-500 to-teal-700',
    shortDescription: 'GHRH analogue and selective GHSR agonist. Studied for growth hormone secretion dynamics in research models.',
    description: `This research vial contains a combination of CJC-1295 (a GHRH analogue) and Ipamorelin (a selective GHSR agonist), two peptides frequently paired in growth hormone axis research due to their complementary mechanisms of action.

CJC-1295 is a modified GRF(1-29) analogue with increased half-life via substitution of four amino acids. Ipamorelin is a pentapeptide that selectively stimulates growth hormone release with minimal impact on cortisol or prolactin — making it a useful tool for clean GH secretion studies.

Supplied as a lyophilized blend. For research applications only. Not for clinical, therapeutic, or human use.`,
    specifications: {
      'Contents': '20mg · Lyophilized Blend',
      'CJC-1295 MW': '3367.9 g/mol',
      'Ipamorelin MW': '711.9 g/mol',
      'Purity (each)': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': '20mg · Lyophilized Blend',
    },
  },
  {
    id: 'mt-2-10mg',
    slug: 'mt-2-10mg',
    name: 'Melanotan II 10mg',
    price: 34.99,
    category: 'Appearance',
    purity: '99%+',
    initials: 'MT2',
    sku: 'SRL-MT-2-007',
    image: '/images/products/real-vials/mt-2-10mg.webp',
    vialLabel: '/assets/labels/vial/mt-2-10mg.svg',
    packageLabel40x20: '/assets/labels/40x20/mt-2-10mg.svg',
    gradient: 'from-rose-500 to-pink-700',
    shortDescription: 'Melanotan II — synthetic melanocortin receptor agonist studied for pigmentation and appetite regulation research.',
    description: `Melanotan II (MT-2) is a synthetic analogue of alpha-melanocyte-stimulating hormone (α-MSH). Research has examined its interactions with melanocortin receptors (MC1R through MC5R), which mediate a wide range of physiological processes including pigmentation, energy homeostasis, and immune function.

Studies using MT-2 in preclinical models have explored mechanisms of melanogenesis, as well as central effects on appetite and metabolic rate via hypothalamic melanocortin signaling. Its receptor binding profile differs from natural α-MSH, providing a useful pharmacological probe in receptor selectivity studies.

Supplied at 10mg per vial as lyophilized powder. For research use only.`,
    specifications: {
      'Molecular Formula': 'C₅₀H₆₉N₁₅O₉',
      'Molecular Weight': '1024.2 g/mol',
      'Sequence': 'Ac-Nle⁴-cyclo[Asp⁵,D-Phe⁷,Lys¹⁰]-α-MSH(4-10)-NH₂',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': 'Lyophilized powder, 10mg/vial',
      'CAS Number': '121062-08-6',
    },
  },
  {
    id: 'igf-1-lr3-1mg',
    slug: 'igf-1-lr3-1mg',
    name: 'IGF-1 LR3 1mg',
    price: 59.99,
    category: 'Growth',
    purity: '99%+',
    initials: 'IGF',
    sku: 'SRL-IGF-1-LR3-1MG-008',
    image: '/images/products/generated-exact/igf-1-lr3-1mg.svg',
    hoverImage: '/images/products/generated-exact/igf-1-lr3-1mg-hover.svg',
    vialLabel: '/assets/labels/vial/igf-1-lr3-1mg.svg',
    packageLabel40x20: '/assets/labels/40x20/igf-1-lr3-1mg.svg',
    gradient: 'from-teal-500 to-cyan-700',
    shortDescription: 'Long arginine IGF-1 analogue with extended half-life. Studied for insulin-like growth factor receptor binding research.',
    description: `IGF-1 LR3 (Long R³ IGF-1) is a recombinant analogue of insulin-like growth factor-1 (IGF-1) engineered with an extended N-terminal sequence containing an Arg³ substitution. This modification significantly reduces binding to IGF binding proteins (IGFBPs), resulting in a longer effective half-life compared to native IGF-1.

Research using IGF-1 LR3 has examined downstream signaling through the IGF-1 receptor (IGF-1R), including PI3K/Akt/mTOR and MAPK pathways involved in cell proliferation, differentiation, and survival. Its reduced IGFBP binding makes it particularly useful for controlled in vitro experiments.

Supplied as 1mg lyophilized powder. For research use only.`,
    specifications: {
      'Molecular Formula': 'C₄₀₀H₆₂₅N₁₁₁O₁₁₅S₉',
      'Molecular Weight': '9200.5 g/mol',
      'Sequence': '83 amino acid analogue of IGF-1',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-80°C recommended, -20°C acceptable',
      'Form': 'Lyophilized powder, 1mg/vial',
    },
  },
  {
    id: 'nad-plus-500mg',
    slug: 'nad-plus-500mg',
    name: 'NAD+ 500mg',
    price: 79.99,
    category: 'Growth',
    purity: '99%+',
    initials: 'NAD',
    sku: 'SRL-NAD-PLUS-500MG-009',
    image: '/images/products/real-vials/nad-plus-500mg.webp',
    vialLabel: '/assets/labels/vial/nad-plus-500mg.svg',
    packageLabel40x20: '/assets/labels/40x20/nad-plus-500mg.svg',
    gradient: 'from-sky-500 to-blue-700',
    shortDescription: 'Nicotinamide adenine dinucleotide research compound studied in cellular metabolism, redox biology, and mitochondrial signaling models.',
    description: `NAD+ (nicotinamide adenine dinucleotide) is a central coenzyme used in laboratory research on cellular energy metabolism, redox reactions, DNA repair signaling, and mitochondrial biology.

Research applications commonly examine NAD+-dependent enzymes such as sirtuins and PARPs, along with broader questions around metabolic stress response and cellular repair pathways in controlled experimental systems.

Supplied at 500mg per vial as lyophilized powder. For research use only — not for human or animal use.`,
    specifications: {
      'Molecular Formula': 'C₂₁H₂₇N₇O₁₄P₂',
      'Molecular Weight': '663.4 g/mol',
      'Appearance': 'White to off-white lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light and moisture',
      'Form': 'Lyophilized powder, 500mg/vial',
      'CAS Number': '53-84-9',
    },
  },
  {
    id: 'semaglutide-5mg',
    slug: 'semaglutide-5mg',
    name: 'Semaglutide 10mg',
    price: 89.99,
    category: 'Weight Management',
    purity: '99%+',
    initials: 'SEM',
    sku: 'SRL-SEMAGLUTIDE-10MG-010',
    image: '/images/products/real-vials/semaglutide-5mg.webp',
    vialLabel: '/assets/labels/vial/semaglutide-5mg.svg',
    packageLabel40x20: '/assets/labels/40x20/semaglutide-5mg.svg',
    gradient: 'from-purple-500 to-fuchsia-700',
    shortDescription: 'GLP-1 receptor agonist research peptide used for incretin signaling, metabolic pathway, and receptor-activation studies.',
    description: `Semaglutide is a GLP-1 receptor agonist research peptide used in laboratory models examining incretin signaling, receptor activation, glucose regulation pathways, gastric signaling, and metabolic biology.

Its modified peptide structure and albumin-binding design make it useful for research questions around GLP-1 receptor pharmacology and pathway duration under controlled experimental conditions.

Supplied at 10mg per vial as lyophilized powder. For research use only — not for human therapeutic use.`,
    specifications: {
      'Molecular Formula': 'C₁₈₇H₂₉₁N₄₅O₅₉',
      'Molecular Weight': '4113.6 g/mol',
      'Receptor Target': 'GLP-1R',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': '10mg · Lyophilized Powder',
      'CAS Number': '910463-68-2',
    },
  },
  {
    id: 'tirzepatide-5mg',
    slug: 'tirzepatide-5mg',
    name: 'Tirzepatide 10mg',
    price: 99.99,
    category: 'Weight Management',
    purity: '99%+',
    initials: 'TIR',
    sku: 'SRL-TIRZEPATIDE-10MG-011',
    image: '/images/products/real-vials/tirzepatide-5mg.webp',
    vialLabel: '/assets/labels/vial/tirzepatide-5mg.svg',
    packageLabel40x20: '/assets/labels/40x20/tirzepatide-5mg.svg',
    gradient: 'from-violet-500 to-indigo-700',
    shortDescription: 'Dual GIP/GLP-1 receptor agonist research peptide for incretin pathway and metabolic signaling studies.',
    description: `Tirzepatide is a dual GIP and GLP-1 receptor agonist research peptide used to study incretin receptor biology, receptor co-activation, and metabolic signaling pathways in controlled models.

Research programs use compounds in this class to compare GLP-1-only signaling against dual GIP/GLP-1 pathway activation and to investigate downstream cellular and metabolic responses.

Supplied at 10mg per vial as lyophilized powder. For research use only — not for human therapeutic use.`,
    specifications: {
      'Molecular Formula': 'C₂₂₅H₃₄₈N₄₈O₆₈',
      'Molecular Weight': '4813.5 g/mol',
      'Receptor Targets': 'GIPR, GLP-1R',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': '10mg · Lyophilized Powder',
      'CAS Number': '2023788-19-2',
    },
  },
  {
    id: 'retatrutide-5mg',
    slug: 'retatrutide-5mg',
    name: 'Retatrutide 5mg',
    price: 94.99,
    category: 'Weight Management',
    purity: '99%+',
    initials: 'RET',
    sku: 'SRL-RETATRUTIDE-009',
    image: '/images/products/real-vials/retatrutide-5mg.webp',
    vialLabel: '/assets/labels/vial/retatrutide-5mg.svg',
    packageLabel40x20: '/assets/labels/40x20/retatrutide-5mg.svg',
    gradient: 'from-violet-500 to-purple-700',
    shortDescription: 'Triple agonist peptide (GIP/GLP-1/glucagon receptors). Research compound for metabolic pathway studies.',
    description: `Retatrutide (LY3437943) is a triple agonist research peptide designed to activate glucagon-like peptide-1 (GLP-1), glucose-dependent insulinotropic polypeptide (GIP), and glucagon receptors simultaneously. This multi-receptor approach makes it a valuable research tool for studying the intersection of incretin signaling and glucagon biology in metabolic processes.

Preclinical and early clinical research has examined Retatrutide's effects on body weight, glucose homeostasis, hepatic fat content, and energy expenditure. Its polyagonist mechanism allows researchers to probe the additive or synergistic contributions of each receptor pathway to metabolic outcomes.

Supplied at 5mg per vial as lyophilized powder. For research use only — not for human therapeutic use.`,
    specifications: {
      'Molecular Weight': '~4800 g/mol',
      'Receptor Targets': 'GLP-1R, GIPR, GcgR',
      'Appearance': 'White lyophilized powder',
      'Purity': '99%+ by HPLC',
      'Storage': '-20°C, away from light',
      'Form': 'Lyophilized powder, 5mg/vial',
    },
  },
  {
    id: 'bacteriostatic-water-30ml',
    slug: 'bacteriostatic-water-30ml',
    name: 'Bacteriostatic Water 30ml',
    price: 9.99,
    category: 'Accessories',
    purity: 'USP Grade',
    initials: 'BW',
    sku: 'SRL-BACTERIOSTATIC-WAT-010',
    image: '/images/products/generated-exact/bacteriostatic-water-30ml.svg',
    hoverImage: '/images/products/generated-exact/bacteriostatic-water-30ml-hover.svg',
    vialLabel: '/assets/labels/vial/bacteriostatic-water-30ml.svg',
    packageLabel40x20: '/assets/labels/40x20/bacteriostatic-water-30ml.svg',
    gradient: 'from-slate-400 to-slate-600',
    shortDescription: 'USP-grade sterile water with 0.9% benzyl alcohol for peptide reconstitution in laboratory settings.',
    description: `Bacteriostatic Water (BW) is sterile water containing 0.9% benzyl alcohol as a bacteriostatic preservative. It is the standard diluent used for reconstituting lyophilized peptides and proteins in laboratory settings.

The benzyl alcohol inhibits microbial growth, allowing reconstituted solutions to be stored at 2-8°C for research use without immediate contamination. USP-grade purity ensures minimal endotoxin levels and reliable results across sensitive bioassays.

Supplied in a 30ml multi-dose vial. For laboratory and research reconstitution use only.`,
    specifications: {
      'Volume': '30ml multi-dose vial',
      'Benzyl Alcohol': '0.9% (9mg/ml)',
      'Grade': 'USP',
      'Sterility': 'Sterile filtered',
      'pH': '4.5 – 7.0',
      'Storage': 'Room temperature until opened; 2-8°C after opening',
    },
  },
]

export function getProductBySlug(slug: string): Product | undefined {
  return products.find((p) => p.slug === slug)
}

export function getProductsByCategory(category: string): Product[] {
  if (category === 'All') return products
  return products.filter((p) => p.category === category)
}
