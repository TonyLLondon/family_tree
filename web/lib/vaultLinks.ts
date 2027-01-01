import path from "path";
import { visit } from "unist-util-visit";
import type { Root } from "mdast";
import { decodeVaultRelativePath, resolveVaultHref, toFilesUrl } from "./vaultHref.mjs";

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
