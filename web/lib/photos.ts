import fs from "fs";
import path from "path";
import matter from "gray-matter";
import { personSlugFromPage } from "./genealogy";
import { loadFamilyTree } from "./tree";
import { repoPath, WEB_ROOT } from "./paths";
import { cropKey } from "./portraits";

/**
 * A person's portrait: a repo-relative image, with an optional focal point (0–1 normalised)
 * and zoom (> 1 crops tighter, useful for faces in group photos).
 */
export type RawPhotoEntry = string | { src: string; focal?: [number, number]; zoom?: number } | null;
export type RawPhotoMap = Record<string, RawPhotoEntry>;

/** Absolute path to `web/photo-map.json` (used by the dev focal editor API to read/write). */
export const PHOTO_MAP_PATH = path.join(WEB_ROOT, "photo-map.json");

export type PhotoInfo = { url: string; focal: [number, number]; zoom: number };

/** `photo-map.json` holds only the hand-chosen framing for each person's portrait. */
export type PhotoCrops = Record<string, { focal?: [number, number]; zoom?: number }>;

export function loadPhotoCrops(): PhotoCrops {
  if (!fs.existsSync(PHOTO_MAP_PATH)) return {};
  return JSON.parse(fs.readFileSync(PHOTO_MAP_PATH, "utf8")) as PhotoCrops;
}

let cached: { map: RawPhotoMap; at: number } | null = null;
/** Pages are re-read this often in dev; a build reads them once. */
const MAX_AGE_MS = process.env.NODE_ENV === "production" ? Infinity : 3000;

export function clearPhotoMapCache(): void {
  cached = null;
}

/** Each person's portrait is named by `portrait:` on their page; the crop comes from `photo-map.json`. */
export function loadRawPhotoMap(): RawPhotoMap {
  if (cached && Date.now() - cached.at < MAX_AGE_MS) return cached.map;
  const crops = loadPhotoCrops();
  const map: RawPhotoMap = {};
  for (const person of Object.values(loadFamilyTree().people)) {
    const slug = personSlugFromPage(person.personPage);
    if (!slug) continue;
    const page = repoPath(`people/${slug}.md`);
    if (!fs.existsSync(page)) continue;
    const src: unknown = matter(fs.readFileSync(page, "utf8")).data.portrait;
    if (typeof src === "string") map[person.id] = { src, ...crops[person.id] };
  }
  cached = { map, at: Date.now() };
  return map;
}

/** @deprecated – still used by person-page sidebar; returns bare path strings. */
export type PhotoMap = Record<string, string | null>;
export function loadPhotoMap(): PhotoMap {
  const raw = loadRawPhotoMap();
  const out: PhotoMap = {};
  for (const [k, v] of Object.entries(raw)) {
    if (v == null) out[k] = null;
    else if (typeof v === "string") out[k] = v;
    else out[k] = v.src;
  }
  return out;
}

export function parseEntry(v: RawPhotoEntry): { src: string; focal: [number, number]; zoom: number } | null {
  if (v == null) return null;
  if (typeof v === "string") return { src: v, focal: [0.5, 0.5], zoom: 1 };
  return { src: v.src, focal: v.focal ?? [0.5, 0.5], zoom: v.zoom ?? 1 };
}

/** Public URL path for a repo-relative media path (served via `/files/...`). */
export function photoPublicPath(repoRelative: string): string {
  const normalized = repoRelative.replace(/^\/+/, "");
  const segments = normalized.split("/").map(encodeURIComponent);
  return `/files/${segments.join("/")}`;
}

/**
 * Public URL for a repo-relative file with `?v=mtime` so browsers refetch after the file is replaced.
 */
export function photoRepoFilePublicUrl(repoRelative: string): string | null {
  if (typeof repoRelative !== "string") return null;
  const normalized = repoRelative.replace(/^\/+/, "");
  const abs = repoPath(normalized);
  let st: fs.Stats;
  try {
    st = fs.statSync(abs);
  } catch {
    return null;
  }
  if (!st.isFile()) return null;
  const v = Math.floor(st.mtimeMs);
  return `${photoPublicPath(normalized)}?v=${v}`;
}

export function photoUrlForPerson(personId: string): string | null {
  const rel = loadPhotoMap()[personId];
  if (rel == null || rel === "") return null;
  return photoRepoFilePublicUrl(rel);
}

export function photoInfoForPerson(personId: string): PhotoInfo | null {
  const raw = loadRawPhotoMap();
  const parsed = parseEntry(raw[personId]);
  if (!parsed) return null;
  const url = photoRepoFilePublicUrl(parsed.src);
  if (!url) return null;
  return { url, focal: parsed.focal, zoom: parsed.zoom };
}

export function focalToObjectPosition(focal: [number, number]): string {
  return `${Math.round(focal[0] * 100)}% ${Math.round(focal[1] * 100)}%`;
}

/** Build a map of person-id → { url, focal } for the chart, resolving both string and object entries. */
/**
 * Portraits for circles and square tiles. Each URL is a small face crop
 * (see `app/portraits/`), so it is shown centred and unzoomed.
 */
export function buildPhotoInfoMap(
  personIds: string[],
  opts?: { /** Skip `?v=mtime` so SSR HTML matches hydration (chart fan). */ stableUrls?: boolean },
): Record<string, PhotoInfo | null> {
  const raw = loadRawPhotoMap();
  const out: Record<string, PhotoInfo | null> = {};
  for (const id of personIds) {
    const parsed = parseEntry(raw[id]);
    if (!parsed) {
      out[id] = null;
      continue;
    }
    // Checks the file exists; the small copy keeps the same `?v=` stamp.
    const original = photoRepoFilePublicUrl(parsed.src);
    const url =
      original &&
      photoPublicPath(parsed.src).replace("/files/", `/portraits/${cropKey(parsed.focal, parsed.zoom)}/`) +
        (opts?.stableUrls ? "" : original.slice(original.indexOf("?v=")));
    if (!url) {
      out[id] = null;
      continue;
    }
    out[id] = { url, focal: [0.5, 0.5], zoom: 1 };
  }
  return out;
}
