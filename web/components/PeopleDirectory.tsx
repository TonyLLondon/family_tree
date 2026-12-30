"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

export type DirectoryPerson = {
  slug: string;
  name: string;
  surname: string | null;
  years: string;
  place?: string;
  relation?: string;
  side: string | null;
  direct: boolean;
  face?: string;
  initials: string;
};

const NO_SURNAME = "Surname not recorded";

function chipClass(on: boolean) {
  return on
    ? "rounded-full border border-sky-600 bg-sky-600 px-3 py-1.5 text-xs font-semibold text-white"
    : "rounded-full border border-zinc-200 bg-white px-3 py-1.5 text-xs font-medium text-zinc-700 hover:bg-zinc-50";
}

/** The subtitle already names Archer and Sloan, so cards need not repeat them. */
function cardRelation(relation: string) {
  const short = relation.replace(/^Archer and Sloan's /, "").replace("Archer and Sloan's ", "their ");
  return short[0]!.toUpperCase() + short.slice(1);
}

export function PeopleDirectory({ people, sides }: { people: DirectoryPerson[]; sides: string[] }) {
  const [q, setQ] = useState("");
  const [side, setSide] = useState<string | null>(null);
  const [directOnly, setDirectOnly] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 800);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const groups = useMemo(() => {
    const needle = q.trim().toLowerCase();
    const bySurname = new Map<string, DirectoryPerson[]>();
    for (const p of people) {
      if (side && p.side !== side) continue;
      if (directOnly && !p.direct) continue;
      if (needle && !`${p.name} ${p.place ?? ""}`.toLowerCase().includes(needle)) continue;
      const key = p.surname ?? NO_SURNAME;
      bySurname.set(key, [...(bySurname.get(key) ?? []), p]);
    }
    return [...bySurname].sort(([a], [b]) =>
      a === NO_SURNAME ? 1 : b === NO_SURNAME ? -1 : a.localeCompare(b),
    );
  }, [people, q, side, directOnly]);

  const shown = groups.reduce((n, [, list]) => n + list.length, 0);
  /** First surname under each letter, for the jump row. */
  const letters = new Map<string, string>();
  for (const [surname] of groups) {
    if (surname === NO_SURNAME) continue;
    const letter = surname[0]!.normalize("NFD")[0]!;
    if (!letters.has(letter)) letters.set(letter, surname);
  }
  const anchor = (surname: string) => `surname-${surname.toLowerCase().replace(/[^\p{L}]+/gu, "-")}`;

  return (
    <div>
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <input
          type="search"
          aria-label="Search people"
          autoComplete="off"
          placeholder="Search by name or birthplace…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          className="w-full max-w-md rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm shadow-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500/20"
        />
        <p className="text-sm text-zinc-500">
          {shown} {shown === 1 ? "person" : "people"}
        </p>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <button type="button" aria-pressed={side === null} onClick={() => setSide(null)} className={chipClass(side === null)}>
          Everyone
        </button>
        {sides.map((s) => (
          <button key={s} type="button" aria-pressed={side === s} onClick={() => setSide(side === s ? null : s)} className={chipClass(side === s)}>
            {s} side
          </button>
        ))}
        <label className="ml-1 flex min-h-8 items-center gap-2 text-sm text-zinc-700">
          <input type="checkbox" checked={directOnly} onChange={(e) => setDirectOnly(e.target.checked)} />
          Direct ancestors only
        </label>
      </div>

      <nav aria-label="Surnames by letter" className="mb-6 flex flex-wrap gap-1 border-b border-zinc-200 pb-4">
        {[...letters].map(([letter, surname]) => (
          <a key={letter} href={`#${anchor(surname)}`} className="flex h-8 w-8 items-center justify-center rounded-md text-sm font-semibold text-sky-700 hover:bg-sky-50">
            {letter}
          </a>
        ))}
      </nav>

      {groups.length === 0 ? <p className="py-8 text-center text-zinc-500">No matches.</p> : null}

      {groups.map(([surname, list]) => (
        <section key={surname} id={anchor(surname)} className="scroll-mt-20 [content-visibility:auto] [contain-intrinsic-size:auto_200px]">
          <h2 className="mb-2 mt-6 text-sm font-semibold uppercase tracking-wider text-zinc-500">
            {surname} <span className="font-normal text-zinc-400">{list.length}</span>
          </h2>
          <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {list.map((p) => (
              <li key={p.slug} className="min-w-0 wrap-anywhere">
                <Link href={`/people/${encodeURIComponent(p.slug)}`} className="flex h-full items-start gap-3 rounded-xl border border-zinc-200 bg-white p-3 hover:border-sky-200 hover:shadow-md">
                  {p.face ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img src={p.face} alt="" loading="lazy" className="h-12 w-12 flex-none rounded-full object-cover" />
                  ) : (
                    <span aria-hidden className="flex h-12 w-12 flex-none items-center justify-center rounded-full bg-zinc-100 text-sm font-semibold text-zinc-400">
                      {p.initials}
                    </span>
                  )}
                  <span className="min-w-0">
                    <span className="block font-semibold leading-snug text-zinc-900">{p.name}</span>
                    <span className="block text-xs text-zinc-500">{[p.years, p.place].filter(Boolean).join(" · ")}</span>
                    {p.relation ? <span className="mt-0.5 block text-xs text-sky-800">{cardRelation(p.relation)}</span> : null}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}

      {scrolled ? (
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0 })}
          className="fixed bottom-4 right-4 z-30 min-h-10 rounded-full border border-zinc-200 bg-white px-4 text-sm font-semibold text-sky-700 shadow-lg"
        >
          ↑ Top
        </button>
      ) : null}
    </div>
  );
}
