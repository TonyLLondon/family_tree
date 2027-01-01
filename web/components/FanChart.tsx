"use client";

import * as d3 from "d3";
import {
  useMemo,
  useCallback,
  useRef,
  useState,
  useSyncExternalStore,
  useEffect,
  useLayoutEffect,
  type ReactNode,
  type RefObject,
} from "react";
import { useRouter } from "next/navigation";
import type { AncestorNode, Person } from "@/lib/genealogy";
import type { PhotoInfo } from "@/lib/photos";
import { initialsOf } from "@/lib/initials";
import { FanChartHoverCard, type HoverPerson } from "@/components/FanChartHoverCard";
import { faceCropStyle } from "@/lib/faceCrop";
import { personSlugFromPage } from "@/lib/genealogy";
import {
  CHART_BIRTH_PLACE_LEGEND,
  chartFillFromBirthPlace,
  chartPlace,
  chartNameFillForSegmentFill,
  chartStrokeFromBirthPlace,
  chartYearsFillForSegmentFill,
  regionShortLabelFromBirthPlace,
} from "@/lib/birthPlaceChartColors";

/* ── Types ───────────────────────────────────────── */

type FanSegment = {
  id: string;
  person: AncestorNode["person"];
  startAngle: number;
  endAngle: number;
  generation: number;
};

type Props = {
  root: AncestorNode;
  /** Deepest ancestor ring in data (parents = 1). User can show fewer via − / +. */
  maxAvailableGenerations: number;
  photoInfos: Record<string, PhotoInfo | null>;
  centers?: Person[];
};

type PhotoLayerEntry = {
  key: string;
  x: number;
  y: number;
  w: number;
  h: number;
  src: string;
  focal: [number, number];
  zoom: number;
  initials: string;
};

/* ── Photo CSS ───────────────────────────────────── */

function photoBgStyle(
  src: string,
  focal: [number, number],
  zoom: number,
): React.CSSProperties {
  return {
    ...faceCropStyle(src, focal, zoom),
    width: "100%",
    height: "100%",
    borderRadius: "50%",
  };
}

/* ── Constants ───────────────────────────────────── */

const W = 2400;
const CX = W / 2;

const FAN_ANGLE_EXTRA = Math.PI / 4;
const FAN_START = -Math.PI / 2 - FAN_ANGLE_EXTRA;
const FAN_END = Math.PI / 2 + FAN_ANGLE_EXTRA;

const TOP_GUTTER = 28;
const ROOT_STACK_BELOW = 150;
const ROOT_R = 90;
const ROOT_GAP = 36;
/** Initial ancestor rings shown (parents = 1); capped by data depth. */
const DEFAULT_FAN_DISPLAY_GENERATIONS = 7;
/** A narrow screen starts with fewer rings so the names are large enough to read. */
const PHONE_FAN_DISPLAY_GENERATIONS = 5;
const PHONE_QUERY = "(max-width: 639px)";

function watchPhone(onChange: () => void) {
  const query = window.matchMedia(PHONE_QUERY);
  query.addEventListener("change", onChange);
  return () => query.removeEventListener("change", onChange);
}

const BAND_SCALE = 1.07;
const DRAG_THRESHOLD_PX = 5;
const MIN_ZOOM = 0.3;
/** At full zoom the narrowest wedge on show is at least this wide on screen, so its name can be read. */
const FULL_ZOOM_WEDGE_PX = 26;

/* ── Layout ──────────────────────────────────────── */

function layoutAncestors(root: AncestorNode, maxGen: number, out: FanSegment[]) {
  function walk(node: AncestorNode | null, start: number, end: number, gen: number) {
    if (!node || gen > maxGen) return;
    if (gen >= 1) out.push({ id: node.id, person: node.person, startAngle: start, endAngle: end, generation: gen });
    const mid = (start + end) / 2;
    const f = node.father;
    const m = node.mother;
    const hasF = Boolean(f?.person);
    const hasM = Boolean(m?.person);
    if (hasF && hasM) { walk(f, start, mid, gen + 1); walk(m, mid, end, gen + 1); }
    else if (hasF) walk(f, start, end, gen + 1);
    else if (hasM) walk(m, start, end, gen + 1);
  }
  const mid = (FAN_START + FAN_END) / 2;
  const hasF = Boolean(root.father?.person);
  const hasM = Boolean(root.mother?.person);
  if (hasF && hasM) { walk(root.father, FAN_START, mid, 1); walk(root.mother, mid, FAN_END, 1); }
  else if (hasF) walk(root.father, FAN_START, FAN_END, 1);
  else if (hasM) walk(root.mother, FAN_START, FAN_END, 1);
}

function ringRadii(gen: number): { inner: number; outer: number } {
  const bands = [0, 150, 140, 125, 125, 150, 155, 150].map((b, i) =>
    i === 0 ? 0 : Math.round(b * BAND_SCALE),
  );
  let r = Math.round(100 * BAND_SCALE);
  for (let g = 1; g < gen; g++) r += bands[g] ?? Math.round(150 * BAND_SCALE);
  const band = bands[gen] ?? Math.round(150 * BAND_SCALE);
  return { inner: r, outer: r + band - 2 };
}

function computeGenerationEras(segments: FanSegment[]): { gen: number; decade: number }[] {
  const byGen = new Map<number, number[]>();
  for (const s of segments) {
    const yr = fmtDate(s.person?.birthDate);
    if (!yr) continue;
    const year = parseInt(yr, 10);
    if (isNaN(year) || year < 1500) continue;
    const arr = byGen.get(s.generation);
    if (arr) arr.push(year);
    else byGen.set(s.generation, [year]);
  }
  const result: { gen: number; decade: number }[] = [];
  for (const [gen, years] of byGen) {
    years.sort((a, b) => a - b);
    const median = years[Math.floor(years.length / 2)];
    result.push({ gen, decade: Math.floor(median / 10) * 10 });
  }
  return result.sort((a, b) => a.gen - b.gen);
}

const ROOT_FOCUS_DY = Math.round(ringRadii(1).inner * 0.82 + 52);

/* ── Arc datum ───────────────────────────────────── */

type ArcDatum = { innerRadius: number; outerRadius: number; startAngle: number; endAngle: number };

/* ── Text helpers ────────────────────────────────── */

function fmtDate(d: string | undefined): string {
  if (!d) return "";
  const clean = d.replace(/^(ABT|BEF|AFT|aft|~|c\.?\s*)/i, "").trim();
  const m = clean.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (m) return String(Number(m[1]));
  const m2 = clean.match(/^(\d{4})-(\d{2})$/);
  if (m2) return String(Number(m2[1]));
  const m3 = clean.match(/^(\d{4})$/);
  if (m3) return String(Number(m3[1]));
  const m4 = clean.match(/(\d{4})/);
  if (m4) return String(Number(m4[1]));
  return clean.length > 10 ? clean.slice(0, 10) : clean;
}

function yearRange(p: AncestorNode["person"]): string {
  if (!p) return "";
  const b = fmtDate(p.birthDate);
  const d = fmtDate(p.deathDate);
  if (b && d) return `${b}–${d}`;
  if (b) return `b. ${b}`;
  if (d) return `d. ${d}`;
  return "";
}

function splitName(name: string, maxChars: number): string[] {
  const clean = name.replace(/\s+/g, " ").trim();
  if (clean.length <= maxChars) return [clean];
  const words = clean.split(" ");
  const lines: string[] = [];
  let cur = "";
  for (const w of words) {
    if (cur && (cur + " " + w).length > maxChars) { lines.push(cur); cur = w; }
    else cur = cur ? cur + " " + w : w;
  }
  if (cur) lines.push(cur);
  return lines.length > 3 ? [lines.slice(0, 2).join(" "), lines.slice(2).join(" ")] : lines;
}

function labelRotationRadial(startAngle: number, endAngle: number): number {
  const mid = (startAngle + endAngle) / 2;
  let rotDeg = (mid * 180) / Math.PI - 90;
  if (rotDeg > 90) rotDeg -= 180;
  if (rotDeg < -90) rotDeg += 180;
  return rotDeg;
}

function truncateChars(s: string, maxLen: number): string {
  const t = s.trim();
  if (t.length <= maxLen) return t;
  if (maxLen <= 1) return "…";
  return `${t.slice(0, Math.max(1, maxLen - 1))}…`;
}

function truncateNameSmart(name: string, maxLen: number): string {
  const t = name.replace(/\s+/g, " ").trim();
  if (t.length <= maxLen) return t;
  const words = t.split(" ");
  if (words.length >= 2) {
    const sur = words[words.length - 1]!;
    const budgetForPrefix = maxLen - sur.length - 1;
    if (budgetForPrefix >= 1) {
      const rest = words.slice(0, -1).join(" ");
      const prefix = truncateChars(rest, budgetForPrefix);
      if (prefix) return `${prefix} ${sur}`;
    }
    return truncateChars(sur, maxLen);
  }
  return truncateChars(t, maxLen);
}

/** Round layout inputs so SSR (Node) and hydration (browser) pick the same label mode and truncation. */
function stableDim(n: number): number {
  return Math.round(n * 100) / 100;
}

type PhotoSpot = { cx: number; cy: number; r: number };

type WedgeLabelLayout =
  | {
      kind: "radial";
      rotDeg: number;
      fs: number;
      yearFs: number;
      lines: string[];
      years: string;
      textX: number;
      textY: number;
      photo: PhotoSpot | null;
    }
  | {
      kind: "stacked";
      fontSize: number;
      nameLines: string[];
      years: string;
      regionShort: string;
      showRegionOnWedge: boolean;
      textYStart: number;
      regionY: number;
      regionFs: number;
      photo: PhotoSpot | null;
    };

function computeWedgeLabelLayout(input: {
  generation: number;
  span: number;
  inner: number;
  outer: number;
  startAngle: number;
  endAngle: number;
  hasPhoto: boolean;
  name: string;
  years: string;
  regionShort: string;
  cx: number;
  cy: number;
}): WedgeLabelLayout {
  const inner = stableDim(input.inner);
  const outer = stableDim(input.outer);
  const band = stableDim(outer - inner);
  const rm = stableDim((inner + outer) / 2);
  const arcLen = stableDim(input.span * rm);

  const tightRadial = arcLen < 92 || input.generation >= 5;

  const midAngle = (input.startAngle + input.endAngle) / 2;
  const sin = Math.abs(Math.sin(midAngle));
  const cos = Math.abs(Math.cos(midAngle));
  const polar = (radius: number) => ({
    x: stableDim(radius * Math.sin(midAngle)),
    y: stableDim(-radius * Math.cos(midAngle)),
  });

  /* Narrow wedges: photo at the inner end, name running outwards beyond it. */
  const radial = (): WedgeLabelLayout => {
    /* A photo is always drawn; only its size follows the wedge width. */
    const r = stableDim(Math.max(8, Math.min(30, band * 0.22, (input.span * inner * 0.48) / (1 - input.span * 0.48))));
    const spot = input.hasPhoto ? polar(inner + r + 3) : null;
    const textStart = spot ? inner + 2 * r + 6 : inner;
    const textRadius = (textStart + outer) / 2;
    const textAt = polar(textRadius);
    const depth = (outer - textStart) * 0.94;
    const width = input.span * textRadius * 0.92;

    /* Given names over surname when the wedge has room for two lines. */
    const words = input.name.replace(/\s+/g, " ").trim().split(" ");
    const twoLines = words.length > 1 && Math.min(width, depth) >= 20;
    let lines = twoLines ? [words.slice(0, -1).join(" "), words[words.length - 1]!] : [words.join(" ")];
    const longest = Math.max(...lines.map((l) => l.length));

    /* Run the name along whichever direction of the wedge lets it be set larger. */
    const fit = (along: number, across: number) =>
      Math.min(24, along / (longest * 0.6), across / (lines.length * 1.15));
    const outwards = fit(depth, width);
    const around = fit(width, depth);
    const tangential = around > outwards;
    const length = tangential ? width : depth;
    const across = tangential ? depth : width;
    /* Round down: rounding up would cut letters off a name that was just measured to fit. */
    const fitted = tangential ? around : outwards;
    const fs = fitted >= 8 ? Math.floor(fitted * 2) / 2 : Math.max(0.05, Math.floor(fitted * 100) / 100);
    const maxChars = Math.max(3, Math.floor(length / (fs * 0.6) + 0.01));
    lines = lines.map((l) => (twoLines ? truncateChars(l, maxChars) : truncateNameSmart(l, maxChars)));

    const yearFs = fs >= 8 ? Math.max(7, Math.round(fs * 0.8)) : stableDim(fs * 0.8);
    const yearsFit = input.years.length * yearFs * 0.55 <= length && across >= (lines.length + 1) * fs * 1.1;
    const years = yearsFit ? input.years : "";
    const midDeg = (midAngle * 180) / Math.PI;
    const upright = midDeg > 90 ? midDeg - 180 : midDeg < -90 ? midDeg + 180 : midDeg;
    const rotDeg =
      Math.round((tangential ? upright : labelRotationRadial(input.startAngle, input.endAngle)) * 10) / 10;

    return {
      kind: "radial",
      rotDeg,
      fs,
      yearFs,
      lines,
      years,
      textX: textAt.x,
      textY: textAt.y,
      photo: spot ? { cx: spot.x, cy: spot.y, r } : null,
    };
  };

  if (tightRadial) return radial();

  /* Upright block: photo above, name below, centred in the wedge. */
  const room = (a: number, b: number) => Math.min(a / Math.max(b, 0.5), band * 2);
  const vertical = Math.min(room(band, cos), room(arcLen, sin));
  const horizontal = Math.min(room(band, sin), room(arcLen, cos));

  const fontSizeRaw = Math.min(
    input.generation <= 2 ? 20 : input.generation <= 3 ? 18 : input.generation <= 5 ? 15 : 13,
    Math.max(9, horizontal / 7),
  );
  const fontSize = Math.round(fontSizeRaw * 2) / 2;
  const maxChars = Math.max(8, Math.floor((horizontal * 0.95) / (fontSize * 0.55)));
  const nameLines = splitName(input.name, maxChars);
  const textH = nameLines.length * (fontSize + 2) + (input.years ? fontSize : 0);

  const r = stableDim(Math.min(44, (vertical * 0.94 - textH - 4) / 2, horizontal * 0.42));
  /* Too little height for a face above the name: lay the wedge out radially instead. */
  if (input.hasPhoto && r < 14) return radial();
  const showPhoto = input.hasPhoto;
  const photoH = showPhoto ? 2 * r + 4 : 0;
  const regionFs = Math.max(8, fontSize - 3);
  const showRegionOnWedge =
    Boolean(input.regionShort) && band >= 80 && photoH + textH + regionFs <= vertical * 0.94;
  const blockH = photoH + textH + (showRegionOnWedge ? regionFs : 0);
  const top = input.cy - blockH / 2;
  const textYStart = stableDim(top + photoH + fontSize * 0.8);
  const regionY = textYStart + nameLines.length * (fontSize + 2) + (input.years ? fontSize : 0) + 1;

  return {
    kind: "stacked",
    fontSize,
    nameLines,
    years: input.years,
    regionShort: input.regionShort,
    showRegionOnWedge,
    textYStart,
    regionY,
    regionFs,
    photo: showPhoto ? { cx: input.cx, cy: stableDim(top + r), r } : null,
  };
}

/* ── Remembered view ─────────────────────────────── */

const VIEW_PARAMS = ["gen", "k", "x", "y"] as const;
const VIEW_STORAGE_KEY = "fan-chart-view";

/** The view in the address bar, or the last one used in this tab when the link names none. */
function readViewParams(): URLSearchParams {
  const params = new URLSearchParams(window.location.search);
  if (VIEW_PARAMS.some((name) => params.has(name))) return params;
  try {
    return new URLSearchParams(window.sessionStorage.getItem(VIEW_STORAGE_KEY) ?? "");
  } catch {
    return params;
  }
}

function readViewGenerations(): number | null {
  const gen = parseInt(readViewParams().get("gen") ?? "", 10);
  return gen >= 1 ? gen : null;
}

function readViewTransform(): d3.ZoomTransform | null {
  const params = readViewParams();
  const [k, x, y] = ["k", "x", "y"].map((name) => parseFloat(params.get(name) ?? ""));
  if (![k, x, y].every(Number.isFinite) || k < MIN_ZOOM) return null;
  return d3.zoomIdentity.translate(x, y).scale(k);
}

function writeView(generations: number, t: d3.ZoomTransform): void {
  const url = new URL(window.location.href);
  for (const name of VIEW_PARAMS) url.searchParams.delete(name);
  const view = new URLSearchParams({ gen: String(generations) });
  if (t.k !== 1 || t.x !== 0 || t.y !== 0) {
    view.set("k", t.k.toFixed(3));
    view.set("x", t.x.toFixed(1));
    view.set("y", t.y.toFixed(1));
  }
  view.forEach((value, name) => url.searchParams.set(name, value));
  window.history.replaceState(null, "", url.toString());
  try {
    window.sessionStorage.setItem(VIEW_STORAGE_KEY, view.toString());
  } catch {
    // Storage can be blocked; the address bar still holds the view.
  }
}

const noSubscription = () => () => {};

/* ── Zoom controls ───────────────────────────────── */

function ZoomControls({
  svgRef,
  zoomRef,
}: {
  svgRef: RefObject<SVGSVGElement | null>;
  zoomRef: RefObject<d3.ZoomBehavior<SVGSVGElement, unknown> | null>;
}) {
  const act = useCallback(
    (fn: (svg: d3.Selection<SVGSVGElement, unknown, null, undefined>, z: d3.ZoomBehavior<SVGSVGElement, unknown>) => void) => {
      if (!svgRef.current || !zoomRef.current) return;
      fn(d3.select(svgRef.current), zoomRef.current);
    },
    [svgRef, zoomRef],
  );

  return (
    <div className="absolute right-3 top-3 z-10 flex items-center gap-1 rounded-lg border border-zinc-300 bg-white/95 px-1 py-0.5 shadow-sm backdrop-blur">
      <button
        type="button"
        className="flex min-h-[44px] min-w-[44px] items-center justify-center rounded text-base font-bold text-zinc-700 hover:bg-zinc-100 active:bg-zinc-200"
        aria-label="Zoom out"
        onClick={() => act((svg, z) => svg.transition().duration(300).call(z.scaleBy, 1 / 2))}
      >
        −
      </button>
      <button
        type="button"
        className="flex min-h-[44px] items-center justify-center rounded px-2 text-[11px] font-semibold text-zinc-500 hover:bg-zinc-100 active:bg-zinc-200"
        aria-label="Reset zoom"
        onClick={() => act((svg, z) => svg.transition().duration(500).call(z.transform, d3.zoomIdentity))}
      >
        Reset
      </button>
      <button
        type="button"
        className="flex min-h-[44px] min-w-[44px] items-center justify-center rounded text-base font-bold text-zinc-700 hover:bg-zinc-100 active:bg-zinc-200"
        aria-label="Zoom in"
        onClick={() => act((svg, z) => svg.transition().duration(300).call(z.scaleBy, 2))}
      >
        +
      </button>
    </div>
  );
}

function GenerationControls({
  displayGenerations,
  maxAvailable,
  onStep,
}: {
  displayGenerations: number;
  maxAvailable: number;
  onStep: (delta: -1 | 1) => void;
}) {
  if (maxAvailable < 1) return null;
  return (
    <div className="absolute left-3 top-3 z-10 flex items-center gap-1 rounded-lg border border-zinc-300 bg-white/95 px-1 py-0.5 shadow-sm backdrop-blur-sm">
      <button
        type="button"
        className="flex min-h-[44px] min-w-[44px] items-center justify-center rounded text-base font-bold text-zinc-700 hover:bg-zinc-100 active:bg-zinc-200 disabled:pointer-events-none disabled:opacity-35"
        aria-label="Show fewer ancestor generations"
        disabled={displayGenerations <= 1}
        onClick={() => onStep(-1)}
      >
        −
      </button>
      <span
        className="flex min-h-[44px] w-14 flex-col items-center justify-center px-0.5 text-center leading-tight"
        title="Ancestor rings shown (parents = 1, grandparents = 2, …)"
      >
        <span className="text-[11px] font-semibold tabular-nums text-zinc-700">
          {displayGenerations}
          <span className="font-normal text-zinc-400">/{maxAvailable}</span>
        </span>
        <span className="text-[9px] font-medium uppercase tracking-wide text-zinc-400">gen</span>
      </span>
      <button
        type="button"
        className="flex min-h-[44px] min-w-[44px] items-center justify-center rounded text-base font-bold text-zinc-700 hover:bg-zinc-100 active:bg-zinc-200 disabled:pointer-events-none disabled:opacity-35"
        aria-label="Show more ancestor generations"
        disabled={displayGenerations >= maxAvailable}
        onClick={() => onStep(1)}
      >
        +
      </button>
    </div>
  );
}

/* ── Birthplace legend ───────────────────────────── */

function ChartLegend() {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    // Open by default only where there is room beside the fan; otherwise it covers wedges.
    const mq = window.matchMedia("(min-width: 1600px)");
    if (mq.matches) setOpen(true);
  }, []);

  return (
    <div className="absolute bottom-3 left-3 z-10 rounded-lg border border-zinc-200 bg-white/90 shadow-sm backdrop-blur">
      <button
        type="button"
        className="flex w-full items-center gap-1.5 px-3 py-1.5 text-left"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
      >
        <span className="text-[10px] font-semibold uppercase tracking-wide text-zinc-400">
          Birthplace Legend
        </span>
        <svg
          viewBox="0 0 12 12"
          className={`h-2.5 w-2.5 text-zinc-400 transition-transform ${open ? "rotate-180" : ""}`}
          fill="none"
          stroke="currentColor"
          strokeWidth={2}
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M2 4.5 6 8.5 10 4.5" />
        </svg>
      </button>
      {open && (
        <ul className="max-h-[32vh] overflow-y-auto px-3 pb-2 grid grid-cols-2 gap-x-4 gap-y-1">
          <li className="col-span-2 text-[11px] text-zinc-600">A ? after a region means it’s estimated.</li>
          {CHART_BIRTH_PLACE_LEGEND.map((e) => (
            <li key={e.id} className="flex items-center gap-1.5">
              <span
                className="h-2.5 w-2.5 shrink-0 rounded-sm border border-zinc-300/60"
                style={{ backgroundColor: e.color }}
              />
              <span className="text-[10px] leading-tight text-zinc-600">
                {e.label}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

/* ── Fan chart ───────────────────────────────────── */

export function FanChart({ root, maxAvailableGenerations, photoInfos, centers: centersProp }: Props) {
  const svgRef = useRef<SVGSVGElement>(null);
  const zoomRef = useRef<d3.ZoomBehavior<SVGSVGElement, unknown>>(null);
  const urlTimerRef = useRef<number>(0);
  /** d3 sets transform on #chart-content, but React re-renders (e.g. generation +/−) reconcile the <g> and drop it — keep a ref and re-apply after paint. */
  const zoomTransformRef = useRef<d3.ZoomTransform>(d3.zoomIdentity);

  const router = useRouter();
  const routerRef = useRef(router);
  useEffect(() => {
    routerRef.current = router;
  }, [router]);

  const cap = Math.max(0, maxAvailableGenerations);
  const phone = useSyncExternalStore(
    watchPhone,
    () => window.matchMedia(PHONE_QUERY).matches,
    () => false,
  );
  const fallback = phone ? PHONE_FAN_DISPLAY_GENERATIONS : DEFAULT_FAN_DISPLAY_GENERATIONS;
  const top = Math.max(1, cap || 1);
  const remembered = useSyncExternalStore(noSubscription, readViewGenerations, () => null);
  /** Null until the reader presses − or +, so the remembered view or the screen size decides. */
  const [chosen, setChosen] = useState<number | null>(null);
  const displayGenerations = Math.min(Math.max(1, chosen ?? remembered ?? fallback), top);
  const generationsRef = useRef(displayGenerations);
  /** Frame in use when − or + was pressed, so the same people can be put back in the middle. */
  const viewBeforeStepRef = useRef<{ viewW: number; chartH: number; chartCY: number } | null>(null);

  const stepGenerations = (delta: -1 | 1) => {
    const next = Math.min(Math.max(1, displayGenerations + delta), top);
    if (next === displayGenerations) return;
    viewBeforeStepRef.current = { viewW, chartH, chartCY };
    setChosen(next);
    writeView(next, zoomTransformRef.current);
  };

  /* ── Layout computation (pure, deterministic) ──── */

  const segments = useMemo(() => {
    const out: FanSegment[] = [];
    layoutAncestors(root, displayGenerations, out);
    return out;
  }, [root, displayGenerations]);

  const generationEras = useMemo(() => computeGenerationEras(segments), [segments]);

  const centers = useMemo((): Person[] => {
    if (centersProp?.length) return centersProp.filter(Boolean);
    if (root.person) return [root.person];
    return [{ id: root.id, displayName: root.id }];
  }, [centersProp, root.person, root.id]);

  /** One shared disc at fan origin (siblings + same portrait). */
  const mergeRootCenters = useMemo(() => {
    if (centers.length < 2) return false;
    const photoUrls = centers.map((c) => photoInfos[c.id]?.url ?? null);
    const samePhotoUrl = Boolean(photoUrls[0]) && photoUrls.every((u) => u === photoUrls[0]);
    const sameBirthUnion =
      Boolean(centers[0].birthUnionId) &&
      centers.every((c) => c.birthUnionId === centers[0].birthUnionId);
    return samePhotoUrl || sameBirthUnion;
  }, [centers, photoInfos]);

  /** Frame the rings actually shown, so the fan is as large as the screen allows. */
  const { viewX, viewW, chartH, chartCY } = useMemo(() => {
    let maxR = ROOT_R + 32;
    let halfW = ROOT_R * 2 + ROOT_GAP;
    let rimLow = 0;
    for (const s of segments) {
      const { outer } = ringRadii(s.generation);
      const mid = (s.startAngle + s.endAngle) / 2;
      maxR = Math.max(maxR, outer);
      for (const a of [s.startAngle, mid, s.endAngle]) {
        halfW = Math.max(halfW, Math.abs(outer * Math.sin(a)));
        rimLow = Math.max(rimLow, -outer * Math.cos(a));
      }
    }
    const pad = 60;
    const w = Math.ceil(2 * (halfW + pad));
    const cy = TOP_GUTTER + Math.ceil(maxR);
    const rootStackBelow = mergeRootCenters ? ROOT_R + 32 : ROOT_FOCUS_DY + ROOT_STACK_BELOW;
    const h = Math.ceil(cy + Math.max(rootStackBelow, rimLow + 20) + 12);
    return { viewX: CX - w / 2, viewW: w, chartH: h, chartCY: cy };
  }, [segments, mergeRootCenters]);

  const arcGen = useMemo(() => d3.arc<ArcDatum>().padAngle((d) => Math.min(0.003, (d.endAngle - d.startAngle) * 0.06)).cornerRadius(2), []);

  /* ── D3-zoom (pan/scale only) ─────────────────── */

  useLayoutEffect(() => {
    generationsRef.current = displayGenerations;
    const svgEl = svgRef.current;
    if (!svgEl) return;
    d3.select(svgEl)
      .select<SVGGElement>("#chart-content")
      .attr("transform", zoomTransformRef.current.toString());

    const before = viewBeforeStepRef.current;
    viewBeforeStepRef.current = null;
    const t = zoomTransformRef.current;
    // An unzoomed fan is simply refitted to the box.
    if (!before || !zoomRef.current || (t.k === 1 && t.x === 0 && t.y === 0)) return;
    const pxPerUnit = (w: number, h: number) => Math.min(svgEl.clientWidth / w, svgEl.clientHeight / h);
    const k = (t.k * pxPerUnit(before.viewW, before.chartH)) / pxPerUnit(viewW, chartH);
    const fanX = (CX - t.x) / t.k - CX;
    const fanY = (before.chartH / 2 - t.y) / t.k - before.chartCY;
    const next = d3.zoomIdentity
      .translate(CX - k * (CX + fanX), chartH / 2 - k * (chartCY + fanY))
      .scale(k);
    d3.select(svgEl).call(zoomRef.current.transform, next);
  }, [displayGenerations, mergeRootCenters, viewW, chartH, chartCY]);

  useEffect(() => {
    const svgEl = svgRef.current;
    if (!svgEl) return;
    const svg = d3.select(svgEl);

    /** Opening the chart is not a choice of view, so nothing is saved until the reader moves it. */
    let opened = false;
    const zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([MIN_ZOOM, Infinity])
      .clickDistance(DRAG_THRESHOLD_PX)
      .on("start", () => { svgEl.style.cursor = "grabbing"; })
      .on("zoom", (event) => {
        zoomTransformRef.current = event.transform;
        svg.select<SVGGElement>("#chart-content").attr("transform", event.transform.toString());
        if (!opened) return;
        clearTimeout(urlTimerRef.current);
        urlTimerRef.current = window.setTimeout(() => writeView(generationsRef.current, event.transform), 150);
      })
      .on("end", () => { svgEl.style.cursor = "grab"; });

    zoomRef.current = zoom;
    svg.call(zoom);
    svg.on("dblclick.zoom", null);

    const initial = readViewTransform() ?? d3.zoomIdentity;
    zoomTransformRef.current = initial;
    svg.call(zoom.transform, initial);
    opened = true;

    function onClick(e: MouseEvent) {
      const el = (e.target as Element).closest?.("[data-href]");
      if (el) {
        const href = el.getAttribute("data-href");
        if (!href) return;
        // Save now: leaving the page cancels the delayed save.
        clearTimeout(urlTimerRef.current);
        writeView(generationsRef.current, zoomTransformRef.current);
        routerRef.current.push(href);
      }
    }

    svgEl.addEventListener("click", onClick);

    return () => {
      svg.on(".zoom", null);
      svgEl.removeEventListener("click", onClick);
      clearTimeout(urlTimerRef.current);
    };
  }, []);

  /* The deeper the tree shown, the further in the reader can go. */
  useEffect(() => {
    const svgEl = svgRef.current;
    if (!svgEl) return;
    const narrowest = Math.min(...segments.map((s) => (s.endAngle - s.startAngle) * ringRadii(s.generation).inner));
    const setLimit = () => {
      const pxPerUnit = Math.min(svgEl.clientWidth / viewW, svgEl.clientHeight / chartH);
      if (!(pxPerUnit > 0)) return;
      zoomRef.current?.scaleExtent([MIN_ZOOM, Math.max(8, FULL_ZOOM_WEDGE_PX / (narrowest * pxPerUnit))]);
    };
    setLimit();
    const observer = new ResizeObserver(setLimit);
    observer.observe(svgEl);
    return () => observer.disconnect();
  }, [segments, viewW, chartH]);

  /* ── Render ────────────────────────────────────── */

  const hoverPeople = new Map<string, HoverPerson>();

  return (
    <div className="relative flex w-full flex-1 flex-col">
      <GenerationControls
        displayGenerations={displayGenerations}
        maxAvailable={cap}
        onStep={stepGenerations}
      />
      <ZoomControls svgRef={svgRef} zoomRef={zoomRef} />
      <div
        className="relative min-h-80 flex-1 overflow-hidden rounded-lg border border-zinc-200 bg-zinc-100/40 sm:min-h-0 sm:flex-none"
      >
        <svg
          ref={svgRef}
          viewBox={`${viewX} 0 ${viewW} ${chartH}`}
          className="absolute inset-0 h-full w-full select-none sm:static sm:h-[min(88vh,1680px)]"
          style={{
            cursor: "grab",
            touchAction: "none",
            backgroundColor: "#fafafa",
          }}
          id="fan-chart-svg"
        >
          <g id="chart-content">
            <rect x={-5000} y={-5000} width={W + 10000} height={chartH + 10000} fill="#fafafa" />

            {(() => {
            const photoLayer: PhotoLayerEntry[] = [];
            const labelLayer: ReactNode[] = [];
            return (<>
            <g transform={`translate(${CX},${chartCY})`}>
              {segments.map((s, idx) => {
                const { inner, outer } = ringRadii(s.generation);
                const datum: ArcDatum = { innerRadius: inner, outerRadius: outer, startAngle: s.startAngle, endAngle: s.endAngle };
                const pathD = arcGen(datum);
                const [rawCx, rawCy] = arcGen.centroid(datum);
                const cx = Math.round(rawCx * 100) / 100;
                const cy = Math.round(rawCy * 100) / 100;
                const slug = personSlugFromPage(s.person?.personPage);
                const pInfo = photoInfos[s.id];
                const photo = pInfo?.url ?? null;
                const photoFocal = pInfo?.focal ?? [0.5, 0.5] as [number, number];
                const photoZoom = pInfo?.zoom ?? 1;
                const name = s.person?.displayName ?? "?";
                const years = yearRange(s.person);
                const span = s.endAngle - s.startAngle;
                const place = chartPlace(s.person);
                const fill = chartFillFromBirthPlace(place);
                const nameFill = chartNameFillForSegmentFill(fill);
                const yearsFill = chartYearsFillForSegmentFill(fill);
                const regionShort = regionShortLabelFromBirthPlace(place) + (place?.endsWith(" (estimated)") ? "?" : "");
                hoverPeople.set(s.id, {
                  name,
                  href: slug ? `/people/${slug}` : undefined,
                  years,
                  birthPlace: place,
                  unconfirmed: s.person?.birthLinkStatus === "unconfirmed",
                  photoStyle: photo ? photoBgStyle(photo, photoFocal, photoZoom) : null,
                });
                const tooltip = [
                  name,
                  years,
                  place,
                  s.person?.birthLinkStatus === "unconfirmed" ? "parent link unconfirmed" : null,
                ]
                  .filter(Boolean)
                  .join(" · ");

                const labelLayout = computeWedgeLabelLayout({
                  generation: s.generation,
                  span,
                  inner,
                  outer,
                  startAngle: s.startAngle,
                  endAngle: s.endAngle,
                  hasPhoto: Boolean(photo),
                  name,
                  years,
                  regionShort,
                  cx,
                  cy,
                });
                const spot = labelLayout.photo;

                let labelBody: ReactNode;

                if (labelLayout.kind === "radial") {
                  labelBody = (
                    <g transform={`translate(${labelLayout.textX},${labelLayout.textY}) rotate(${labelLayout.rotDeg})`}>
                      {[...labelLayout.lines, ...(labelLayout.years ? [labelLayout.years] : [])].map((line, li, all) => {
                        const isYears = Boolean(labelLayout.years) && li === all.length - 1;
                        return (
                          <text
                            key={li}
                            textAnchor="middle"
                            dominantBaseline="middle"
                            y={(li - (all.length - 1) / 2) * labelLayout.fs * 1.1}
                            fontSize={isYears ? labelLayout.yearFs : labelLayout.fs}
                            fontWeight={isYears ? 500 : 600}
                            fill={isYears ? yearsFill : nameFill}
                          >
                            {line}
                          </text>
                        );
                      })}
                    </g>
                  );
                } else {
                  const {
                    fontSize,
                    nameLines,
                    years: yearsText,
                    showRegionOnWedge,
                    textYStart,
                    regionY,
                    regionFs,
                    regionShort: regionLabel,
                  } = labelLayout;

                  labelBody = (
                    <>
                      {nameLines.map((line, li) => (
                        <text
                          key={li}
                          x={cx}
                          y={textYStart + li * (fontSize + 2)}
                          textAnchor="middle"
                          fontSize={fontSize}
                          fontWeight={600}
                          fill={nameFill}
                        >
                          {line}
                        </text>
                      ))}
                      {yearsText ? (
                        <text
                          x={cx}
                          y={textYStart + nameLines.length * (fontSize + 2) + 1}
                          textAnchor="middle"
                          fontSize={fontSize - 2}
                          fontWeight={400}
                          fill={yearsFill}
                        >
                          {yearsText}
                        </text>
                      ) : null}
                      {showRegionOnWedge ? (
                        <text
                          x={cx}
                          y={regionY}
                          textAnchor="middle"
                          fontSize={regionFs}
                          fontWeight={400}
                          fontStyle="italic"
                          fill={yearsFill}
                          opacity={0.85}
                        >
                          {regionLabel}
                        </text>
                      ) : null}
                    </>
                  );
                }

                /* Names are drawn after the photos so nothing covers them. */
                labelLayer.push(
                  <g
                    key={`${s.id}-${idx}`}
                    stroke={fill}
                    strokeWidth={labelLayout.kind === "radial" ? Math.min(2.5, stableDim(labelLayout.fs * 0.3)) : 2.5}
                    strokeLinejoin="round"
                    style={{ paintOrder: "stroke" }}
                  >
                    {labelBody}
                  </g>,
                );

                if (spot) {
                  photoLayer.push({
                    key: `seg-${s.id}-${idx}`,
                    x: CX + spot.cx - spot.r,
                    y: chartCY + spot.cy - spot.r,
                    w: spot.r * 2,
                    h: spot.r * 2,
                    src: photo!,
                    focal: photoFocal,
                    zoom: photoZoom,
                    initials: initialsOf(name),
                  });
                }

                return (
                  <g key={`${s.id}-${idx}`}>
                    <path
                      d={pathD ?? ""}
                      fill={fill}
                      stroke="#d4d4d8"
                      strokeWidth={Math.min(0.6, stableDim(span * inner * 0.04))}
                      data-id={s.id}
                      data-href={slug ? `/people/${slug}` : undefined}
                      aria-label={tooltip}
                      className={slug ? "transition-colors duration-100 hover:brightness-95 cursor-pointer" : undefined}
                    />

                    {spot ? (
                      <circle cx={spot.cx} cy={spot.cy} r={spot.r + 1.5} fill="#fff" stroke="#d4d4d8" strokeWidth={0.5} />
                    ) : null}
                  </g>
                );
              })}

              {/* Era decade labels — angled along both fan edges */}
              <g style={{ pointerEvents: "none" }}>
                {/* SW edge (left) */}
                {generationEras
                  .filter(({ decade }) => decade >= 1620)
                  .map(({ gen, decade }) => {
                  const { inner, outer } = ringRadii(gen);
                  const midR = (inner + outer) / 2;
                  const angle = FAN_START - 0.03;
                  const x = midR * Math.sin(angle);
                  const y = -midR * Math.cos(angle);
                  const fontSize = gen <= 2 ? 16 : gen <= 4 ? 15 : 14;
                  return (
                    <text
                      key={`era-sw-${gen}`}
                      x={x}
                      y={y}
                      textAnchor="middle"
                      dominantBaseline="middle"
                      fontSize={fontSize}
                      fill="#57534e"
                      fontWeight={700}
                      fontStyle="normal"
                      letterSpacing={0.5}
                      transform={`rotate(-45, ${x.toFixed(1)}, ${y.toFixed(1)})`}
                    >
                      {`c.\u2009${decade}s`}
                    </text>
                  );
                })}
                {/* SE edge (right) */}
                {generationEras
                  .filter(({ decade }) => decade >= 1740)
                  .map(({ gen, decade }) => {
                  const { inner, outer } = ringRadii(gen);
                  const midR = (inner + outer) / 2;
                  const angle = FAN_END + 0.03;
                  const x = midR * Math.sin(angle);
                  const y = -midR * Math.cos(angle);
                  const fontSize = gen <= 2 ? 16 : gen <= 4 ? 15 : 14;
                  return (
                    <text
                      key={`era-se-${gen}`}
                      x={x}
                      y={y}
                      textAnchor="middle"
                      dominantBaseline="middle"
                      fontSize={fontSize}
                      fill="#57534e"
                      fontWeight={700}
                      fontStyle="normal"
                      letterSpacing={0.5}
                      transform={`rotate(45, ${x.toFixed(1)}, ${y.toFixed(1)})`}
                    >
                      {`c.\u2009${decade}s`}
                    </text>
                  );
                })}
              </g>

              {/* Root person(s): merged sibling pair sits at fan origin (0,0); others sit below inner ring. */}
              <g transform={`translate(0,${mergeRootCenters ? 0 : ROOT_FOCUS_DY})`}>
                {(() => {
                  const photoUrls = centers.map((c) => photoInfos[c.id]?.url ?? null);
                  const samePhotoUrl =
                    mergeRootCenters &&
                    Boolean(photoUrls[0]) &&
                    photoUrls.every((u) => u === photoUrls[0]);

                  if (mergeRootCenters) {
                    const photo = samePhotoUrl ? photoUrls[0]! : null;
                    const focal = photoInfos[centers[0].id]?.focal ?? ([0.5, 0.5] as [number, number]);
                    const rootZoom = photoInfos[centers[0].id]?.zoom ?? 1;
                    const ring = chartStrokeFromBirthPlace(chartPlace(centers[0]));
                    const clipR = 70;

                    const names = centers.map((c) => c.displayName ?? c.id);
                    const lastParts = names.map((n) => n.split(" ").slice(-1)[0]);
                    const sameSurname = lastParts.every((l) => l === lastParts[0]);
                    const combinedName = sameSurname
                      ? names.map((n) => n.split(" ").slice(0, -1).join(" ")).join(" & ") + " " + lastParts[0]
                      : names.join(" & ");

                    const allYears = centers.map((c) => yearRange(c)).filter(Boolean);
                    const combinedYears = allYears.join("  ·  ");
                    const birthPlace = chartPlace(centers[0]);
                    const segFill = chartFillFromBirthPlace(birthPlace);
                    const nameFill = chartNameFillForSegmentFill(segFill);
                    const yearsFill = chartYearsFillForSegmentFill(segFill);
                    const nameLines = splitName(combinedName, 14);
                    const nameFontSize = 17;
                    const yearsFontSize = 15;
                    const nameLineHeight = 22;
                    const yearsGap = 5;
                    const blockH =
                      nameLines.length * nameLineHeight + (combinedYears ? yearsFontSize + yearsGap : 0);
                    const nameY0 = -blockH / 2 + nameFontSize * 0.75;

                    return (
                      <g>
                        {photo
                          ? (() => {
                              photoLayer.push({
                                key: "root-shared",
                                x: CX - clipR,
                                y: chartCY - clipR,
                                w: clipR * 2,
                                h: clipR * 2,
                                src: photo,
                                focal,
                                zoom: rootZoom,
                                initials: centers.map((c) => initialsOf(c.displayName)[0]).join(""),
                              });
                              return null;
                            })()
                          : null}
                        <circle
                          r={ROOT_R}
                          fill={photo ? "#fff" : segFill}
                          stroke={ring}
                          strokeWidth={3}
                        />
                        {photo ? (
                          <>
                            <text
                              y={108}
                              x={0}
                              textAnchor="middle"
                              fontSize={17}
                              fontWeight={700}
                              fill="#0f172a"
                              style={{ pointerEvents: "none" }}
                            >
                              {combinedName}
                            </text>
                            {combinedYears ? (
                              <text
                                y={128}
                                x={0}
                                textAnchor="middle"
                                fontSize={15}
                                fill="#64748b"
                                style={{ pointerEvents: "none" }}
                              >
                                {combinedYears}
                              </text>
                            ) : null}
                          </>
                        ) : (
                          <g style={{ pointerEvents: "none" }}>
                            {nameLines.map((line, li) => (
                              <text
                                key={li}
                                x={0}
                                y={nameY0 + li * nameLineHeight}
                                textAnchor="middle"
                                fontSize={nameFontSize}
                                fontWeight={700}
                                fill={nameFill}
                              >
                                {line}
                              </text>
                            ))}
                            {combinedYears ? (
                              <text
                                x={0}
                                y={nameY0 + nameLines.length * nameLineHeight + yearsGap}
                                textAnchor="middle"
                                fontSize={yearsFontSize}
                                fontWeight={500}
                                fill={yearsFill}
                              >
                                {combinedYears}
                              </text>
                            ) : null}
                          </g>
                        )}
                      </g>
                    );
                  }

                  return centers.map((p, i) => {
                    const n = centers.length;
                    const step = 2 * ROOT_R + ROOT_GAP;
                    const xOff = n === 1 ? 0 : (i - (n - 1) / 2) * step;
                    const name = p.displayName ?? p.id;
                    const slug = personSlugFromPage(p.personPage);
                    const pInfo = photoInfos[p.id];
                    const photo = pInfo?.url ?? null;
                    const rootFocal = pInfo?.focal ?? ([0.5, 0.5] as [number, number]);
                    const rootZoom = pInfo?.zoom ?? 1;
                    const years = yearRange(p);
                    const ring = chartStrokeFromBirthPlace(chartPlace(p));
                    const shortName = truncateNameSmart(name, 22);
                    const photoY = photo ? 108 : 6;
                    const yearsY = photo ? 128 : 26;
                    return (
                      <g key={p.id} transform={`translate(${xOff},0)`}>
                        <circle r={ROOT_R} fill="#fff" stroke={ring} strokeWidth={3} />
                        {photo ? (() => {
                          photoLayer.push({
                            key: `root-${p.id}`,
                            x: CX + xOff - 70,
                            y: chartCY + ROOT_FOCUS_DY - 70,
                            w: 140,
                            h: 140,
                            src: photo,
                            focal: rootFocal,
                            zoom: rootZoom,
                            initials: initialsOf(name),
                          });
                          return null;
                        })() : null}
                        {slug ? (
                          <circle
                            r={ROOT_R}
                            fill="transparent"
                            data-href={`/people/${slug}`}
                            className="hover:fill-blue-100/40 cursor-pointer"
                          />
                        ) : null}
                        <text y={photoY} x={0} textAnchor="middle" fontSize={n === 2 ? 17 : 20} fontWeight={700} fill="#0f172a" style={{ pointerEvents: "none" }}>
                          {shortName}
                        </text>
                        {years ? (
                          <text y={yearsY} x={0} textAnchor="middle" fontSize={n === 2 ? 13 : 15} fill="#64748b" style={{ pointerEvents: "none" }}>
                            {years}
                          </text>
                        ) : null}
                      </g>
                    );
                  });
                })()}
              </g>
            </g>

            {/* Photo layer: foreignObject with CSS background-image (no CSS transform — avoids iOS WebKit foreignObject clipping bugs) */}
            {photoLayer.map((p) => (
              <g key={p.key} style={{ pointerEvents: "none" }}>
                {/* Initials sit underneath; the portrait covers them once it has loaded. */}
                <circle cx={p.x + p.w / 2} cy={p.y + p.h / 2} r={p.w / 2} fill="#fff" fillOpacity={0.75} />
                <text
                  x={p.x + p.w / 2}
                  y={p.y + p.h / 2}
                  textAnchor="middle"
                  dominantBaseline="central"
                  fontSize={p.w * 0.34}
                  fontWeight={600}
                  fill="#52525b"
                >
                  {p.initials}
                </text>
                <foreignObject x={p.x} y={p.y} width={p.w} height={p.h}>
                  <div style={photoBgStyle(p.src, p.focal, p.zoom)} />
                </foreignObject>
              </g>
            ))}
            <g transform={`translate(${CX},${chartCY})`} style={{ pointerEvents: "none" }}>
              {labelLayer}
            </g>
            </>);
            })()}
          </g>
        </svg>
      </div>
      <FanChartHoverCard
        svgRef={svgRef}
        people={hoverPeople}
        onOpen={() => {
          clearTimeout(urlTimerRef.current);
          writeView(generationsRef.current, zoomTransformRef.current);
        }}
      />
      <ChartLegend />
    </div>
  );
}
