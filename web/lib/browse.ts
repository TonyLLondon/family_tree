import fs from "fs";
import path from "path";
import { readMarkdownFile as readMd, getStorySlugs } from "./content";
import { repoPath } from "./paths";
import { photoPublicPath } from "./photos";
import {
  readScrollySidecar,
  resolveScrapbookPages,
  resolveScrollySteps,
} from "./scrollytelling";

/** Strip inline markdown formatting from a plain-text string. */
export function stripInlineMarkdown(s: string): string {
  return s
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/__([^_]+)__/g, "$1")
    .replace(/_([^_]+)_/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\s+/g, " ")
    .trim();
}

/** First markdown H1 line in body (after frontmatter), with inline formatting stripped. */
export function extractFirstHeading(markdownBody: string): string | null {
  const lines = markdownBody.split(/\r?\n/);
  for (const line of lines) {
    const m = line.match(/^#\s+(.+)$/);
    if (m) return stripInlineMarkdown(m[1].trim());
  }
  return null;
}

/** Strip noise from machine extracts for card snippets. */
export function sanitizeCardSnippet(s: string): string {
  return s
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/!\[[^\]]*\]\((?:[^()]|\([^()]*\))*\)/g, " ")
    .replace(/\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?:[^()]|\([^()]*\))*\)/g, "$1")
    .replace(/<(https?:[^>]+)>/g, "$1")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/`[^`]+`/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** First paragraph of prose (skips headings, lists, empty lines). */
export function extractBlurb(markdownBody: string, maxLen = 220): string {
  const lines = markdownBody.split(/\r?\n/);
  const buf: string[] = [];
  let inFence = false;
  for (const line of lines) {
    if (line.trim().startsWith("```")) {
      inFence = !inFence;
      continue;
    }
    if (inFence) continue;
    const t = line.trim();
    if (!t || t.startsWith("#") || t.startsWith("|") || t.startsWith("- ") || t.startsWith("* ")) continue;
    if (/^[-*_]{3,}$/.test(t)) continue;
    if (/^<!--/.test(t) || /-->$/.test(t)) continue;
    buf.push(t);
    if (sanitizeCardSnippet(buf.join(" ")).length >= maxLen) break;
  }
  let s = sanitizeCardSnippet(buf.join(" "));
  if (s.length > maxLen) s = s.slice(0, maxLen - 1).trimEnd() + "…";
  return s;
}

const SMALL = new Set(["a", "an", "the", "and", "or", "of", "in", "on", "at", "to", "for", "de", "la", "le", "von", "van", "da"]);

/** Human-readable title from a slug (kebab-case). */
export function titleFromSlug(slug: string): string {
  return slug
    .split(/[-_/]+/)
    .filter(Boolean)
    .map((w, i) => {
      const lower = w.toLowerCase();
      if (i > 0 && SMALL.has(lower)) return lower;
      if (/^i\d+$/i.test(w)) return w.toUpperCase();
      if (lower === "nypl") return "NYPL";
      if (lower === "uk") return "UK";
      if (lower === "wwii" || lower === "ww2") return "WWII";
      return w.charAt(0).toUpperCase() + w.slice(1).toLowerCase();
    })
    .join(" ");
}

export function readSourceCardTitle(segments: string[]): { title: string; blurb: string } {
  if (segments.length === 0) return { title: "Source", blurb: "" };
  const file = `${segments[segments.length - 1]}.md`;
  const dirs = segments.slice(0, -1);
  const abs = dirs.length ? repoPath("sources", ...dirs, file) : repoPath("sources", file);
  if (!fs.existsSync(abs)) {
    return { title: titleFromSlug(segments[segments.length - 1] ?? ""), blurb: segments.join(" · ") };
  }
  const parsed = readMd(abs);
  const h1 = extractFirstHeading(parsed.content);
  const title = h1 ?? titleFromSlug(segments[segments.length - 1] ?? "source");
  const blurb = extractBlurb(parsed.content);
  return { title, blurb };
}

/** Extract the first image reference from body text.
 *  Prefers `![alt](path)` syntax; falls back to `[label](path.jpg)` links. */
export function extractFirstImage(markdownBody: string): string | null {
  const explicit = markdownBody.match(/!\[[^\]]*\]\(([^)]+)\)/);
  if (explicit) return explicit[1];
  const linkImg = markdownBody.match(/\[[^\]]*\]\(([^)]+\.(?:jpe?g|png|gif|webp|jfif)(?:\?[^)]*)?)\)/i);
  return linkImg ? linkImg[1] : null;
}

/**
 * An article's relative picture link as a repo path, or null if it leaves the repo.
 * Plain string work: `path.resolve` on a runtime value makes the build trace the whole project.
 */
function repoRelative(folder: string, link: string): string | null {
  const rel = path.posix.normalize(`${folder}/${decodeURIComponent(link)}`);
  return rel.startsWith("..") ? null : rel;
}

export function readTopicCard(slug: string): {
  title: string;
  blurb: string;
  heroImage: string | null;
  heroFocal?: [number, number];
  credit?: string;
} {
  const abs = repoPath("topics", `${slug}.md`);
  if (!fs.existsSync(abs)) return { title: titleFromSlug(slug), blurb: "", heroImage: null };
  const parsed = readMd(abs);
  const h1 = extractFirstHeading(parsed.content);
  const rawImg = extractFirstImage(parsed.content);
  const heroImage = rawImg ? repoRelative("topics", rawImg) : null;
  // A card picture chosen in frontmatter wins over the first picture in the article.
  const { card_image, card_focal, card_credit } = parsed.data;
  return {
    title: h1 ?? titleFromSlug(slug),
    blurb: extractBlurb(parsed.content),
    heroImage: typeof card_image === "string" ? card_image : heroImage,
    heroFocal: Array.isArray(card_focal) ? (card_focal as [number, number]) : undefined,
    credit: typeof card_credit === "string" ? card_credit : undefined,
  };
}

export function readStoryCard(slug: string): { title: string; blurb: string; heroImage: string | null } {
  const abs = repoPath("stories", `${slug}.md`);
  if (!fs.existsSync(abs)) return { title: titleFromSlug(slug), blurb: "", heroImage: null };
  const parsed = readMd(abs);
  const h1 = extractFirstHeading(parsed.content);
  const rawImg = extractFirstImage(parsed.content);
  const heroImage = rawImg ? repoRelative("stories", rawImg) : null;
  return { title: h1 ?? titleFromSlug(slug), blurb: extractBlurb(parsed.content), heroImage };
}

export function readCorpusCard(slug: string): { title: string; blurb: string } {
  const base = repoPath("sources", "corpus", slug);
  if (!fs.existsSync(base)) return { title: titleFromSlug(slug), blurb: "" };
  const candidates = ["reference.md", "README.md", "extracted.web.md", "extracted.pdf.md"];
  for (const name of candidates) {
    const p = path.join(/*turbopackIgnore: true*/ base, name);
    if (fs.existsSync(p)) {
      const parsed = readMd(p);
      const h1 = extractFirstHeading(parsed.content);
      const blurb = extractBlurb(parsed.content);
      if (h1 || blurb) return { title: h1 ?? titleFromSlug(slug), blurb };
    }
  }
  return { title: titleFromSlug(slug), blurb: "" };
}

export function readVaultIndexCard(): { title: string; blurb: string } {
  const abs = repoPath("index.md");
  if (!fs.existsSync(abs)) return { title: "Vault home", blurb: "" };
  const parsed = readMd(abs);
  const h1 = extractFirstHeading(parsed.content);
  return { title: h1 ?? "Vault home", blurb: extractBlurb(parsed.content) };
}

export function readResearchOrManualCard(
  kind: "research" | "manual",
  segments: string[]
): { title: string; blurb: string } {
  if (segments.length === 0) return { title: kind === "research" ? "Research" : "Manual", blurb: "" };
  const abs = path.join(/*turbopackIgnore: true*/ repoPath(kind), ...segments) + ".md";
  if (!fs.existsSync(abs)) {
    return { title: titleFromSlug(segments[segments.length - 1] ?? ""), blurb: segments.join(" / ") };
  }
  const parsed = readMd(abs);
  const h1 = extractFirstHeading(parsed.content);
  return { title: h1 ?? titleFromSlug(segments[segments.length - 1] ?? ""), blurb: extractBlurb(parsed.content) };
}

export interface StoryCardInfo {
  slug: string;
  title: string;
  subtitle: string;
  era: string;
  blurb: string;
  heroImage: string | null;
  heroFocal?: [number, number];
  href: string;
}

export function buildAllStoryCards(): StoryCardInfo[] {
  const slugs = getStorySlugs();
  return slugs.map((slug) => {
    const sidecar = readScrollySidecar(slug);
    const { title: mdTitle, blurb, heroImage: mdHero } = readStoryCard(slug);

    if (sidecar) {
      const resolved = resolveScrollySteps(sidecar);
      const firstStep = resolved[0];
      const scrapbookCover = resolveScrapbookPages(sidecar)[0];
      const heroImage = sidecar.hero.image
        ? photoPublicPath(sidecar.hero.image)
        : firstStep?.media.src ?? scrapbookCover?.image ?? null;
      const heroFocal = sidecar.hero.image
        ? sidecar.hero.focal
        : firstStep?.media.focal;
      return {
        slug,
        title: sidecar.hero.title,
        subtitle: sidecar.hero.subtitle,
        era: sidecar.hero.era,
        blurb,
        heroImage,
        heroFocal,
        href: `/stories/${encodeURIComponent(slug)}`,
      };
    }

    return {
      slug,
      title: mdTitle,
      subtitle: "",
      era: "",
      blurb,
      heroImage: mdHero ? photoPublicPath(mdHero) : null,
      href: `/stories/${encodeURIComponent(slug)}`,
    };
  });
}
