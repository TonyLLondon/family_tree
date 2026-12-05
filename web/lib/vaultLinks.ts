import path from "path";
import { visit } from "unist-util-visit";
import type { Root } from "mdast";

/**
 * Decode percent-encoding in a vault-relative path until stable.
 * Markdown often uses `William%20Evans.jpg`; without this, `encodeURIComponent` turns `%` into `%2520`,
 * so `/files/...` no longer matches real files (notably on static hosting).
 */
function decodeVaultRelativePath(rel: string): string {
  let s = rel;
  for (let i = 0; i < 4; i++) {
    try {
      const next = decodeURIComponent(s);
      if (next === s) break;
      s = next;
    } catch {
      break;
    }
  }
  return s;
}

/** Decode a single URL path segment until stable (legacy double-encoded requests). */
export function decodeUriPathSegment(segment: string): string {
  let out = segment;
  for (let i = 0; i < 4; i++) {
    try {
      const next = decodeURIComponent(out);
      if (next === out) break;
      out = next;
    } catch {
      break;
    }
  }
  return out;
}

/** Rewrite repo-relative markdown links to site routes and `/files/...` for binaries. */
export function remarkVaultLinks(currentFileRelPosix: string) {
  return function attacher() {
    return function transformer(tree: Root) {
      visit(tree, "link", (node: { url?: string }) => {
        const url = node.url;
        if (!url) return;
        if (/^https?:\/\//i.test(url) || url.startsWith("mailto:") || url.startsWith("/")) return;
        const next = resolveVaultHref(currentFileRelPosix, url);
        if (next) node.url = next;
      });
      visit(tree, "image", (node: { url?: string }) => {
        const url = node.url;
        if (!url) return;
        if (/^https?:\/\//i.test(url) || url.startsWith("/")) return;
        const next = resolveVaultHref(currentFileRelPosix, url) ?? resolveFileOnlyHref(currentFileRelPosix, url);
        if (next) node.url = next;
      });
    };
  };
}

function toFilesUrl(relPosix: string): string {
  return `/files/${relPosix.split("/").map(encodeURIComponent).join("/")}`;
}

function resolveFileOnlyHref(currentFileRelPosix: string, raw: string): string | undefined {
  const pathPart = raw.split("#")[0] ?? raw;
  const dir = path.posix.dirname(currentFileRelPosix);
  let joined = path.posix.normalize(path.posix.join(dir, decodeVaultRelativePath(pathPart)));
  if (joined.startsWith("..")) return undefined;
  if (joined.startsWith("sources/media/")) {
    joined = joined.slice("sources/".length);
  }
  if (
    joined.startsWith("media/") ||
    joined.startsWith("archive/") ||
    (joined.startsWith("sources/corpus/") &&
      /\.(pdf|png|jpe?g|jfif|tif|tiff|webp|gif)$/i.test(joined))
  ) {
    return toFilesUrl(joined);
  }
  return undefined;
}

export function resolveVaultHref(currentFileRelPosix: string, raw: string): string | undefined {
  const [pathPartRaw, hash] = raw.split("#");
  const pathPart = pathPartRaw ?? "";
  const hashSuffix = hash ? `#${hash}` : "";
  const dir = path.posix.dirname(currentFileRelPosix);
  let joined = path.posix.normalize(path.posix.join(dir, decodeVaultRelativePath(pathPart)));
  if (joined.startsWith("..")) return undefined;

  // Corpus markdown often links `../../media/...` meaning repo-root `media/`; from
  // `sources/corpus/<slug>/` that normalizes to the bogus path `sources/media/...`.
  if (joined.startsWith("sources/media/")) {
    joined = joined.slice("sources/".length);
  }

  // `../media/...` from `sources/corpus/<slug>/` lands as `sources/corpus/media/...` — same intent as `../../media/`.
  if (joined.startsWith("sources/corpus/media/")) {
    joined = joined.slice("sources/corpus/".length);
  }

  joined = joined.replace(/\/$/, "");

  // From `sources/corpus/<slug>/`, one `../` too few often lands paths under bogus trees:
  // `../people/x.md` → `sources/corpus/people/x.md`; `../../people/x.md` → `sources/people/x.md`.
  const corpusMis = joined.match(
    /^sources\/corpus\/(people|stories|topics|sources)\/(.+)$/,
  );
  if (corpusMis) {
    const bucket = corpusMis[1]!;
    const rest = corpusMis[2]!;
    if (bucket === "people") joined = `people/${rest}`;
    else if (bucket === "stories") joined = `stories/${rest}`;
    else if (bucket === "topics") joined = `topics/${rest}`;
    else joined = `sources/${rest}`;
  } else if (joined.startsWith("sources/people/")) {
    joined = joined.slice("sources/".length);
  } else if (joined.startsWith("sources/stories/")) {
    joined = joined.slice("sources/".length);
  } else if (joined.startsWith("sources/topics/")) {
    joined = joined.slice("sources/".length);
  }

  if (joined === "index.md") return `/${hashSuffix}`;

  const mdRoute = (
    prefix: string,
    basePath: string,
    indexSlug?: string
  ): string | undefined => {
    if (!joined.startsWith(prefix) || !joined.endsWith(".md")) return undefined;
    const inner = joined.slice(prefix.length, -".md".length);
    if (indexSlug && inner === indexSlug) return `${basePath}${hashSuffix}`;
    return `${basePath}/${inner}${hashSuffix}`;
  };

  const people = mdRoute("people/", "/people");
  if (people) return people;

  const nar = mdRoute("stories/", "/stories");
  if (nar) return nar;

  if (joined.startsWith("topics/") && joined.endsWith(".md")) {
    const inner = joined.slice("topics/".length, -".md".length);
    if (inner === "index") return `/topics${hashSuffix}`;
    return `/topics/${inner}${hashSuffix}`;
  }

  if (joined.startsWith("manual/") && joined.endsWith(".md")) {
    return `/vault/manual/${joined.slice("manual/".length, -".md".length)}${hashSuffix}`;
  }

  if (joined.startsWith("research/") && joined.endsWith(".md")) {
    return `/vault/research/${joined.slice("research/".length, -".md".length)}${hashSuffix}`;
  }

  if (joined.startsWith("sources/research/") && joined.endsWith(".md")) {
    return `/vault/research/${joined.slice("sources/research/".length, -".md".length)}${hashSuffix}`;
  }

  if (joined === "sources/wishlist") {
    return `/sources/wishlist/README${hashSuffix}`;
  }

  if (
    joined.startsWith("archive/") ||
    joined.startsWith("media/") ||
    joined.startsWith("scripts/") ||
    /\.(ged|json|pdf|png|jpe?g|jfif|tif|tiff|webp|gif|xml|html|txt|yaml)$/i.test(joined)
  ) {
    return `${toFilesUrl(joined)}${hashSuffix}`;
  }

  // Corpus sibling `../<slug>/` → hub; bundle subfolders (e.g. `pages-detail/`) → `/files/…`.
  if (joined.startsWith("sources/corpus/")) {
    const rest = joined.slice("sources/corpus/".length);
    const slash = rest.indexOf("/");
    const slug = slash === -1 ? rest : rest.slice(0, slash);
    const after = slash === -1 ? "" : rest.slice(slash + 1);
    if (slug && !after) {
      return `/sources/${encodeURIComponent(slug)}${hashSuffix}`;
    }
    if (slug && after && !/\.md$/i.test(joined)) {
      return `${toFilesUrl(joined)}${hashSuffix}`;
    }
  }

  // Any other corpus markdown → source hub (not the individual file).
  if (joined.startsWith("sources/corpus/") && /\.md$/i.test(joined)) {
    const rest = joined.slice("sources/corpus/".length);
    const slug = rest.split("/")[0];
    if (slug) return `/sources/${encodeURIComponent(slug)}${hashSuffix}`;
  }

  if (joined.startsWith("sources/") && joined.endsWith(".md") && !joined.startsWith("sources/corpus/")) {
    const inner = joined.slice("sources/".length, -".md".length);
    const segments = inner.split("/").map((s) => encodeURIComponent(s));
    return `/sources/${segments.join("/")}${hashSuffix}`;
  }

  return undefined;
}
