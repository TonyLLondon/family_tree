import Link from "next/link";
import { notFound } from "next/navigation";
import { VaultMarkdown } from "@/components/VaultMarkdown";
import { ClickableImage } from "@/components/ClickableImage";
import { JumpNav, type JumpLink } from "@/components/JumpNav";
import { headingId } from "@/lib/headingId";
import { PageShell } from "@/components/PageShell";
import { siteTargetExists } from "@/lib/siteTargets.mjs";
import { PersonTimeline } from "@/components/PersonTimeline";
import { getPeopleSlugs, readMarkdownFile } from "@/lib/content";
import { stripInlineMarkdown } from "@/lib/browse";
import { formatDate } from "@/lib/dates";
import { yearRange } from "@/lib/pedigreeLayout";
import { repoPath } from "@/lib/paths";
import { loadPersonTimeline } from "@/lib/personTimeline";
import { buildRelations } from "@/lib/relationship";
import { photoInfoForPerson } from "@/lib/photos";
import { getParents, getSpouses, getChildren, getPersonBySlug, loadFamilyTree, personSlugFromPage } from "@/lib/tree";
import type { Person } from "@/lib/tree";
import fs from "fs";

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return getPeopleSlugs().map((slug) => ({ slug }));
}

function PersonLink({ person }: { person: Person }) {
  const slug = personSlugFromPage(person.personPage);
  const years = yearRange(person);
  const inner = (
    <>
      {person.displayName}
      {years ? (
        <span className="font-normal text-zinc-400"> · {years}</span>
      ) : null}
    </>
  );
  if (slug && siteTargetExists(`/people/${slug}`)) {
    return (
      <Link href={`/people/${slug}`} className="text-sky-700 hover:underline">
        {inner}
      </Link>
    );
  }
  return <span className="text-zinc-600">{inner}</span>;
}

type Vitals = {
  birthDate?: string;
  birthPlace?: string;
  deathDate?: string;
  deathPlace?: string;
  burialPlace?: string;
};

function vitalsFromFrontmatter(data: Record<string, unknown>): Vitals {
  const str = (v: unknown) => (typeof v === "string" ? v.trim() || undefined : typeof v === "number" ? String(v) : undefined);
  return {
    birthDate: str(data.born),
    birthPlace: str(data.birth_place),
    deathDate: str(data.died),
    deathPlace: str(data.death_place),
    burialPlace: str(data.burial),
  };
}

function mergeVitals(person: Person | undefined, fm: Vitals): Vitals {
  return {
    birthDate: person?.birthDate || fm.birthDate,
    birthPlace: person?.birthPlace || fm.birthPlace,
    deathDate: person?.deathDate || fm.deathDate,
    deathPlace: person?.deathPlace || fm.deathPlace,
    burialPlace: person?.burialPlace || fm.burialPlace,
  };
}

function VitalsLine({ vitals }: { vitals: Vitals }) {
  const parts: string[] = [];
  if (vitals.birthDate) {
    let s = `Born ${formatDate(vitals.birthDate)}`;
    if (vitals.birthPlace) s += `, ${vitals.birthPlace}`;
    parts.push(s);
  }
  if (vitals.deathDate) {
    let s = `Died ${formatDate(vitals.deathDate)}`;
    if (vitals.deathPlace) s += `, ${vitals.deathPlace}`;
    parts.push(s);
  }
  if (vitals.burialPlace) {
    parts.push(`Buried ${vitals.burialPlace}`);
  }
  if (parts.length === 0) return null;
  return <p className="text-sm text-zinc-500">{parts.join(" · ")}</p>;
}

function stripLeadingH1(md: string): string {
  return md.replace(/^\s*#\s+.+\n+/, "");
}

/** Spellings shown before the rest are folded away. */
const NAMES_SHOWN = 2;

function AlsoKnownAs({ names }: { names: string[] }) {
  const plain = names.map(stripInlineMarkdown);
  const rest = plain.slice(NAMES_SHOWN);
  return (
    <div className="mt-1 text-sm text-zinc-500">
      <p>Also known as {plain.slice(0, NAMES_SHOWN).join(" · ")}</p>
      {rest.length > 0 ? (
        <details>
          <summary className="cursor-pointer py-1 text-sky-700">
            {rest.length} more {rest.length === 1 ? "name" : "names"}
          </summary>
          <ul className="list-disc space-y-0.5 pl-5">
            {rest.map((n) => (
              <li key={n}>{n}</li>
            ))}
          </ul>
        </details>
      ) : null}
    </div>
  );
}

/** Sections that are working notes rather than the life story, folded into one panel. */
const FOLDED = /^## (Open questions|Source acquisition)\b.*\n/i;
const FOLDED_LABEL = "What we don't know yet";

/** The article, split into what reads in order and what goes in the closing panel. */
function articleSections(md: string): { story: string; notes: string } {
  let story = "";
  let notes = "";
  for (const text of md.split(/^(?=## )/m)) {
    const heading = text.match(FOLDED);
    if (!heading) story += text;
    else {
      const sub = /acquisition/i.test(heading[1]) ? "### Where else to look\n" : "";
      notes += `${sub}${text.replace(FOLDED, "")}\n\n`;
    }
  }
  return { story, notes };
}

function jumpLinks(md: string, hasTimeline: boolean): JumpLink[] {
  const { story, notes } = articleSections(md);
  const links = [...story.matchAll(/^## +(.+?)\s*$/gm)].map(([, raw]) => {
    const text = stripInlineMarkdown(raw);
    return { id: headingId(text), label: text.replace(/\s*\([^)]*\)$/, "") };
  });
  if (hasTimeline) links.unshift({ id: "timeline", label: "Timeline" });
  if (notes) links.push({ id: "open-questions", label: FOLDED_LABEL });
  return links;
}

function FamilyLinks({
  label,
  people,
}: {
  label: string;
  people: (Person | null)[];
}) {
  const valid = people.filter((p): p is Person => p !== null);
  if (valid.length === 0) return null;
  return (
    <div>
      <span className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
        {label}
      </span>
      <div className="mt-0.5 flex flex-wrap gap-x-3 gap-y-0.5 text-sm">
        {valid.map((p) => (
          <PersonLink key={p.id} person={p} />
        ))}
      </div>
    </div>
  );
}

export default async function PersonPage({ params }: Props) {
  const { slug } = await params;
  const abs = repoPath("people", `${slug}.md`);
  if (!fs.existsSync(abs)) notFound();

  const parsed = readMarkdownFile(abs);
  if (parsed.data.published === false) notFound();
  const tree = loadFamilyTree();
  const person = getPersonBySlug(tree, slug);
  const formalName =
    typeof parsed.data.name === "string" ? parsed.data.name : null;
  const title =
    person?.displayName || formalName || slug.replace(/-/g, " ");
  const subtitle =
    formalName && formalName.toLowerCase() !== title.toLowerCase() ? formalName : null;
  const role =
    typeof parsed.data.role === "string"
      ? parsed.data.role
      : typeof person?.role === "string"
        ? person.role
        : null;
  const researchStatus =
    typeof parsed.data.research_status === "string"
      ? parsed.data.research_status
      : person?.birthLinkStatus === "unconfirmed"
        ? "unconfirmed parent"
        : null;
  const treeId = typeof parsed.data.treeId === "string" ? parsed.data.treeId : person?.id;
  const relation = treeId ? buildRelations(tree).get(treeId) : undefined;
  const pInfo = treeId ? photoInfoForPerson(treeId) : null;
  const photo = pInfo?.url ?? null;
  const portraitNote = typeof parsed.data.portrait_note === "string" ? parsed.data.portrait_note : null;
  const [father, mother] = treeId ? getParents(tree, treeId) : [null, null];
  const spouses = treeId ? getSpouses(tree, treeId) : [];
  const children = treeId ? getChildren(tree, treeId) : [];

  const hasFamily = father || mother || spouses.length > 0 || children.length > 0;
  const aka = person?.alsoKnownAs;
  const vitals = mergeVitals(person, vitalsFromFrontmatter(parsed.data));
  const articleContent = stripLeadingH1(parsed.content);
  const timeline = loadPersonTimeline(slug);
  const links = jumpLinks(articleContent, Boolean(timeline));
  const { story, notes } = articleSections(articleContent);

  return (
    <PageShell title={title} hideHeader>
      {/* Breadcrumb */}
      <nav className="mb-4 text-sm text-zinc-400" aria-label="Breadcrumb">
        <Link href="/people" className="hover:text-zinc-600 transition">
          People
        </Link>
        <span className="mx-1.5">/</span>
        <span className="text-zinc-600">{title}</span>
      </nav>

      {researchStatus && /hypothesis|unconfirmed|pending/i.test(researchStatus) ? (
        <p className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950">
          Research status:{" "}
          <span className="font-medium">{researchStatus.replace(/_/g, " ")}</span> — tree
          topology may change when primary records arrive.
        </p>
      ) : null}

      {/* Hero card */}
      <section className="mb-10 overflow-hidden rounded-2xl border border-zinc-200 bg-white shadow-sm">
        <div className="flex flex-col sm:flex-row">
          {photo && (
            <div className="flex-none sm:w-52 md:w-64">
              <ClickableImage
                src={photo}
                alt={title}
                className="h-64 w-full sm:h-full sm:rounded-l-2xl"
                focal={pInfo?.focal}
                zoom={pInfo?.zoom}
              />
            </div>
          )}

          <div className="flex min-w-0 flex-1 flex-col justify-center gap-3 p-5 sm:p-6">
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-zinc-900 sm:text-3xl">
                {title}
              </h1>
              {relation && (
                <p className="mt-1 text-sm font-semibold text-sky-800">{relation.text}</p>
              )}
              {subtitle && (
                <p className="mt-0.5 text-sm font-medium text-zinc-500">
                  {subtitle}
                </p>
              )}
              {aka && aka.length > 0 && <AlsoKnownAs names={aka} />}
              {role && (
                <p className="mt-1 text-sm font-medium text-zinc-500">{role}</p>
              )}
            </div>

            <VitalsLine vitals={vitals} />

            {photo && portraitNote ? (
              <p className="text-sm text-zinc-500">
                <span className="font-medium">Picture:</span> {portraitNote}
              </p>
            ) : null}

            {treeId && tree.people[treeId] ? (
              <Link
                href={`/chart/pedigree?focus=${encodeURIComponent(treeId)}`}
                className="flex min-h-11 items-center self-start rounded-lg border border-zinc-300 px-3 text-sm font-semibold text-sky-700 hover:border-sky-300 hover:bg-sky-50"
              >
                Show in the family tree
              </Link>
            ) : null}

            {hasFamily && (
              <div className="flex flex-col gap-2 border-t border-zinc-100 pt-3">
                <FamilyLinks label="Parents" people={[father, mother]} />
                {person?.birthLinkStatus === "unconfirmed" ? (
                  <p className="text-sm text-amber-800">
                    Parent link unconfirmed — shown on the published tree until a record settles it.
                  </p>
                ) : null}
                <FamilyLinks
                  label={spouses.length === 1 ? "Spouse" : "Spouses"}
                  people={spouses}
                />
                <FamilyLinks label="Children" people={children} />
              </div>
            )}
          </div>
        </div>
      </section>

      {links.length >= 3 ? <JumpNav links={links} /> : null}

      {timeline ? <PersonTimeline timeline={timeline} /> : null}

      {/* Article body */}
      <article className="mx-auto min-w-0 max-w-prose">
        <VaultMarkdown content={story} filePath={parsed.filePath} />
        {notes ? (
          <details id="open-questions" className="scroll-mt-20 my-8 rounded-xl border border-zinc-200 bg-zinc-50/60 px-4">
            <summary className="cursor-pointer py-3 font-semibold text-zinc-800">{FOLDED_LABEL}</summary>
            <div className="pb-4">
              <VaultMarkdown content={notes} filePath={parsed.filePath} />
            </div>
          </details>
        ) : null}
      </article>
    </PageShell>
  );
}
