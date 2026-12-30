import { BrowseGrid, type BrowseItem } from "@/components/BrowseGrid";
import { PageShell } from "@/components/PageShell";
import { sourceBrowseMeta } from "@/lib/sourceBrowseMeta";
import {
  SOURCE_CATEGORY_LABEL,
  type SourceBrowseCategory,
  inferSourceBrowseCategory,
  SOURCE_CATEGORY_ORDER,
  sourceCategorySortIndex,
} from "@/lib/sourceBrowseFilters";
import { getAllSourcePageSlugs, resolveSource } from "@/lib/sourceResolver";
import { readerSummary } from "@/lib/readerSummary";
import { sourceThumbUrl } from "@/lib/sourceThumb";

/**
 * Full catalog: every `/sources/[slug]` (root cards + all corpus folders). See
 * `getAllSourcePageSlugs` in sourceResolver — do not use getAllSourceSlugs here.
 */
export default function SourcesIndexPage() {
  const slugs = getAllSourcePageSlugs();

  const items: BrowseItem[] = [];
  for (const slug of slugs) {
    const source = resolveSource(slug);
    if (!source) continue;

    const cat = inferSourceBrowseCategory(slug, source);
    items.push({
      id: slug,
      title: source.title,
      subtitle: readerSummary(source.blurb),
      thumb: sourceThumbUrl(source),
      href: `/sources/${encodeURIComponent(slug)}`,
      // "Record" is true of nearly every card, so only the other kinds are labelled.
      meta: sourceBrowseMeta(source) === "Record" ? undefined : sourceBrowseMeta(source),
      filterKey: cat,
    });
  }
  items.sort((a, b) => {
    const ac = a.filterKey ? sourceCategorySortIndex(a.filterKey as SourceBrowseCategory) : 999;
    const bc = b.filterKey ? sourceCategorySortIndex(b.filterKey as SourceBrowseCategory) : 999;
    if (ac !== bc) return ac - bc;
    return a.title.localeCompare(b.title);
  });

  return (
    <PageShell
      title="Sources"
      subtitle="The records, scans and publications behind the people, topics and stories. Filter by type, or search by title and text."
    >
      <BrowseGrid
        items={items}
        searchPlaceholder="Search records and notes…"
        filterLabels={SOURCE_CATEGORY_LABEL}
        filterTitle="Record type"
        filterOrder={SOURCE_CATEGORY_ORDER}
      />
    </PageShell>
  );
}
