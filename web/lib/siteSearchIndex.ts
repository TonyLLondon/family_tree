import type { BrowseItem } from "@/components/BrowseGrid";
import {
  getManualSegmentLists,
  getStorySlugs,
  getPeopleSlugs,
  getResearchSegmentLists,
  getSourceSegmentLists,
  getTopicSlugs,
} from "@/lib/content";
import {
  readStoryCard,
  readResearchOrManualCard,
  readSourceCardTitle,
  readTopicCard,
  readVaultIndexCard,
  titleFromSlug,
} from "@/lib/browse";
import { getPersonBySlug, loadFamilyTree } from "@/lib/tree";
import { formatDate } from "@/lib/dates";
import { buildRelations } from "@/lib/relationship";
import { readerSummary } from "@/lib/readerSummary";
import { getAllSourcePageSlugs, resolveSource } from "@/lib/sourceResolver";

const CATEGORY_ORDER = [
  "Home",
  "Chart",
  "Person",
  "Story",
  "Topic",
  "Source",
  "Research",
  "Manual",
] as const;

function categoryRank(meta?: string): number {
  const i = CATEGORY_ORDER.indexOf((meta ?? "") as (typeof CATEGORY_ORDER)[number]);
  return i === -1 ? 100 : i;
}

/** All browsable vault routes in one list for the home-page master search. */
export function getSiteSearchItems(): BrowseItem[] {
  const tree = loadFamilyTree();
  const items: BrowseItem[] = [];
  const relations = buildRelations(tree);

  const { title: homeTitle, blurb: homeBlurb } = readVaultIndexCard();
  items.push({
    id: "home:index",
    title: homeTitle,
    subtitle: homeBlurb || undefined,
    href: "/",
    meta: "Home",
  });

  for (const slug of getPeopleSlugs()) {
    const p = getPersonBySlug(tree, slug);
    const title = p?.displayName ?? titleFromSlug(slug);
    const relation = p ? relations.get(p.id) : undefined;
    const facts: string[] = [];
    if (p?.birthDate) facts.push(`b. ${formatDate(p.birthDate)}`);
    if (p?.deathDate) facts.push(`d. ${formatDate(p.deathDate)}`);
    if (p?.birthPlace && !p?.deathDate) facts.push(p.birthPlace);
    const subtitle = [relation?.text, facts.join(" · ")].filter(Boolean).join(" — ") || undefined;
    items.push({
      id: `person:${slug}`,
      title,
      subtitle,
      href: `/people/${encodeURIComponent(slug)}`,
      meta: "Person",
    });
  }

  for (const slug of getStorySlugs()) {
    const { title, blurb } = readStoryCard(slug);
    items.push({
      id: `story:${slug}`,
      title,
      subtitle: blurb || undefined,
      href: `/stories/${encodeURIComponent(slug)}`,
      meta: "Story",
    });
  }

  for (const slug of getTopicSlugs()) {
    if (slug === "index") continue;
    const { title, blurb } = readTopicCard(slug);
    items.push({
      id: `topic:${slug}`,
      title,
      subtitle: blurb || undefined,
      href: `/topics/${encodeURIComponent(slug)}`,
      meta: "Topic",
    });
  }

  const seenSourceHrefs = new Set<string>();

  for (const slug of getAllSourcePageSlugs()) {
    const source = resolveSource(slug);
    if (!source) continue;
    const href = `/sources/${encodeURIComponent(slug)}`;
    if (seenSourceHrefs.has(href)) continue;
    seenSourceHrefs.add(href);
    items.push({
      id: `source:${href}`,
      title: source.title,
      subtitle: readerSummary(source.blurb),
      href,
      meta: "Source",
    });
  }

  for (const segs of getSourceSegmentLists()) {
    if (segs.length < 2) continue;
    const { title, blurb } = readSourceCardTitle(segs);
    const href = `/sources/${segs.map(encodeURIComponent).join("/")}`;
    if (seenSourceHrefs.has(href)) continue;
    seenSourceHrefs.add(href);
    items.push({
      id: `source:${href}`,
      title,
      subtitle: readerSummary(blurb),
      href,
      meta: "Source",
    });
  }

  for (const segs of getResearchSegmentLists()) {
    const { title, blurb } = readResearchOrManualCard("research", segs);
    const href = `/vault/research/${segs.map(encodeURIComponent).join("/")}`;
    items.push({
      id: `research:${href}`,
      title,
      subtitle: blurb || undefined,
      href,
      meta: "Research",
    });
  }

  for (const segs of getManualSegmentLists()) {
    const { title, blurb } = readResearchOrManualCard("manual", segs);
    const href = `/vault/manual/${segs.map(encodeURIComponent).join("/")}`;
    items.push({
      id: `manual:${href}`,
      title,
      subtitle: blurb || undefined,
      href,
      meta: "Manual",
    });
  }

  items.push({
    id: "section:chart",
    title: "Family tree",
    subtitle: "Interactive ancestor fan chart",
    href: "/chart",
    meta: "Chart",
  });

  items.push({
    id: "section:pedigree",
    title: "Pedigree tree",
    subtitle: "Expandable parents, children, siblings; URL saves view",
    href: "/chart/pedigree",
    meta: "Chart",
  });

  return items.sort(
    (a, b) => categoryRank(a.meta) - categoryRank(b.meta) || a.title.localeCompare(b.title)
  );
}
