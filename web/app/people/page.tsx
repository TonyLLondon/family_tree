import { BrowseGrid, type BrowseItem } from "@/components/BrowseGrid";
import { PageShell } from "@/components/PageShell";
import { getPeopleSlugs } from "@/lib/content";
import { titleFromSlug } from "@/lib/browse";
import { yearRange } from "@/lib/pedigreeLayout";
import { PEOPLE_FILTER_LABEL } from "@/lib/peopleBrowseFilters";
import { getPersonBySlug, loadFamilyTree } from "@/lib/tree";
import { photoInfoForPerson } from "@/lib/photos";
import { cardPortraitUrl } from "@/lib/portraits";

export default function PeopleIndexPage() {
  const slugs = getPeopleSlugs().sort((a, b) => a.localeCompare(b));
  const tree = loadFamilyTree();

  const items: BrowseItem[] = slugs.map((slug) => {
    const p = getPersonBySlug(tree, slug);
    const title = p?.displayName ?? titleFromSlug(slug);
    const subtitle = [yearRange(p), p?.birthPlace].filter(Boolean).join(" · ") || undefined;
    const photo = p?.id ? photoInfoForPerson(p.id) : null;
    const hasPortrait = Boolean(photo?.url);
    return {
      id: slug,
      title,
      subtitle,
      href: `/people/${encodeURIComponent(slug)}`,
      heroImage: photo ? cardPortraitUrl(photo.url) : undefined,
      heroFocal: photo?.focal,
      filterKey: hasPortrait ? "portrait" : "no-portrait",
    };
  });

  return (
    <PageShell
      title="People"
      subtitle="Biographical articles linked to the structured tree — filter by portrait, or search by name or place."
    >
      <BrowseGrid
        items={items}
        searchPlaceholder="Search people…"
        filterLabels={PEOPLE_FILTER_LABEL}
        filterTitle="Browse"
      />
    </PageShell>
  );
}
