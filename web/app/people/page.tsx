import { PageShell } from "@/components/PageShell";
import { PeopleDirectory, type DirectoryPerson } from "@/components/PeopleDirectory";
import { getPeopleSlugs, readMarkdownFile } from "@/lib/content";
import { repoPath } from "@/lib/paths";
import { extractFirstHeading, titleFromSlug } from "@/lib/browse";
import { initialsOf } from "@/lib/initials";
import { yearRange } from "@/lib/pedigreeLayout";
import { buildPhotoInfoMap } from "@/lib/photos";
import { buildRelations } from "@/lib/relationship";
import { surnameOf } from "@/lib/surname";
import { getPersonBySlug, loadFamilyTree } from "@/lib/tree";

/** A page with no tree entry is named by its heading, less any dates after it. */
function pageName(slug: string): string {
  const heading = extractFirstHeading(readMarkdownFile(repoPath("people", `${slug}.md`)).content);
  return heading?.replace(/\s*[(,—–].*$/, "").replace(/\s+(c\.\s*)?\d{4}s?$/, "") || titleFromSlug(slug);
}

export default function PeopleIndexPage() {
  const tree = loadFamilyTree();
  const relations = buildRelations(tree);
  const pages = getPeopleSlugs().map((slug) => ({ slug, person: getPersonBySlug(tree, slug) }));
  const faces = buildPhotoInfoMap(pages.flatMap(({ person }) => (person ? [person.id] : [])));

  const people: DirectoryPerson[] = pages
    .map(({ slug, person }) => {
      const name = person?.displayName ?? pageName(slug);
      const relation = person ? relations.get(person.id) : undefined;
      return {
        slug,
        name,
        surname: surnameOf(name),
        years: yearRange(person),
        place: person?.birthPlace,
        relation: relation?.text,
        side: relation?.side ?? null,
        direct: relation?.direct ?? false,
        face: person ? faces[person.id]?.url : undefined,
        initials: initialsOf(name),
      };
    })
    .sort((a, b) => a.name.localeCompare(b.name) || a.years.localeCompare(b.years));

  const sides = [...new Set(people.flatMap((p) => (p.side ? [p.side] : [])))];
  const order = ["Lewis", "Stump", "Evans", "Cerpa-Perez"];
  sides.sort((a, b) => order.indexOf(a) - order.indexOf(b));

  return (
    <PageShell title="People" subtitle="Everyone with a page, by surname, and how each relates to Archer and Sloan.">
      <PeopleDirectory people={people} sides={sides} />
    </PageShell>
  );
}
