"use client";

import { useEffect, useState, type CSSProperties, type RefObject } from "react";

export type HoverPerson = {
  name: string;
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
 * and the second tap follows the link.
 */
export function FanChartHoverCard({
  svgRef,
  people,
}: {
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
      const y = py + 16 + CARD_H > box.height ? Math.max(4, py - CARD_H - 16) : py + 16;
      setShown({ id, x, y, touch: viaTouch });
    };

    const onDown = (e: PointerEvent) => {
      touch = e.pointerType === "touch";
    };
    const onMove = (e: PointerEvent) => {
      if (e.pointerType === "touch") return;
      const id = idOf(e);
      if (id && e.buttons === 0) place(e, id, false);
      else setShown(null);
    };
    const onLeave = (e: PointerEvent) => {
      if (e.pointerType !== "touch") setShown(null);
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
      svg.removeEventListener("pointerdown", onDown);
      svg.removeEventListener("pointermove", onMove);
      svg.removeEventListener("pointerleave", onLeave);
      svg.removeEventListener("click", onClick);
    };
  }, [svgRef]);

  const person = shown ? people.get(shown.id) : undefined;
  if (!shown || !person) return null;

  return (
    <div
      className="pointer-events-none absolute z-20 flex gap-3 rounded-lg border border-zinc-200 bg-white p-3 shadow-lg"
      style={{ left: shown.x, top: shown.y, width: CARD_W }}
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
        {shown.touch ? <div className="mt-1 text-xs text-zinc-400">Tap again to open</div> : null}
      </div>
    </div>
  );
}
