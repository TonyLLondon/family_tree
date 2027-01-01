"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

export interface StoryCardData {
  slug: string;
  title: string;
  subtitle: string;
  era: string;
  blurb: string;
  heroImage: string | null;
  heroFocal?: [number, number];
  href: string;
}

/** The royal lines, oldest first. Shown together above the other stories. */
const KING_SLUGS = ["charlemagne", "alfred-the-great", "william-the-conqueror"];

function StoryCard({ card }: { card: StoryCardData }) {
  return (
    <Link
      href={card.href}
      className="group relative flex min-h-[280px] flex-col justify-end overflow-hidden rounded-2xl shadow-md ring-1 ring-black/5 transition hover:shadow-xl hover:ring-black/10 md:min-h-[320px]"
    >
      {card.heroImage ? (
        <>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={card.heroImage}
            alt=""
            className="absolute inset-0 h-full w-full object-cover transition duration-500 group-hover:scale-105 group-active:scale-105"
            style={card.heroFocal ? { objectPosition: `${Math.round(card.heroFocal[0] * 100)}% ${Math.round(card.heroFocal[1] * 100)}%` } : undefined}
            draggable={false}
          />
          <div className="absolute inset-0 bg-linear-to-t from-black/90 via-black/60 to-black/10" />
          <div className="relative z-10 p-6 md:p-8">
            {card.era && (
              <span className="mb-2 inline-block text-[11px] font-semibold uppercase tracking-[0.2em] text-white/60">
                {card.era}
              </span>
            )}
            <h3 className="text-xl font-bold leading-snug text-white md:text-2xl">
              {card.title}
            </h3>
            {card.subtitle && (
              <p className="mt-1.5 text-sm leading-relaxed text-white/75">
                {card.subtitle}
              </p>
            )}
          </div>
        </>
      ) : (
        <div className="flex flex-1 flex-col justify-end bg-zinc-100 p-6 md:p-8">
          <h3 className="text-xl font-bold leading-snug text-zinc-900 group-hover:text-sky-700 md:text-2xl">
            {card.title}
          </h3>
          {card.blurb && (
            <p className="mt-2 line-clamp-3 text-sm leading-relaxed text-zinc-500">
              {card.blurb}
            </p>
          )}
        </div>
      )}
    </Link>
  );
}

export function StoryCardsGrid({ cards }: { cards: StoryCardData[] }) {
  const [q, setQ] = useState("");

  const filtered = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return cards;
    return cards.filter((c) => {
      const hay = `${c.title} ${c.subtitle} ${c.era} ${c.blurb} ${c.slug}`.toLowerCase();
      return hay.includes(needle);
    });
  }, [cards, q]);

  const searching = q.trim() !== "";
  const kings = searching
    ? []
    : KING_SLUGS.flatMap((slug) => cards.filter((c) => c.slug === slug));
  const others = searching
    ? filtered
    : cards.filter((c) => !KING_SLUGS.includes(c.slug));

  return (
    <div>
      <div className="mb-8 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="w-full max-w-md">
          <label htmlFor="story-search" className="sr-only">
            Search stories
          </label>
          <input
            id="story-search"
            type="search"
            autoComplete="off"
            placeholder="Search stories…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            className="w-full rounded-lg border border-zinc-300 bg-white px-3 py-2 text-sm text-zinc-900 shadow-sm placeholder:text-zinc-400 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500/20"
          />
        </div>
        {searching && (
          <p className="text-right text-sm text-zinc-500">
            {filtered.length} of {cards.length} stories
          </p>
        )}
      </div>

      {kings.length > 0 && (
        <section aria-labelledby="three-kings" className="mb-12">
          <h2 id="three-kings" className="font-serif text-2xl font-bold tracking-tight text-zinc-900">
            Three kings
          </h2>
          <p className="mb-6 mt-2 max-w-2xl text-base leading-relaxed text-zinc-500">
            Three roads to Archer and Sloan Lewis. Alfred&rsquo;s and the
            Conqueror&rsquo;s became one in 1100, when Matilda of Scotland, who
            came from Alfred, married the Conqueror&rsquo;s son. That road leads to
            Molly White. Charlemagne&rsquo;s leads to Robert Stump. Molly and Robert
            married in 1944, and Archer and Sloan are their great-grandchildren.
          </p>
          <div className="grid gap-6 lg:grid-cols-3">
            {kings.map((card) => (
              <StoryCard key={card.slug} card={card} />
            ))}
          </div>
        </section>
      )}

      {kings.length > 0 && (
        <h2 className="mb-6 font-serif text-2xl font-bold tracking-tight text-zinc-900">
          More family stories
        </h2>
      )}

      {filtered.length === 0 ? (
        <p className="rounded-lg border border-dashed border-zinc-200 bg-zinc-50 px-4 py-8 text-center text-zinc-500">
          No stories match &ldquo;{q.trim()}&rdquo;
        </p>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2">
          {others.map((card) => (
            <StoryCard key={card.slug} card={card} />
          ))}
        </div>
      )}
    </div>
  );
}
