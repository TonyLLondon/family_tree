/**
 * Vault path → site URL rules, shared by the site (vaultLinks.ts) and the
 * pre-build link check (scripts/check-markdown-links.mjs).
 */
import path from "node:path";

/**
 * Decode percent-encoding in a vault-relative path until stable.
 * Markdown often uses `William%20Evans.jpg`; without this, `encodeURIComponent` turns `%` into `%2520`,
 * so `/files/...` no longer matches real files (notably on static hosting).
 * @param {string} rel
 */
export function decodeVaultRelativePath(rel) {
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

/** @param {string} relPosix */
export function toFilesUrl(relPosix) {
  return `/files/${relPosix.split("/").map(encodeURIComponent).join("/")}`;
}

/**
 * A folder of evidence files: under `media/`, or inside a corpus bundle.
 * The bundle folder itself has its own source page.
 * @param {string} relPosix
 */
export function isFolderPath(relPosix) {
  return (
    /^(media\/.|sources\/corpus\/[^/]+\/.)/.test(relPosix) &&
    !/\.[A-Za-z0-9]{1,5}$/.test(relPosix)
  );
}

/**
 * Gallery page of a folder. Spaces, `&` and accents become `-`, so the address
 * is the same on every host.
 * @param {string} relPosix
 */
export function folderUrl(relPosix) {
  const slug = relPosix
    .split("/")
    .map((s) => s.normalize("NFC").replace(/[^A-Za-z0-9._-]+/g, "-"))
    .join("/");
  return `/folder/${slug}`;
}

/**
 * Site URL for a markdown link written in `currentFileRelPosix`, or undefined when
 * the target has no page. Does not check that the target exists: see siteTargets.mjs.
 * @param {string} currentFileRelPosix
 * @param {string} raw
 * @returns {string | undefined}
 */
export function resolveVaultHref(currentFileRelPosix, raw) {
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
    const bucket = corpusMis[1];
    const rest = corpusMis[2];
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

  if (joined === "topics/index.md") return `/topics${hashSuffix}`;
  if (/^(people|stories|topics|sources)$/.test(joined)) return `/${joined}`;
  if (joined === "sources/corpus") return "/sources";

  /** @param {string} prefix @param {string} basePath */
  const mdRoute = (prefix, basePath) => {
    if (!joined.startsWith(prefix) || !joined.endsWith(".md")) return undefined;
    const inner = joined.slice(prefix.length, -".md".length);
    return `${basePath}/${inner}${hashSuffix}`;
  };

  const people = mdRoute("people/", "/people");
  if (people) return people;

  const nar = mdRoute("stories/", "/stories");
  if (nar) return nar;

  const topics = mdRoute("topics/", "/topics");
  if (topics) return topics;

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

  if (isFolderPath(joined)) return folderUrl(joined);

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
