"use client";

import { useEffect, useState, type CSSProperties, type RefObject } from "react";

export type HoverPerson = {
  name: string;
  href?: string;
  years: string;
  birthPlace?: string;
  unconfirmed: boolean;
  photoStyle: CSSProperties | null;
};

type Shown = { id: string; x: number; y: number; touch: boolean };

const CARD_W = 280;
const CARD_H = 130;

/**
 * Readable card for the wedge under the pointer. Listens on the SVG (`data-id`)
 * so hovering never re-renders the chart. On touch, the first tap shows the card
 * and tapping the card or the same wedge opens the page.
 */
export function FanChartHoverCard({
  svgRef,
  people,
  onOpen,
}: {
  onOpen: () => void;
  svgRef: RefObject<SVGSVGElement | null>;
  people: Map<string, HoverPerson>;
}) {
  const [shown, setShown] = useState<Shown | null>(null);

  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    let touch = false;
    let tapped: string | null = null;

    const idOf = (e: Event) => (e.target as Element).closest?.("[data-id]")?.getAttribute("data-id") ?? null;

    const place = (e: MouseEvent, id: string, viaTouch: boolean) => {
      const box = svg.getBoundingClientRect();
      const px = e.clientX - box.left;
      const py = e.clientY - box.top;
      const x = px + 16 + CARD_W > box.width ? Math.max(4, px - CARD_W - 16) : px + 16;
      const above = py - CARD_H - 16;
      const y = (viaTouch && above >= 4) || py + 16 + CARD_H > box.height
        ? Math.max(4, above)
        : py + 16;
      setShown({ id, x, y, touch: viaTouch });
    };

    const onDown = (e: PointerEvent) => {
      window.clearTimeout(pending);
      active = null;
      touch = e.pointerType === "touch";
    };
    let active: string | null = null;
    let pending: number | undefined;
    const onMove = (e: PointerEvent) => {
      if (e.pointerType === "touch") return;
      const id = idOf(e);
      window.clearTimeout(pending);
      if (e.buttons) {
        active = null;
        setShown(null);
        return;
      }
      if (id === active && active) return;
      // Keep the card still while crossing narrow neighbouring wedges.
      const update = () => {
        active = id;
        if (id) place(e, id, false);
        else setShown(null);
      };
      if (active) pending = window.setTimeout(update, 160);
      else update();
    };
    const onLeave = (e: PointerEvent) => {
      window.clearTimeout(pending);
      active = null;
      if (e.pointerType === "touch") return;
      if (e.relatedTarget instanceof Element && e.relatedTarget.closest("[data-fan-card]")) return;
      setShown(null);
    };
    // Registered before the chart's own click handler, so it can hold back navigation.
    const onClick = (e: MouseEvent) => {
      if (!touch) return;
      const id = idOf(e);
      if (!id) {
        tapped = null;
        setShown(null);
      } else if (id !== tapped) {
        tapped = id;
        place(e, id, true);
        e.stopImmediatePropagation();
      }
    };

    svg.addEventListener("pointerdown", onDown);
    svg.addEventListener("pointermove", onMove);
    svg.addEventListener("pointerleave", onLeave);
    svg.addEventListener("click", onClick);
    return () => {
      window.clearTimeout(pending);
      svg.removeEventListener("pointerdown", onDown);
      svg.removeEventListener("pointermove", onMove);
      svg.removeEventListener("pointerleave", onLeave);
      svg.removeEventListener("click", onClick);
    };
  }, [svgRef]);

  const person = shown ? people.get(shown.id) : undefined;
  if (!shown || !person) return null;

  return (
    <a
      data-fan-card
      href={person.href}
      onClick={onOpen}
      onPointerLeave={(e) => {
        if (e.pointerType !== "touch") setShown(null);
      }}
      className={`${person.href ? "hover:border-zinc-500" : "pointer-events-none"} absolute z-20 flex gap-3 rounded-lg border border-zinc-200 bg-white p-3 shadow-lg no-underline`}
      style={{ left: shown.x, top: shown.y, width: CARD_W, maxWidth: "calc(100% - 8px)" }}
    >
      {person.photoStyle ? (
        <div className="h-24 w-24 shrink-0">
          <div style={person.photoStyle} />
        </div>
      ) : null}
      <div className="min-w-0 text-sm leading-snug">
        <div className="text-base font-semibold text-zinc-900">{person.name}</div>
        {person.years ? <div className="text-zinc-600">{person.years}</div> : null}
        {person.birthPlace ? <div className="text-zinc-500">{person.birthPlace}</div> : null}
        {person.unconfirmed ? <div className="text-amber-700">Parent link unconfirmed</div> : null}
        {person.href ? <div className="mt-1 text-xs text-blue-700">Open profile →</div> : null}
      </div>
    </a>
  );
}
