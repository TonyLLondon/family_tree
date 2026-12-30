import fs from "fs";
import matter from "gray-matter";
import { repoPath } from "@/lib/paths";
import type { ResolvedSource } from "@/lib/sourceResolver";
import { sourceBrowseMeta } from "@/lib/sourceBrowseMeta";

/** Stable id for Sources index chips (single primary bucket per row). */
export type SourceBrowseCategory =
  | "census"
  | "parish-register"
  | "baptism"
  | "marriage"
  | "burial"
  | "death"
  | "birth"
  | "military"
  | "legal"
  | "newspaper"
  | "photo"
  | "book"
  | "directory"
  | "archive"
  | "web"
  | "other"
  | "tree"
  | "index"
  | "note";

/** Records first, other people's trees and our own notes last. */
export const SOURCE_CATEGORY_ORDER: SourceBrowseCategory[] = [
  "census",
  "parish-register",
  "baptism",
  "marriage",
  "burial",
  "death",
  "birth",
  "military",
  "legal",
  "newspaper",
  "photo",
  "book",
  "directory",
  "archive",
  "web",
  "other",
  "tree",
  "index",
  "note",
];

export const SOURCE_CATEGORY_LABEL: Record<SourceBrowseCategory, string> = {
  census: "Census",
  "parish-register": "Parish registers",
  baptism: "Baptism",
  marriage: "Marriage",
  burial: "Burial",
  death: "Death",
  birth: "Birth",
  military: "Military & service",
  legal: "Legal & wills",
  newspaper: "Newspapers & periodicals",
  photo: "Photographs",
  book: "Books & articles",
  directory: "Directories & lists",
  archive: "Archive files",
  web: "Web pages",
  other: "Other",
  tree: "Family trees",
  index: "Several records",
  note: "Research notes",
};

/** Folder names that mark our own searching and working papers. */
const NOTE_SLUG =
  /-search(-|$)|search-20\d\d|coverage-20\d\d|-pass-|-sweep(-20\d\d|$)|followup|url-offline|curl-mirror|footnote-url|-test$|merkblatt|extension-20\d\d|executive-summary|-memo$|connections/;
const TREE_SLUG = /(^|-)tree(-|$)|geneanet|myheritage|genealog|lineage|ancestors?-chart|parentage|geogen/;
/** Authored works whose titles mention an event without being a record of one. */
const AUTHORED_SLUG = /^(uffindell|wright-|iranica|burke-|sadre)/;

/** Folder-name rules, tried in order. An event in the name says more than the file type. */
const EVENT_RULES: [SourceBrowseCategory, RegExp][] = [
  ["census", /census|1939-register/],
  ["baptism", /baptism|christening/],
  ["marriage", /marriage|matrimoni|licence-bond/],
  ["burial", /burial|^cemet-/],
  ["death", /(^|-)(death|deces)(-|$)/],
  ["birth", /(^|-)(births?|nacimientos)(-|$)/],
  ["directory", /^guida-.*excerpt|indicateur|directory|dental-register|schematismus|almanach|nomina|victimas|exiliados|exonerados|cartilla|mujeres/],
  ["newspaper", /examiner|newspaper|newsman|chronicle|piccolo|sun-london|british-press|morning-post|advertiser|globe|reporter|wexford-people|hamshahri|kaveh|revalsche|feuille|the-day|gazzetta|(?<!london-)gazette|herald|missionary-herald|(limerick|dublin|solicitors)-journal|journal-(yverdon|morges)|-times(-|$)|obituary|leader|merthyr-express|holloway-press|free-press|-mail(-|$)|citizen(-|$)|courier|dental-digest|tjednik/],
  ["military", /army|regiment|london-gazette|royal-scots|silver-star|half-pay/],
];

/** For records named only by the people in them: the event stated in the title. */
const TITLE_RULES: [SourceBrowseCategory, RegExp][] = [
  ["baptism", /\bbaptism|\bchristening/i],
  ["marriage", /\bmarriage|\bmarried\b/i],
  ["burial", /\bburial|\bburied\b/i],
  ["death", /\bdeath\b|\bdied\b/i],
];

/** Tried after the kind the card or corpus states. */
const SUBJECT_RULES: [SourceBrowseCategory, RegExp][] = [
  ["legal", /(^|-)(will|wills|probate|naturalisation|outlawry|court|contract)(-|$)/],
  ["photo", /portrait|photo|plate|cigarette|postcard|gravestone|certi-ricordi/],
  ["archive", /^(dazd|arhinet|oesta|qdl|fo-index|irdc|loc-|saaga|russia-armenia|deeds-|its-iro|petition-)/],
  ["parish-register", /register|church-books|-entries-|quaker|^sulgen|kendal-friends|^fs-glascock/],
  ["web", /wikipedia|wiki(-|$)|-site-/],
];

const BOOK_RULES: [SourceBrowseCategory, RegExp][] = [
  ["book", /^iranica|-ch\d+$|-(1[6-9]|20)\d\d(-|$)|-[0-9a-f]{10}$|^(wikidata|navasargian|ter-hovhaneants|bbld|nypl)|vol\d|pp\d|monograph|dissertation|khatirat|encyclop/],
];

function firstMatch(rules: [SourceBrowseCategory, RegExp][], slug: string): SourceBrowseCategory | null {
  return rules.find(([, re]) => re.test(slug))?.[0] ?? null;
}

export function sourceCategorySortIndex(cat: SourceBrowseCategory): number {
  const i = SOURCE_CATEGORY_ORDER.indexOf(cat);
  return i === -1 ? SOURCE_CATEGORY_ORDER.length : i;
}

function readCorpusYaml(corpusSlug: string | null): Record<string, unknown> {
  if (!corpusSlug) return {};
  const p = repoPath("sources", "corpus", corpusSlug, "source.yaml");
  if (!fs.existsSync(p)) return {};
  try {
    return matter(`---\n${fs.readFileSync(p, "utf8")}\n---`).data as Record<string, unknown>;
  } catch {
    return {};
  }
}

/** What was saved: a PDF is treated as a publication, a web address as a web page. */
function savedForm(yaml: Record<string, unknown>): SourceBrowseCategory {
  const text = JSON.stringify(yaml).toLowerCase();
  if (text.includes(".pdf")) return "book";
  if (text.includes("http")) return "web";
  return "other";
}

/**
 * One primary category per source row for filtering: our notes and other people's
 * trees, then the event named in the folder, then the stated kind, then the subject,
 * and failing all of those the form that was saved.
 */
export function inferSourceBrowseCategory(slug: string, source: ResolvedSource): SourceBrowseCategory {
  const meta = sourceBrowseMeta(source);
  if (NOTE_SLUG.test(slug)) return "note";
  if (TREE_SLUG.test(slug)) return "tree";
  if (meta.startsWith("Index")) return "index";
  if (meta === "Note") return "note";

  const event = AUTHORED_SLUG.test(slug) ? null : firstMatch(EVENT_RULES, slug);
  if (event) return event;

  const fm = source.cardFrontmatter;
  const yaml = readCorpusYaml(source.primaryCorpusSlug);
  const stated =
    (fm?.kind as string | undefined) ??
    (fm?.source_type as string | undefined) ??
    yaml.kind ??
    yaml.source_type ??
    yaml.record_type;
  const kind = typeof stated === "string" ? stated.toLowerCase() : "";

  const mapKind: Record<string, SourceBrowseCategory> = {
    census: "census",
    "parish-register": "parish-register",
    baptism: "baptism",
    marriage: "marriage",
    burial: "burial",
    death: "death",
    birth: "birth",
    "book-chapter": "book",
    book: "book",
    periodical: "newspaper",
    newspaper: "newspaper",
    newspaper_article: "newspaper",
    social_report: "newspaper",
    "collaborative-tree": "tree",
    photo: "photo",
    image: "photo",
    scan: "photo",
    web: "web",
  };
  return (
    mapKind[kind] ??
    firstMatch(SUBJECT_RULES, slug) ??
    (AUTHORED_SLUG.test(slug) ? null : firstMatch(TITLE_RULES, source.title)) ??
    firstMatch(BOOK_RULES, slug) ??
    savedForm(yaml)
  );
}
