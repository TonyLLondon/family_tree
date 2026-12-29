"use client";

/** Pieces shared by the pedigree canvas and the phone view. */

import { useId, useMemo, useState } from "react";
import type { FamilyTree, Person } from "@/lib/genealogy";
import type { PhotoInfo } from "@/lib/photos";
import { faceCropStyle } from "@/lib/faceCrop";
import {
  chartFillFromBirthPlace,
  chartNameFillForSegmentFill,
  chartYearsFillForSegmentFill,
} from "@/lib/birthPlaceChartColors";
import { yearRange } from "@/lib/pedigreeLayout";

export type PhotoMap = Record<string, PhotoInfo | null>;

export function cardColors(p: Person) {
  const bg = p.birthPlace?.trim() ? chartFillFromBirthPlace(p.birthPlace) : "#e5e7eb";
  return { bg, name: chartNameFillForSegmentFill(bg), muted: chartYearsFillForSegmentFill(bg) };
}

export function isUnconfirmed(p: Person): boolean {
  return (
    p.birthLinkStatus === "unconfirmed" ||
    (typeof p.role === "string" && /hypothesis|unconfirmed|pending/i.test(p.role))
  );
}

/** "Tallinn, Estonia" → "Tallinn": the first part is what fits on a card. */
export function shortPlace(p: Person): string {
  return (p.birthPlace ?? "").split(",")[0]!.trim();
}

/** Face, or initials when there is no portrait. Sizes with its `size` prop only. */
export function Avatar({ person, photo, size }: { person: Person; photo: PhotoInfo | null | undefined; size: number }) {
  const initials = (person.displayName ?? "?")
    .split(/\s+/)
    .filter((w) => /^\p{L}/u.test(w))
    .map((w) => w[0]!.toUpperCase())
    .filter((_, i, all) => i === 0 || i === all.length - 1)
    .join("");
  return (
    <div
      aria-hidden
      style={{
        width: size,
        height: size,
        flexShrink: 0,
        borderRadius: "50%",
        overflow: "hidden",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "rgba(255,255,255,0.75)",
        color: "#52525b",
        fontSize: Math.round(size * 0.34),
        fontWeight: 600,
      }}
    >
      {photo ? (
        <div style={{ width: "100%", height: "100%", ...faceCropStyle(photo.url, photo.focal, photo.zoom) }} />
      ) : (
        initials
      )}
    </div>
  );
}

const plain = (s: string) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();

export function PersonSearch({ tree, onPick }: { tree: FamilyTree; onPick: (id: string) => void }) {
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const listId = useId();
  const index = useMemo(
    () => Object.values(tree.people).map((p) => ({ p, key: plain(p.displayName ?? "") })),
    [tree],
  );
  const words = plain(query).split(/\s+/).filter(Boolean);
  const hits = words.length ? index.filter((e) => words.every((w) => e.key.includes(w))).slice(0, 8) : [];

  const pick = (id: string) => {
    setQuery("");
    onPick(id);
  };

  return (
    <div className="relative min-w-0 flex-1 sm:max-w-xs">
      <input
        type="search"
        role="combobox"
        aria-expanded={hits.length > 0}
        aria-controls={listId}
        aria-label="Find a person"
        placeholder="Find a person…"
        value={query}
        onChange={(e) => {
          setQuery(e.target.value);
          setActive(0);
        }}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown") {
            e.preventDefault();
            setActive((a) => Math.min(a + 1, hits.length - 1));
          } else if (e.key === "ArrowUp") {
            e.preventDefault();
            setActive((a) => Math.max(a - 1, 0));
          } else if (e.key === "Enter" && hits[active]) {
            pick(hits[active]!.p.id);
          } else if (e.key === "Escape") {
            setQuery("");
          }
        }}
        className="h-11 w-full rounded-lg border border-zinc-300 bg-white px-3 text-base text-zinc-900 outline-none focus:border-sky-500 sm:text-sm"
      />
      {hits.length > 0 ? (
        <ul
          id={listId}
          role="listbox"
          className="absolute left-0 right-0 top-12 z-30 overflow-hidden rounded-lg border border-zinc-200 bg-white shadow-lg"
        >
          {hits.map(({ p }, i) => (
            <li key={p.id} role="option" aria-selected={i === active}>
              <button
                type="button"
                onClick={() => pick(p.id)}
                className={`flex min-h-11 w-full items-baseline justify-between gap-2 px-3 py-2 text-left text-sm ${
                  i === active ? "bg-sky-50" : "hover:bg-zinc-50"
                }`}
              >
                <span className="truncate font-medium text-zinc-800">{p.displayName}</span>
                <span className="shrink-0 text-xs text-zinc-400">{yearRange(p)}</span>
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}
