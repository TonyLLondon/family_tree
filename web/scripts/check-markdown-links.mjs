#!/usr/bin/env node
/**
 * Pre-build: check every internal link in the hand-written markdown the site shows
 * (people, stories, topics, sources, research) and the person timelines. Machine extracts are skipped.
 *
 * Fails when a link names a file that is not in the vault, or a folder that has
 * nothing to show on the live site (a folder of PDFs, or an empty one).
 * Links to files that exist but have no page (policies, scripts, unpublished
 * people) pass: the site shows them as plain text.
 *
 * Also fails when a person, topic or story page shows a code: a tree number, a
 * record database id, a repo path or a script name; and when a file in a
 * picture folder would be captioned with its scan code.
 *
 * Run: node web/scripts/check-markdown-links.mjs
 */
import { captionIsCode, codeInProse, fileCaption } from "../lib/fileCaption.mjs";
import { isFolderPath } from "../lib/vaultHref.mjs";
import {
  linkedFolders,
  linkedPath,
  listFolder,
  readVaultText,
  siteMarkdownFiles,
  siteTargetExists,
  timelineLinks,
  vaultLinksIn,
  vaultPathExists,
} from "../lib/siteTargets.mjs";

/** Kept out of git, so absent on Vercel (.gitignore, policies/originals-retention.md). */
const LOCAL_ONLY =
  /^(archive|manual|media\/originals)(\/|$)|^sources\/corpus\/tehran-gazette-vol01-issues-001-130\/pages-png\/|\.(pdf|lcpdf)$/i;

/** A repo path as link text reads as a file name, not as prose. */
const PATH_AS_TEXT = /^(people|sources)\/\S+\.md$/i;

/** Pages written for readers; sources/ and research/ may quote codes. */
const READER_PAGE = /^(people|topics|stories)\//;

const errors = [];
const files = siteMarkdownFiles();
for (const file of files) {
  const text = readVaultText(file);
  if (READER_PAGE.test(file)) {
    let fenced = false;
    const lines = text.split(/\r?\n/);
    const body = lines[0] === "---" ? lines.indexOf("---", 1) + 1 : 0;
    for (let i = body; i < lines.length; i++) {
      if (/^\s*(```|~~~)/.test(lines[i])) fenced = !fenced;
      const code = fenced ? undefined : codeInProse(lines[i]);
      if (code) errors.push(`${file}:${i + 1}: code shown to readers: ${code}`);
    }
  }
  for (const link of vaultLinksIn(text, file)) {
    const at = `${file}:${link.node.position.start.line}`;
    if (/\/reference\.md$/.test(file) && PATH_AS_TEXT.test(link.text.trim())) {
      errors.push(`${at}: link text must not look like a repo path ending in .md: "${link.text}"`);
    }
    if (link.target) continue;
    const rel = link.raw.startsWith("/") ? link.raw : linkedPath(file, link.raw);
    if (isFolderPath(rel)) {
      errors.push(`${at}: folder has nothing to show on the site: ${link.raw}`);
    } else if (!LOCAL_ONLY.test(rel) && !vaultPathExists(rel) && !siteTargetExists(link.raw)) {
      errors.push(`${at}: broken link ${link.raw}`);
    }
  }
}

for (const { file, href } of timelineLinks()) {
  if (!siteTargetExists(href)) errors.push(`${file}: broken link ${href}`);
}

for (const { rel } of linkedFolders().values()) {
  for (const f of listFolder(rel)?.files ?? []) {
    if (captionIsCode(f.rel)) {
      errors.push(`${f.rel}: picture caption is a scan code, "${fileCaption(f.rel)}": add it to READ in web/lib/fileCaption.mjs`);
    }
  }
}

if (errors.length) {
  console.error(`check-markdown-links: ${errors.length} issue(s)\n`);
  for (const e of errors) console.error(e);
  process.exit(1);
}
console.log(`check-markdown-links: OK (${files.length} markdown files)`);
