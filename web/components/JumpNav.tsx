"use client";

import { useEffect, useRef, useState } from "react";

export type JumpLink = { id: string; label: string };

const TOP = { id: "main-content", label: "↑ Top" };

/** A section counts as current once its start is this close below the strip. */
const LEEWAY = 48;

/** A one-row strip of section links that stays under the site header while reading. */
export function JumpNav({ links }: { links: JumpLink[] }) {
  const [current, setCurrent] = useState(TOP.id);
  const nav = useRef<HTMLElement>(null);
  const strip = useRef<HTMLUListElement>(null);

  useEffect(() => {
    let frame = 0;
    function update() {
      frame = 0;
      const el = nav.current;
      if (!el) return;
      // Where the strip's lower edge sits once stuck, even while it is still further down the page.
      const line = parseFloat(getComputedStyle(el).top) + el.offsetHeight + LEEWAY;
      let id = TOP.id;
      for (const link of links) {
        const top = document.getElementById(link.id)?.getBoundingClientRect().top;
        if (top !== undefined && top <= line) id = link.id;
      }
      // Short closing sections never reach the strip, so at the end of the page
      // take the one that was tapped, or else the last.
      const page = document.documentElement;
      if (window.scrollY + window.innerHeight >= page.scrollHeight - 2) {
        const tapped = links.find((link) => `#${link.id}` === window.location.hash);
        id = (tapped ?? links[links.length - 1])?.id ?? id;
      }
      setCurrent(id);
    }
    function schedule() {
      frame ||= requestAnimationFrame(update);
    }
    schedule();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    window.addEventListener("hashchange", schedule);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
      window.removeEventListener("hashchange", schedule);
    };
  }, [links]);

  // Keep the current button in view by moving the strip only, never the page.
  useEffect(() => {
    const row = strip.current;
    const button = row?.querySelector<HTMLElement>('[aria-current="location"]');
    if (!row || !button) return;
    const box = button.getBoundingClientRect();
    const rowBox = row.getBoundingClientRect();
    row.scrollTo({ left: row.scrollLeft + box.left - rowBox.left - (rowBox.width - box.width) / 2 });
  }, [current]);

  function open(id: string) {
    const target = document.getElementById(id);
    if (target instanceof HTMLDetailsElement) target.open = true;
  }

  return (
    <nav
      ref={nav}
      aria-label="On this page"
      className="sticky top-[65px] z-30 -mx-4 mb-8 border-b border-zinc-200 bg-white/95 backdrop-blur sm:-mx-6"
    >
      <ul ref={strip} className="flex gap-2 overflow-x-auto px-4 py-2 [scrollbar-width:none] sm:px-6 [&::-webkit-scrollbar]:hidden">
        {[TOP, ...links].map((link) => (
          <li key={link.id} className="shrink-0">
            <a
              href={`#${link.id}`}
              onClick={() => open(link.id)}
              aria-current={current === link.id ? "location" : undefined}
              className="flex min-h-10 items-center whitespace-nowrap rounded-full border border-zinc-200 bg-white px-3 text-sm font-medium text-zinc-700 hover:border-sky-300 hover:bg-sky-50 hover:text-sky-700 aria-[current]:border-sky-700 aria-[current]:bg-sky-700 aria-[current]:text-white"
            >
              {link.label}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
