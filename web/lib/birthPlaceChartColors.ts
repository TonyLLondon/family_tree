import { rgb } from "d3-color";
import placeGeo from "../place-geo.json";

/** Sun-chart style: region of birth → fill. Order is first-match wins (most specific first). */
const RULES: { id: string; label: string; test: (n: string) => boolean; base: string }[] = [
  {
    id: "zara",
    label: "Zara / Zadar (Dalmatia)",
    test: (n) => /\bzara\b/.test(n) || /\bzadar\b/.test(n),
    base: "#C9A227",
  },
  {
    id: "dalmatia",
    label: "Other Dalmatia / Croatia",
    test: (n) =>
      /\bdalmatia\b/.test(n) ||
      /\bcroatia\b/.test(n) ||
      /\bsplit\b/.test(n) ||
      /\bcattaro\b/.test(n) ||
      /\bvinodol\b/.test(n),
    base: "#0891B2",
  },
  {
    id: "slovenia",
    label: "Slovenia / Carniola",
    test: (n) => /\bslovenia\b/.test(n) || /\bcarniola\b/.test(n) || /\bkranjska\b/.test(n),
    base: "#65A30D",
  },
  {
    id: "italy",
    label: "Italy (e.g. Venice, Florence)",
    test: (n) =>
      /\bitaly\b/.test(n) ||
      /\bitalia\b/.test(n),
    base: "#6899CC",
  },
  {
    id: "iran",
    label: "Persia / Iran",
    test: (n) =>
      /\biran\b/.test(n) ||
      /\bpersia\b/.test(n),
    base: "#0D9488",
  },
  {
    id: "india",
    label: "India",
    test: (n) => /\bindia\b/.test(n),
    base: "#EA580C",
  },
  {
    id: "chile",
    label: "Chile",
    test: (n) => /\bchile\b/.test(n),
    base: "#881337",
  },
  {
    id: "usa",
    label: "U.S.A.",
    test: (n) =>
      /\bunited states\b/.test(n) ||
      /\b,\s*usa\b/.test(n) ||
      /\bu\.s\.a\.?\b/.test(n),
    base: "#1E3A8A",
  },
  {
    id: "australia",
    label: "Australia",
    test: (n) => /\baustralia\b/.test(n),
    base: "#D97706",
  },
  {
    id: "greece",
    label: "Greece",
    test: (n) => /\b(greece|corfu)\b/.test(n),
    base: "#005675",
  },
  {
    id: "france",
    label: "France (incl. Nice)",
    test: (n) => /\bfrance\b/.test(n),
    base: "#2563EB",
  },
  {
    id: "germany",
    label: "Germany",
    test: (n) =>
      /\bgermany\b/.test(n) ||
      /\bdeutschland\b/.test(n),
    base: "#EAB308",
  },
  {
    id: "switzerland",
    label: "Switzerland",
    test: (n) =>
      /\bswitzerland\b/.test(n) ||
      /\bsuisse\b/.test(n) ||
      /\bschweiz\b/.test(n),
    base: "#DC2626",
  },
  {
    id: "wales",
    label: "Wales",
    test: (n) => /\bwales\b/.test(n),
    base: "#B91C1C",
  },
  {
    id: "ireland",
    label: "Ireland",
    test: (n) =>
      /\bireland\b/.test(n) ||
      /\béire\b/.test(n),
    base: "#22C55E",
  },
  {
    id: "russiaBaltic",
    label: "Russia & Baltic (incl. Reval / Tallinn)",
    test: (n) =>
      /\brussia\b/.test(n) ||
      /\bestonia\b/.test(n) ||
      /\blivland\b/.test(n),
    base: "#6366F1",
  },
  {
    id: "london",
    label: "London",
    test: (n) =>
      /\blondon\b/.test(n) ||
      /\bislington\b/.test(n) ||
      /\bcamden\b/.test(n) ||
      /\bholborn\b/.test(n) ||
      /\bclerkenwell\b/.test(n) ||
      /\bhammersmith\b/.test(n) ||
      /\bfulham\b/.test(n) ||
      /\bmarylebone\b/.test(n) ||
      /\blambeth\b/.test(n) ||
      /\bcharterhouse\b/.test(n) ||
      /\bholloway\b/.test(n) ||
      /\bwestminster\b/.test(n) ||
      /\bsouthwark\b/.test(n) ||
      /\btower hamlets\b/.test(n) ||
      /\bmiddlesex\b/.test(n),
    base: "#D8B4FE",
  },
  {
    id: "caucasusGeorgia",
    label: "Tbilisi / Caucasus Georgia",
    test: (n) => /^georgia$/i.test(n.trim()) || /\btbilisi\b/.test(n),
    base: "#A21CAF",
  },
  {
    id: "england",
    label: "England (elsewhere in U.K.)",
    test: (n) =>
      /\bengland\b/.test(n) ||
      /\bscotland\b/.test(n) ||
      /\bunited kingdom\b/.test(n) ||
      /\bgreat britain\b/.test(n),
    base: "#924B28",
  },
];

const UNKNOWN_BASE = "#CBD5E1";

/** Exported for the chart legend (fixed order, matches Sun Chart 200812 model). */
export const CHART_BIRTH_PLACE_LEGEND: { id: string; label: string; color: string }[] = [
  ...RULES.map((r) => ({ id: r.id, label: r.label, color: r.base })),
  { id: "unknown", label: "Unknown / other", color: UNKNOWN_BASE },
];

/** Country codes from the place lookup (`place-geo.json`), for wording no rule recognises. */
const COUNTRY_REGION: Record<string, string> = {
  au: "australia",
  ch: "switzerland",
  cl: "chile",
  de: "germany",
  ee: "russiaBaltic",
  fr: "france",
  gr: "greece",
  hr: "dalmatia",
  ie: "ireland",
  in: "india",
  ir: "iran",
  it: "italy",
  lv: "russiaBaltic",
  ru: "russiaBaltic",
  si: "slovenia",
  us: "usa",
};

const PLACES = placeGeo as Record<string, { cc?: string; nation?: string }>;

function regionFromCountry(place: string): string {
  const known = PLACES[place] ?? PLACES[place.replace(/(\s+\([^)]*\))+$/, "")];
  if (known?.cc === "gb") return known.nation === "Wales" ? "wales" : "england";
  return (known?.cc && COUNTRY_REGION[known.cc]) || "unknown";
}

/** Named regions and country names first; otherwise the looked-up country. */
export function classifyBirthPlaceRegion(birthPlace: string | undefined): string {
  const raw = (birthPlace ?? "").trim();
  if (!raw) return "unknown";
  const n = raw.toLowerCase();
  for (const r of RULES) {
    if (r.test(n)) return r.id;
  }
  return regionFromCountry(raw);
}

/** Prefer a recorded place whenever one becomes available. */
export function chartPlace(person?: { birthPlace?: string; estimatedRegion?: string } | null): string | undefined {
  return person?.birthPlace?.trim() ||
    (person?.estimatedRegion ? person.estimatedRegion + " (estimated)" : undefined);
}

/** Wedge fill: one solid color per region (matches legend swatches). */
export function chartFillFromBirthPlace(birthPlace: string | undefined): string {
  const id = classifyBirthPlaceRegion(birthPlace);
  if (id === "unknown") return UNKNOWN_BASE;
  const rule = RULES.find((r) => r.id === id);
  return rule?.base ?? UNKNOWN_BASE;
}

export function chartStrokeFromBirthPlace(birthPlace: string | undefined): string {
  const id = classifyBirthPlaceRegion(birthPlace);
  if (id === "unknown") return "#64748B";
  const rule = RULES.find((r) => r.id === id);
  const base = rule?.base ?? UNKNOWN_BASE;
  const c = rgb(base);
  return rgb(Math.round(c.r * 0.75), Math.round(c.g * 0.75), Math.round(c.b * 0.75)).formatHex();
}

function segmentLuminance(hex: string): number {
  const c = rgb(hex);
  return (0.299 * c.r + 0.587 * c.g + 0.114 * c.b) / 255;
}

/** Name text on wedge: light on dark fills (e.g. U.S.A., Baltic). */
export function chartNameFillForSegmentFill(fill: string): string {
  return segmentLuminance(fill) < 0.52 ? "#F8FAFC" : "#1e293b";
}

export function chartYearsFillForSegmentFill(fill: string): string {
  const lum = segmentLuminance(fill);
  if (lum < 0.52) return "#E2E8F0";
  /* Grey years disappear on mid-tone fills (gold, blue); only pale wedges can carry them. */
  return lum < 0.78 ? "#1e293b" : "#52525b";
}

const SHORT_LABELS: Record<string, string> = {
  zara: "Zara",
  dalmatia: "Dalmatia",
  slovenia: "Slovenia",
  italy: "Italy",
  iran: "Persia",
  india: "India",
  chile: "Chile",
  usa: "U.S.A.",
  australia: "Australia",
  greece: "Greece",
  france: "France",
  germany: "Germany",
  switzerland: "Switzerland",
  wales: "Wales",
  ireland: "Ireland",
  russiaBaltic: "Baltic",
  london: "London",
  caucasusGeorgia: "Tbilisi",
  england: "England",
};

export function regionShortLabelFromBirthPlace(
  birthPlace: string | undefined,
): string {
  const id = classifyBirthPlaceRegion(birthPlace);
  return SHORT_LABELS[id] ?? "";
}
