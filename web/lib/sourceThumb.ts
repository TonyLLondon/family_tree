import fs from "fs";
import { repoPath } from "./paths";
import { getAllSourcePageSlugs, resolveSource, type ResolvedSource } from "./sourceResolver";

export const THUMB_KEY = "thumb";

/** Repo path of the first picture of a record (a detail crop when there is one). */
function thumbPath(source: ResolvedSource): string | null {
  const first = source.facsimiles[0];
  if (!first) return null;
  const rel = first.src.replace(/^\/files\//, "").split("/").map(decodeURIComponent).join("/");
  return fs.existsSync(repoPath(rel)) ? rel : null;
}

export function sourceThumbUrl(source: ResolvedSource): string | undefined {
  const rel = thumbPath(source);
  return rel ? `/portraits/${THUMB_KEY}/${rel.split("/").map(encodeURIComponent).join("/")}` : undefined;
}

export function sourceThumbPaths(): string[] {
  const out = new Set<string>();
  for (const slug of getAllSourcePageSlugs()) {
    const source = resolveSource(slug);
    const rel = source && thumbPath(source);
    if (rel) out.add(rel);
  }
  return [...out];
}

export const GALLERY_KEY = "gallery";
/** Pictures a browser can show and sharp can read. */
export const GALLERY_IMAGE = /\.(jpe?g|jfif|png|webp|gif)$/i;
