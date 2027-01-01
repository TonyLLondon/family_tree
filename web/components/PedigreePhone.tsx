"use client";

import { chartPlace } from "@/lib/birthPlaceChartColors";

/**
 * Narrow screens: one person at a time, parents above, partners and children below.
 * Tapping a relative moves to them; the browser back button returns.
 */

import Link from "next/link";
import type { FamilyTree, Person } from "@/lib/genealogy";
import { getChildren, getParents, getSiblings, getSpouses, personSlugFromPage } from "@/lib/genealogy";
import { DEFAULT_PEDIGREE_FOCUS, yearRange } from "@/lib/pedigreeLayout";
import { Avatar, PersonSearch, cardColors, isUnconfirmed, type PhotoMap } from "@/components/PedigreeParts";

function Relative({ person, photos, onPick }: { person: Person; photos: PhotoMap; onPick: (id: string) => void }) {
  const c = cardColors(person);
  return (
    <button
      type="button"
      onClick={() => onPick(person.id)}
      className="flex min-h-16 w-full min-w-0 items-center gap-2 rounded-xl border border-black/10 p-2 text-left"
      style={{ background: c.bg }}
    >
      <Avatar person={person} photo={photos[person.id]} size={44} />
      <span className="min-w-0">
        <span className="block text-sm font-semibold leading-tight" style={{ color: c.name }}>
          {person.displayName}
        </span>
        <span className="block text-xs" style={{ color: c.muted }}>
          {yearRange(person) || "Dates unknown"}
        </span>
      </span>
    </button>
  );
}

function Group({
  title,
  people,
  photos,
  onPick,
}: {
  title: string;
  people: Person[];
  photos: PhotoMap;
  onPick: (id: string) => void;
}) {
  if (people.length === 0) return null;
  return (
    <section>
      <h2 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-zinc-400">{title}</h2>
      <div className="grid grid-cols-2 gap-2">
        {people.map((p) => (
          <Relative key={p.id} person={p} photos={photos} onPick={onPick} />
        ))}
      </div>
    </section>
  );
}

export function PedigreePhone({
  tree,
  photoInfos,
  focus,
  onFocus,
}: {
  tree: FamilyTree;
  photoInfos: PhotoMap;
  focus: string;
  onFocus: (id: string) => void;
}) {
  const person = tree.people[focus]!;
  const c = cardColors(person);
  const slug = personSlugFromPage(person.personPage);
  const parents = getParents(tree, focus).filter((p): p is Person => Boolean(p));

  return (
    <div className="flex flex-col gap-4 px-3 pb-8 pt-2">
      <div className="flex items-center gap-2">
        <PersonSearch tree={tree} onPick={onFocus} />
        {focus !== DEFAULT_PEDIGREE_FOCUS ? (
          <button
            type="button"
            onClick={() => onFocus(DEFAULT_PEDIGREE_FOCUS)}
            className="h-11 shrink-0 rounded-lg border border-zinc-300 px-3 text-sm font-medium text-zinc-700"
          >
            Start over
          </button>
        ) : null}
      </div>

      <Group title="Parents" people={parents} photos={photoInfos} onPick={onFocus} />

      <article className="flex flex-col items-center rounded-2xl p-4 text-center" style={{ background: c.bg }}>
        <Avatar person={person} photo={photoInfos[focus]} size={120} />
        <h1 className="mt-3 font-serif text-2xl font-bold leading-tight" style={{ color: c.name }}>
          {person.displayName}
        </h1>
        <p className="mt-1 text-sm" style={{ color: c.muted }}>
          {[yearRange(person), chartPlace(person)].filter(Boolean).join(" · ")}
        </p>
        {isUnconfirmed(person) ? (
          <p className="mt-1 text-xs font-medium" style={{ color: c.muted }}>
            Parent link unconfirmed
          </p>
        ) : null}
        {slug ? (
          <Link
            href={`/people/${slug}`}
            className="mt-3 inline-flex h-11 items-center rounded-lg bg-white px-4 text-sm font-semibold text-sky-800"
          >
            Read their story
          </Link>
        ) : null}
      </article>

      <Group title="Partner" people={getSpouses(tree, focus)} photos={photoInfos} onPick={onFocus} />
      <Group title="Children" people={getChildren(tree, focus)} photos={photoInfos} onPick={onFocus} />
      <Group title="Brothers and sisters" people={getSiblings(tree, focus)} photos={photoInfos} onPick={onFocus} />
    </div>
  );
}
