// ─────────────────────────────────────────────────────────────────────────────
// Clinical domain constants. Values must match the model's training vocabulary
// (see backend/README.md "Supported bacterial species" and routes/predict.py
// ANTIBIOTIC_LABELS).
// ─────────────────────────────────────────────────────────────────────────────

// Bacterial species the model was trained on. `souches` must be one of these
// (case-insensitive on the backend).
export const BACTERIAL_SPECIES: string[] = [
  'Escherichia coli',
  'Klebsiella pneumoniae',
  'Pseudomonas aeruginosa',
  'Acinetobacter baumannii',
  'Proteus mirabilis',
  'Citrobacter spp',
  'Enterobacteria spp',
  'Morganella morganii',
  'Serratia marcescens',
];

// Human-readable names for the model's antibiotic columns (routes/predict.py).
export const ANTIBIOTIC_NAMES: Record<string, string> = {
  'AMX/AMP': 'Amoxicillin / Ampicillin',
  AMC: 'Amoxicillin–Clavulanate',
  CZ: 'Cefazolin',
  FOX: 'Cefoxitin',
  'CTX/CRO': 'Cefotaxime / Ceftriaxone',
  IPM: 'Imipenem',
  GEN: 'Gentamicin',
  AN: 'Amikacin',
  'Acide nalidixique': 'Nalidixic acid',
  ofx: 'Ofloxacin',
  CIP: 'Ciprofloxacin',
  C: 'Chloramphenicol',
  'Co-trimoxazole': 'Co-trimoxazole',
  Furanes: 'Nitrofurantoin (Furanes)',
  colistine: 'Colistin',
};

export const antibioticLabel = (code: string): string =>
  ANTIBIOTIC_NAMES[code] ? `${ANTIBIOTIC_NAMES[code]} (${code})` : code;

export const GENDER_OPTIONS = [
  { value: 1, label: 'Male' },
  { value: 0, label: 'Female' },
];

export const YES_NO_OPTIONS = [
  { value: 1, label: 'Yes' },
  { value: 0, label: 'No' },
];

export const MONTH_OPTIONS = [
  { value: 1, label: 'January' },
  { value: 2, label: 'February' },
  { value: 3, label: 'March' },
  { value: 4, label: 'April' },
  { value: 5, label: 'May' },
  { value: 6, label: 'June' },
  { value: 7, label: 'July' },
  { value: 8, label: 'August' },
  { value: 9, label: 'September' },
  { value: 10, label: 'October' },
  { value: 11, label: 'November' },
  { value: 12, label: 'December' },
];

export const CLINICAL_DISCLAIMER =
  'SmartAMR is a clinical decision-support tool. Predictions are model estimates and must not replace a physician’s judgment or confirmatory laboratory testing.';
