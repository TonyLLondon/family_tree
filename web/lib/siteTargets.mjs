/**
 * Which site links lead to something. Reads the vault, so it runs only at build
 * time, in dev, and in scripts/check-markdown-links.mjs.
 */
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import remarkGfm from "remark-gfm";
import remarkParse from "remark-parse";
import { unified } from "unified";
import { visit } from "unist-util-visit";
import { fileCaption, isFileText, NOT_FOR_READERS, scanCaption } from "./fileCaption.mjs";
import { decodeVaultRelativePath, folderUrl, isFolderPath, resolveVaultHref } from "./vaultHref.mjs";

const REPO_ROOT = path.resolve(/*turbopackIgnore: true*/ path.dirname(fileURLToPath(import.meta.url)), "..", "..");

/** @param {string} rel */
const abs = (rel) => path.join(/*turbopackIgnore: true*/ REPO_ROOT, ...rel.split("/"));
/** @param {string} rel */
const isFile = (rel) => fs.statSync(abs(rel), { throwIfNoEntry: false })?.isFile() ?? false;
/** @param {string} rel */
const isDir = (rel) => fs.statSync(abs(rel), { throwIfNoEntry: false })?.isDirectory() ?? false;

/** Notes under sources/ that have no page. */
export const UNPUBLISHED_SOURCES = new Set(["corpus-bibliography", "master-source-list", "legacy-index"]);
/** Planning files under people/. */
export const UNPUBLISHED_PEOPLE = new Set(["ancestor-coverage-list", "person-pages-extension-plan"]);

/** @typedef {{ name: string, rel: string }} Entry */

/**
 * Files and non-empty subfolders of a folder, in reading order; null when it is
 * missing or holds nothing to show.
 * @param {string} rel
 * @returns {{ files: Entry[], folders: Entry[] } | null}
 */
export function listFolder(rel) {
  if (!isDir(rel)) return null;
  /** @type {Entry[]} */
  const files = [];
  /** @type {Entry[]} */
  const folders = [];
  for (const ent of fs.readdirSync(abs(rel), { withFileTypes: true })) {
    if (ent.name.startsWith(".") || (ent.isFile() && NOT_FOR_READERS.test(ent.name))) continue;
    const entry = { name: ent.name, rel: `${rel}/${ent.name}` };
    if (ent.isFile()) files.push(entry);
    else if (ent.isDirectory() && isFolderPath(entry.rel) && listFolder(entry.rel)) folders.push(entry);
  }
  if (!files.length && !folders.length) return null;
  /** @param {Entry} a @param {Entry} b */
  const byName = (a, b) => a.name.localeCompare(b.name, "en", { numeric: true });
  // Letters read in date order; everything else follows by name.
  /** @param {Entry} e */
  const date = (e) => scanCaption(e.rel)?.date ?? "9999";
  return {
    files: files.sort((a, b) => date(a).localeCompare(date(b)) || byName(a, b)),
    folders: folders.sort(byName),
  };
}

/**
 * A folder's files with exact copies left out: of two the same, the one with the
 * fuller caption stays, and a copy that is also in a subfolder shows only there.
 * @param {{ files: Entry[], folders: Entry[] }} list
 * @returns {Entry[]}
 */
export function withoutCopies(list) {
  /** @param {{ files: Entry[], folders: Entry[] } | null} l @returns {Entry[]} */
  const under = (l) => (l ? [...l.files, ...l.folders.flatMap((f) => under(listFolder(f.rel)))] : []);
  const inside = list.folders.flatMap((f) => under(listFolder(f.rel)));

  // Only files of the same size can be copies, so few need reading.
  /** @type {Map<number, Entry[]>} */
  const bySize = new Map();
  for (const f of [...inside, ...list.files]) {
    const size = fs.statSync(abs(f.rel)).size;
    bySize.set(size, [...(bySize.get(size) ?? []), f]);
  }
  const here = new Set(list.files);
  /** @type {Set<Entry>} */
  const copies = new Set();
  for (const same of bySize.values()) {
    if (same.length < 2) continue;
    /** @type {Map<string, Entry>} */
    const kept = new Map();
    for (const f of same) {
      const hash = createHash("sha1").update(fs.readFileSync(abs(f.rel))).digest("hex");
      const other = kept.get(hash);
      if (!other) kept.set(hash, f);
      else if (here.has(f) && here.has(other) && fileCaption(f.rel).length > fileCaption(other.rel).length) {
        copies.add(other);
        kept.set(hash, f);
      } else copies.add(f);
    }
  }
  return list.files.filter((f) => !copies.has(f));
}

/** @param {string} slug */
function personIsPublished(slug) {
  if (UNPUBLISHED_PEOPLE.has(slug) || !isFile(`people/${slug}.md`)) return false;
  const front = fs.readFileSync(abs(`people/${slug}.md`), "utf8").match(/^---\n([\s\S]*?)\n---/)?.[1] ?? "";
  return !/^published:\s*false\s*$/m.test(front);
}

/**
 * True when a folder has something the live site can show. PDFs stay on the
 * research machine, so a folder of PDFs alone does not count.
 * @param {string} rel
 * @returns {boolean}
 */
export function folderIsServed(rel) {
  const list = listFolder(rel);
  return !!list && (list.files.some((f) => !/\.(pdf|lcpdf)$/i.test(f.name)) || list.folders.some((f) => folderIsServed(f.rel)));
}

/**
 * Repo path a relative link names, exactly as written.
 * @param {string} filePath
 * @param {string} raw
 */
export function linkedPath(filePath, raw) {
  const rel = decodeVaultRelativePath(raw.split("#")[0]);
  return path.posix.normalize(path.posix.join(path.posix.dirname(filePath), rel)).replace(/\/$/, "");
}

/** @param {string} rel */
export const vaultPathExists = (rel) => fs.existsSync(abs(rel));

/** @type {Map<string, boolean>} */
const known = new Map();

/**
 * True when a site URL (from resolveVaultHref, or written as `/…`) opens a page
 * or file. Folders are checked in vaultLinksIn, which knows their real path.
 * @param {string} url
 */
export function siteTargetExists(url) {
  const pathname = url.split(/[?#]/)[0].replace(/(.)\/$/, "$1");
  if (process.env.NODE_ENV === "development") return check(pathname);
  let ok = known.get(pathname);
  if (ok === undefined) known.set(pathname, (ok = check(pathname)));
  return ok;
}

/** @param {string} pathname */
function check(pathname) {
  let p;
  try {
    p = decodeURIComponent(pathname);
  } catch {
    return false;
  }
  if (p.split("/").includes("..")) return false;
  if (/^\/(|people|stories|topics|sources|corpus|chart|chart\/pedigree|map|map\/london)$/.test(p)) return true;
  const [, section, ...rest] = p.split("/");
  const tail = rest.join("/");
  switch (section) {
    case "people":
      return personIsPublished(tail);
    case "stories":
    case "topics":
      return isFile(`${section}/${tail}.md`);
    case "corpus":
    case "sources":
      if (UNPUBLISHED_SOURCES.has(tail)) return false;
      if (rest.length === 1 && isDir(`sources/corpus/${tail}`)) return true;
      return rest[0] !== "corpus" && isFile(`sources/${tail}.md`);
    case "vault":
      return /^(research|manual)\//.test(tail) && isFile(`${tail}.md`);
    case "view":
    case "files":
      // Only these are copied to the live site (scripts/copy-static-files.mjs).
      return (/^(media|sources\/corpus)\//.test(tail) || tail === "family-tree.json") && isFile(tail);
    default:
      return false;
  }
}

/**
 * Every link and picture in a markdown file, with where it leads.
 * `target` is undefined when nothing on the site answers it.
 * @typedef {{ node: any, kind: "link" | "image", raw: string, text: string, target: string | undefined, folder?: string }} VaultLink
 * @param {string} content
 * @param {string} filePath repo-relative, POSIX slashes
 * @returns {VaultLink[]}
 */
export function vaultLinksIn(content, filePath) {
  /** @type {VaultLink[]} */
  const out = [];
  const tree = unified().use(remarkParse).use(remarkGfm).parse(content);
  visit(tree, ["link", "image"], (/** @type {any} */ node) => {
    const raw = node.url;
    if (!raw || /^([a-z][a-z0-9+.-]*:|#|\/\/)/i.test(raw)) return;
    const url = raw.startsWith("/") ? raw : resolveVaultHref(filePath, raw);
    let text = "";
    visit(node, (/** @type {any} */ n) => {
      if (typeof n.value === "string") text += n.value;
    });
    /** @type {VaultLink} */
    const link = { node, kind: node.type, raw, text: text || node.alt || "", target: undefined };
    if (url?.startsWith("/folder/")) {
      const folder = folderFor(filePath, raw);
      if (folder && folderIsServed(folder)) {
        link.target = url;
        link.folder = folder;
      }
    } else if (url && siteTargetExists(url)) {
      link.target = url;
    }
    out.push(link);
  });
  return out;
}

/**
 * Repo path of the folder a relative link names.
 * @param {string} filePath
 * @param {string} raw
 */
function folderFor(filePath, raw) {
  const wanted = resolveVaultHref(filePath, raw)?.split("#")[0];
  const joined = linkedPath(filePath, raw);
  // Links from a corpus bundle may be one `../` short; resolveVaultHref allows that.
  return [joined, joined.replace(/^sources\/(corpus\/)?(?=media\/)/, "")].find((p) => folderUrl(p) === wanted);
}

/** @param {string} rel */
function markdownTitle(rel) {
  if (!isFile(rel)) return undefined;
  const text = fs.readFileSync(abs(rel), "utf8");
  const front = text.match(/^---\r?\n([\s\S]*?)\r?\n---/)?.[1] ?? "";
  const field = (/** @type {string} */ name) => front.match(new RegExp(`^${name}:\\s*["']?(.+?)["']?\\s*$`, "m"))?.[1];
  return (rel.startsWith("people/") && field("name")) || field("title") || text.match(/^#\s+(.+?)\s*$/m)?.[1];
}

/**
 * Title of the page or file behind a site URL, for links whose text is a path.
 * @param {string} url
 */
function targetTitle(url) {
  const [, section, ...rest] = decodeURIComponent(url.split(/[?#]/)[0]).split("/");
  const tail = rest.join("/");
  if (!tail) return undefined;
  if (section === "vault") return markdownTitle(`${tail}.md`);
  if (section === "files" || section === "folder") return fileCaption(tail);
  if (section === "view") return /^(extracted\.|source\.yaml$)/.test(rest[rest.length - 1]) ? fileCaption(tail) : markdownTitle(tail) ?? fileCaption(tail);
  return (
    markdownTitle(`${section}/${tail}.md`) ??
    (section === "sources"
      ? sourceYamlTitle(tail) ?? markdownTitle(`sources/corpus/${tail}/reference.md`) ?? fileCaption(tail)
      : undefined)
  );
}

/** @param {string} slug */
function sourceYamlTitle(slug) {
  const rel = `sources/corpus/${slug}/source.yaml`;
  return isFile(rel) ? fs.readFileSync(abs(rel), "utf8").match(/^title:\s*["']?([^|>].*?)["']?\s*$/m)?.[1] : undefined;
}

/**
 * Markdown ready to show on a page. Dead links are reduced to their text and
 * missing pictures removed, so a page never offers something that only works on
 * the research machine. Links whose text is a file path get the target's title.
 * @param {string} content
 * @param {string} filePath
 * @returns {string}
 */
export function readerMarkdown(content, filePath) {
  const links = vaultLinksIn(content, filePath.replace(/\\/g, "/"));
  // A missing picture inside a link has to go first: do pictures, then links.
  const missing = links.filter((l) => l.kind === "image" && !l.target);
  if (missing.length) {
    return readerMarkdown(replaceSpans(content, missing.map(({ node }) => [node, node, ""])), filePath);
  }
  /** @type {[any, any, string][]} */
  const edits = [];
  for (const { node, kind, target, text } of links) {
    const kids = node.children ?? [];
    if (kind === "image" || !kids.length) continue;
    const first = kids[0];
    const last = kids[kids.length - 1];
    if (!target) {
      edits.push([node, node, content.slice(first.position.start.offset, last.position.end.offset)]);
    } else if (isFileText(text, decodeURIComponent(target.split(/[?#]/)[0]))) {
      const title = targetTitle(target);
      if (title) edits.push([first, last, title.replace(/[\\[\]*_`|<>]/g, "\\$&")]);
    }
  }
  return replaceSpans(content, edits);
}

/**
 * Replace the text from one node's start to another's end, for spans that do not overlap.
 * @param {string} content
 * @param {[any, any, string][]} edits
 */
function replaceSpans(content, edits) {
  let out = content;
  // From the end, so earlier offsets stay right.
  for (const [from, to, text] of edits.sort((a, b) => b[0].position.start.offset - a[0].position.start.offset)) {
    out = out.slice(0, from.position.start.offset) + text + out.slice(to.position.end.offset);
  }
  return out;
}

/** @param {string} dir @returns {string[]} */
function markdownUnder(dir) {
  if (!isDir(dir)) return [];
  return fs
    .readdirSync(abs(dir), { withFileTypes: true, recursive: true })
    .filter((e) => e.isFile() && e.name.endsWith(".md"))
    .map((e) => path.relative(REPO_ROOT, path.join(e.parentPath, e.name)).split(path.sep).join("/"));
}

/** Machine extracts and captures: their links are the source's own. */
const MACHINE_TEXT = /\/(extracted\.[^/]*|mirror[^/]*|transcription\.marker.*)$/;

/** @param {string} file */
function hasPage(file) {
  const [section, name] = [file.split("/")[0], file.replace(/\.md$/, "").split("/").slice(1).join("/")];
  if (section === "people") return personIsPublished(name);
  return section !== "sources" || !UNPUBLISHED_SOURCES.has(name);
}

/** Hand-written markdown the site shows. */
export function siteMarkdownFiles() {
  return ["people", "stories", "topics", "sources", "research"]
    .flatMap(markdownUnder)
    .filter((f) => !MACHINE_TEXT.test(f) && hasPage(f))
    .sort();
}

/**
 * Links written as `href` in the person timelines.
 * @returns {{ file: string, href: string }[]}
 */
export function timelineLinks() {
  return fs
    .readdirSync(abs("people"))
    .filter((n) => n.endsWith(".timeline.json"))
    .flatMap((n) =>
      JSON.parse(readVaultText(`people/${n}`)).events.flatMap((/** @type {any} */ e) =>
        e.href?.startsWith("/") ? [{ file: `people/${n}`, href: e.href }] : [],
      ),
    );
}

/** @param {string} rel */
export const readVaultText = (rel) => fs.readFileSync(abs(rel), "utf8");

/** @typedef {{ rel: string, title: string }} LinkedFolder */

/** @type {Map<string, LinkedFolder> | undefined} */
let folders;

/**
 * Folders the site links to, and the folders inside them, by gallery URL.
 * The title is the first link text that reads like a name.
 * @returns {Map<string, LinkedFolder>}
 */
export function linkedFolders() {
  if (folders && process.env.NODE_ENV !== "development") return folders;
  const found = new Map();
  /** @param {string} rel @param {string} title */
  const add = (rel, title) => {
    const url = folderUrl(rel);
    const name = !/^[A-Z][^/_]*$/.test(title) ? "" : title;
    const seen = found.get(url);
    if (seen) {
      seen.title ||= name;
      return;
    }
    found.set(url, { rel, title: name });
    for (const sub of listFolder(rel)?.folders ?? []) add(sub.rel, "");
  };
  for (const file of siteMarkdownFiles()) {
    const text = readVaultText(file);
    for (const l of vaultLinksIn(text, file)) if (l.folder) add(l.folder, l.text);
  }
  return (folders = found);
}
