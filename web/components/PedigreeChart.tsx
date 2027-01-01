"use client";

import { chartPlace } from "@/lib/birthPlaceChartColors";

/**
 * Pedigree view. Wide screens get a pan/zoom canvas: each card is a single button that opens a
 * side panel with labelled actions, and the camera refits after every change. Narrow screens get
 * `PedigreePhone`. Which branches are open lives in the URL, so back/forward and links work.
 */

import * as d3 from "d3";
import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";
import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import type { FamilyTree, Person } from "@/lib/genealogy";
import { getChildren, getParents, getSiblings, getSpouses, personSlugFromPage } from "@/lib/genealogy";
import {
  buildPedigreeScene,
  clonePedigreeUrlState,
  defaultParentsExpansionForFocus,
  serializePedigreeSearchParams,
  parsePedigreeSearchParams,
  yearRange,
  CARD_H,
  CARD_W,
  DEFAULT_PEDIGREE_ANCESTOR_GENERATIONS,
  DEFAULT_PEDIGREE_FOCUS,
  visibleParentsOfChild,
  type PedigreeUrlState,
} from "@/lib/pedigreeLayout";
import { Avatar, PersonSearch, cardColors, isUnconfirmed, shortPlace, type PhotoMap } from "@/components/PedigreeParts";
import { PedigreePhone } from "@/components/PedigreePhone";

const PAD = 80;
const PANEL_W = 300;
/** Room above a card for its "+ parents" tab. */
const TAB_H = 30;
/** Automatic fits never shrink cards past this; bigger trees scroll instead. */
const MIN_AUTO_SCALE = 0.55;
const MAX_AUTO_SCALE = 1.15;
const MAX_GENERATIONS = 6;

/**
 * Toggle a branch control; when turning **on**, clear `dismissed` for people that expansion would reveal
 * (otherwise spouse/child toggles look like no-ops after that person was closed with ×).
 */
function applyExpansionToggle(
  tree: FamilyTree,
  state: PedigreeUrlState,
  key: "parents" | "children" | "siblings" | "spouses",
  id: string,
): PedigreeUrlState {
  const next = clonePedigreeUrlState(state);
  const set = next[key];
  if (set.has(id)) {
    set.delete(id);
    return next;
  }
  set.add(id);
  if (key === "spouses") {
    for (const sp of getSpouses(tree, id)) next.dismissed.delete(sp.id);
  } else if (key === "children") {
    for (const c of getChildren(tree, id)) next.dismissed.delete(c.id);
  } else if (key === "siblings") {
    for (const s of getSiblings(tree, id)) next.dismissed.delete(s.id);
  } else {
    const [f, m] = getParents(tree, id);
    if (f) next.dismissed.delete(f.id);
    if (m) next.dismissed.delete(m.id);
  }
  return next;
}

/**
 * Clear URL toggles for this person and anyone reached by following **original** child / sibling /
 * spouse expansions from them (does not walk “parents” links, i.e. not toward ancestors).
 */
function collapseExpansionsFromCard(tree: FamilyTree, state: PedigreeUrlState, startId: string): PedigreeUrlState {
  const next = clonePedigreeUrlState(state);
  const queue: string[] = [startId];
  const seen = new Set<string>();
  while (queue.length > 0) {
    const id = queue.shift()!;
    if (seen.has(id)) continue;
    seen.add(id);
    next.parents.delete(id);
    next.children.delete(id);
    next.siblings.delete(id);
    next.spouses.delete(id);

    if (state.children.has(id)) {
      for (const c of getChildren(tree, id)) queue.push(c.id);
    }
    if (state.siblings.has(id)) {
      for (const s of getSiblings(tree, id)) queue.push(s.id);
    }
    if (state.spouses.has(id)) {
      for (const sp of getSpouses(tree, id)) queue.push(sp.id);
    }
  }
  return next;
}

/** Collapse descendant-side expansions from this card and remove the card from the graph (unless it is the focus). */
function closeCard(tree: FamilyTree, state: PedigreeUrlState, cardId: string): PedigreeUrlState {
  const next = collapseExpansionsFromCard(tree, state, cardId);
  if (cardId !== state.focus) next.dismissed.add(cardId);
  return next;
}

/** New chart focus: default ancestor depth, no side branches, no dismissed cards; keep pan/zoom. */
function pedigreeStateForNewFocus(tree: FamilyTree, current: PedigreeUrlState, newFocusId: string): PedigreeUrlState {
  return {
    focus: newFocusId,
    parents: defaultParentsExpansionForFocus(tree, newFocusId, DEFAULT_PEDIGREE_ANCESTOR_GENERATIONS),
    children: new Set(),
    siblings: new Set(),
    spouses: new Set(),
    dismissed: new Set(),
    k: current.k,
    x: current.x,
    y: current.y,
  };
}

function spousePath(x1: number, y1: number, x2: number, y2: number): string {
  const ay = y1 + CARD_H / 2;
  const by = y2 + CARD_H / 2;
  const r1 = x1 + CARD_W;
  const r2 = x2;
  if (r1 <= r2) return `M ${r1} ${ay} L ${r2} ${by}`;
  return `M ${x1} ${ay} L ${r2} ${by}`;
}

type NodeBox = { x: number; y: number };

const LANES = 4;

function parentChildPathSingle(parent: NodeBox, child: NodeBox, lane: number): string {
  const midX = parent.x + CARD_W / 2;
  const y1 = parent.y + CARD_H;
  const y2 = child.y;
  const ym = laneY(y1, y2, lane);
  const cx = child.x + CARD_W / 2;
  return `M ${midX} ${y1} L ${midX} ${ym} L ${cx} ${ym} L ${cx} ${y2}`;
}

/** Neighbouring families turn at different heights so their lines can be told apart. */
function laneY(from: number, to: number, lane: number): number {
  return from + 8 + (lane % LANES) * ((to - from - 16) / (LANES - 1));
}

/** Classic pedigree fork: marriage bar between parents, single drop to child. */
function parentChildPathFork(left: NodeBox, right: NodeBox, child: NodeBox, lane: number): string {
  const barY = left.y + CARD_H + 14;
  const lx = left.x + CARD_W / 2;
  const rx = right.x + CARD_W / 2;
  const cx = child.x + CARD_W / 2;
  const ym = laneY(barY, child.y, lane);
  return [
    `M ${lx} ${left.y + CARD_H} L ${lx} ${barY} L ${rx} ${barY} L ${rx} ${right.y + CARD_H}`,
    `M ${(lx + rx) / 2} ${barY} L ${(lx + rx) / 2} ${ym} L ${cx} ${ym} L ${cx} ${child.y}`,
  ].join(" ");
}


/** Ancestor generations currently open above the focus. */
function openGenerations(tree: FamilyTree, state: PedigreeUrlState): number {
  let layer = [state.focus];
  let depth = 0;
  while (depth < 32) {
    const next = layer
      .filter((id) => state.parents.has(id))
      .flatMap((id) => getParents(tree, id).filter((p): p is Person => Boolean(p)).map((p) => p.id));
    if (next.length === 0) break;
    layer = next;
    depth += 1;
  }
  return depth;
}

const barButton =
  "flex h-11 min-w-11 items-center justify-center rounded-lg border border-zinc-300 bg-white px-3 text-sm font-semibold text-zinc-700 hover:bg-zinc-50 disabled:opacity-35";
const action =
  "flex min-h-11 w-full items-center justify-between gap-2 rounded-lg border border-zinc-200 bg-white px-3 text-left text-sm font-medium text-zinc-800 hover:border-sky-300 hover:bg-sky-50";

/** Small round control in a card corner. */
function CardButton({
  id,
  x,
  label,
  on = false,
  onPress,
  children,
}: {
  id: string;
  x: number;
  label: string;
  on?: boolean;
  onPress: () => void;
  children: React.ReactNode;
}) {
  return (
    <g
      data-person={id}
      role="button"
      tabIndex={0}
      aria-label={label}
      aria-pressed={on}
      className="cursor-pointer outline-none [&:focus-visible>circle]:stroke-sky-600"
      transform={`translate(${x},17)`}
      onClick={onPress}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onPress();
        }
      }}
    >
      <title>{label}</title>
      <circle r={13} fill={on ? "#0369a1" : "#fff"} stroke="#71717a" />
      {children}
    </g>
  );
}

function PersonPanel({
  tree,
  photoInfos,
  id,
  state,
  visible,
  onToggle,
  onFocus,
  onRemove,
  onClose,
}: {
  tree: FamilyTree;
  photoInfos: PhotoMap;
  id: string;
  state: PedigreeUrlState;
  visible: Set<string>;
  onToggle: (key: "parents" | "children" | "siblings" | "spouses", id: string) => void;
  onFocus: (id: string) => void;
  onRemove: (id: string) => void;
  onClose: () => void;
}) {
  const person = tree.people[id]!;
  const slug = personSlugFromPage(person.personPage);
  const c = cardColors(person);

  /* Offer a relation only when pressing it would change what is on screen. */
  const relations = (
    [
      ["parents", "parents", getParents(tree, id).filter((p): p is Person => Boolean(p))],
      ["spouses", "partner", getSpouses(tree, id)],
      ["children", "children", getChildren(tree, id)],
      ["siblings", "brothers and sisters", getSiblings(tree, id)],
    ] as const
  ).flatMap(([key, label, people]) => {
    if (people.length === 0) return [];
    const allShown = people.every((p) => visible.has(p.id));
    const open = state[key].has(id) && allShown;
    if (allShown && !state[key].has(id)) return [];
    return [{ key, text: `${open ? "Hide" : "Show"} ${label}`, count: people.length }];
  });

  return (
    <aside
      aria-label={person.displayName}
      className="absolute bottom-3 right-3 top-3 z-20 flex flex-col overflow-y-auto rounded-xl border border-zinc-200 bg-white shadow-xl"
      style={{ width: PANEL_W }}
    >
      <div className="relative flex flex-col items-center px-4 pb-3 pt-4 text-center" style={{ background: c.bg }}>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close"
          className="absolute right-2 top-2 flex h-9 w-9 items-center justify-center rounded-full bg-white/90 text-lg text-zinc-700"
        >
          ×
        </button>
        <Avatar person={person} photo={photoInfos[id]} size={104} />
        <h2 className="mt-2 font-serif text-lg font-bold leading-tight" style={{ color: c.name }}>
          {person.displayName}
        </h2>
        <p className="mt-1 text-xs" style={{ color: c.muted }}>
          {yearRange(person) || "Dates unknown"}
        </p>
        {chartPlace(person) ? (
          <p className="mt-0.5 text-xs" style={{ color: c.muted }}>
            {person.birthPlace ? "Born in " + person.birthPlace : chartPlace(person)}
          </p>
        ) : null}
        {isUnconfirmed(person) ? (
          <p className="mt-1 text-xs font-semibold" style={{ color: c.muted }}>
            Parent link unconfirmed
          </p>
        ) : null}
      </div>
      <div className="flex flex-col gap-2 p-3">
        {slug ? (
          <Link
            href={`/people/${slug}`}
            className="flex min-h-11 items-center justify-center rounded-lg bg-sky-700 px-3 text-sm font-semibold text-white hover:bg-sky-800"
          >
            Read their story
          </Link>
        ) : null}
        {relations.map((r) => (
          <button key={r.key} type="button" className={action} onClick={() => onToggle(r.key, id)}>
            <span>{r.text}</span>
            <span className="text-xs text-zinc-400">{r.count}</span>
          </button>
        ))}
        {id !== state.focus ? (
          <>
            <button type="button" className={action} onClick={() => onFocus(id)}>
              Centre the tree on them
            </button>
            <button type="button" className={action} onClick={() => onRemove(id)}>
              Remove from view
            </button>
          </>
        ) : null}
      </div>
    </aside>
  );
}

function PedigreeCanvas({
  tree,
  photoInfos,
  state,
  push,
  onFocus,
}: {
  tree: FamilyTree;
  photoInfos: PhotoMap;
  state: PedigreeUrlState;
  push: (next: PedigreeUrlState) => void;
  onFocus: (id: string) => void;
}) {
  const [selected, setSelected] = useState<string | null>(null);
  const [size, setSize] = useState<{ w: number; h: number } | null>(null);
  const boxRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const zoomRef = useRef<d3.ZoomBehavior<SVGSVGElement, unknown> | null>(null);
  /** The person the last action was about: kept in view when the tree is too big to show whole. */
  const anchorRef = useRef<string | null>(null);
  const fittedRef = useRef(false);

  const scene = useMemo(
    () => buildPedigreeScene(tree, state, size?.w ?? 1200, size?.h ?? 800, PAD),
    [tree, state, size],
  );
  const { nodes, edges, ox, oy, visible, bounds } = scene;
  const nodeMap = useMemo(() => new Map(nodes.map((n) => [n.id, n])), [nodes]);
  const panelId = selected && visible.has(selected) ? selected : null;

  useEffect(() => {
    const box = boxRef.current;
    if (!box) return;
    const observer = new ResizeObserver(([entry]) => {
      const { width, height } = entry!.contentRect;
      setSize({ w: width, h: height });
    });
    observer.observe(box);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const svg = d3.select(svgRef.current!);
    const zoom = d3
      .zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.15, 4])
      .clickDistance(6)
      .on("zoom", (event) => {
        svg.select("g#pedigree-zoom-root").attr("transform", event.transform.toString());
      });
    zoomRef.current = zoom;
    svg.call(zoom).on("dblclick.zoom", null);
    return () => {
      svg.on(".zoom", null);
    };
  }, []);

  /* Read at fit time so that opening or closing the panel alone never moves the tree. */
  const panelRef = useRef(false);
  useEffect(() => {
    panelRef.current = panelId !== null;
  }, [panelId]);

  const fit = useCallback(
    (wholeTree: boolean) => {
      const zoom = zoomRef.current;
      if (!zoom || !size) return;
      const viewW = size.w - (panelRef.current ? PANEL_W + 12 : 0);
      /* Keep the bottom cards clear of the hint line, which shows when no panel is open. */
      const viewH = size.h - (panelRef.current ? 0 : 24);
      const left = ox + bounds.minX;
      const right = ox + bounds.maxX;
      const top = oy + bounds.minY - TAB_H;
      const bottom = oy + bounds.maxY;
      const all = Math.min(MAX_AUTO_SCALE, (viewW - 32) / (right - left), (viewH - 32) / (bottom - top));
      const k = wholeTree ? all : Math.max(MIN_AUTO_SCALE, all);
      const anchor = nodeMap.get(anchorRef.current ?? "") ?? nodeMap.get(state.focus);
      /* Centre when it fits; otherwise follow the anchor without scrolling past the tree's edge. */
      const place = (lo: number, hi: number, view: number, at: number, share: number) =>
        (hi - lo) * k <= view - 24
          ? view / 2 - ((lo + hi) / 2) * k
          : Math.min(16 - lo * k, Math.max(view - 16 - hi * k, view * share - at * k));
      const tx = place(left, right, viewW, ox + (anchor?.x ?? 0) + CARD_W / 2, 0.5);
      const ty = place(top, bottom, viewH, oy + (anchor?.y ?? 0) + CARD_H / 2, 0.6);
      const target = d3.zoomIdentity.translate(tx, ty).scale(k);
      const svg = d3.select(svgRef.current!);
      if (fittedRef.current) svg.transition().duration(350).call(zoom.transform, target);
      else svg.call(zoom.transform, target);
      fittedRef.current = true;
    },
    [size, ox, oy, bounds, nodeMap, state.focus],
  );

  useEffect(() => {
    fit(false);
  }, [fit]);

  const zoomBy = (factor: number) => {
    if (zoomRef.current) d3.select(svgRef.current!).transition().duration(200).call(zoomRef.current.scaleBy, factor);
  };

  const toggle = (key: "parents" | "children" | "siblings" | "spouses", id: string) => {
    anchorRef.current = id;
    const set = state[key];
    const relatives =
      key === "parents"
        ? getParents(tree, id).filter((p): p is Person => Boolean(p))
        : key === "children"
          ? getChildren(tree, id)
          : key === "siblings"
            ? getSiblings(tree, id)
            : getSpouses(tree, id);
    /* Already open but some were removed by hand: bring them back instead of closing. */
    if (set.has(id) && !relatives.every((p) => visible.has(p.id))) {
      const next = clonePedigreeUrlState(state);
      for (const p of relatives) next.dismissed.delete(p.id);
      push(next);
      return;
    }
    push(applyExpansionToggle(tree, state, key, id));
  };

  const generations = openGenerations(tree, state);
  const setGenerations = (n: number) => {
    anchorRef.current = null;
    const next = clonePedigreeUrlState(state);
    next.parents = defaultParentsExpansionForFocus(tree, state.focus, n);
    next.dismissed = new Set();
    push(next);
  };

  const remove = (id: string) => {
    anchorRef.current = null;
    if (selected === id) setSelected(null);
    push(closeCard(tree, state, id));
  };

  const focusOn = (id: string) => {
    anchorRef.current = null;
    onFocus(id);
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <h1 className="sr-only">Pedigree tree</h1>
      <div className="flex flex-wrap items-center gap-2 px-3 py-2">
        <PersonSearch
          tree={tree}
          onPick={(id) => {
            setSelected(id);
            focusOn(id);
          }}
        />
        {state.focus !== DEFAULT_PEDIGREE_FOCUS ? (
          <button type="button" className={barButton} onClick={() => focusOn(DEFAULT_PEDIGREE_FOCUS)}>
            Start over
          </button>
        ) : null}
        <div className="ml-auto flex items-center gap-1">
          <span className="mr-1 text-xs font-medium text-zinc-500">Generations</span>
          <button
            type="button"
            className={barButton}
            aria-label="Show fewer generations"
            disabled={generations <= 1}
            onClick={() => setGenerations(generations - 1)}
          >
            −
          </button>
          <span className="w-5 text-center text-sm font-semibold tabular-nums text-zinc-800">{generations}</span>
          <button
            type="button"
            className={barButton}
            aria-label="Show more generations"
            disabled={generations >= MAX_GENERATIONS}
            onClick={() => setGenerations(generations + 1)}
          >
            +
          </button>
        </div>
        <div className="flex items-center gap-1">
          <button type="button" className={barButton} aria-label="Zoom out" onClick={() => zoomBy(1 / 1.4)}>
            −
          </button>
          <button type="button" className={barButton} onClick={() => fit(true)}>
            Fit
          </button>
          <button type="button" className={barButton} aria-label="Zoom in" onClick={() => zoomBy(1.4)}>
            +
          </button>
        </div>
        <Link href="/chart" className={barButton}>
          Fan chart
        </Link>
      </div>

      <div ref={boxRef} className="relative min-h-0 flex-1 overflow-hidden border-t border-zinc-200 bg-zinc-50">
        <svg
          ref={svgRef}
          className="absolute inset-0 h-full w-full cursor-grab touch-none select-none active:cursor-grabbing"
          aria-label="Pedigree family tree"
          onClick={(e) => {
            if (!(e.target as Element).closest("[data-person]")) setSelected(null);
          }}
        >
          <g id="pedigree-zoom-root">
            <g transform={`translate(${ox},${oy})`}>
              {edges.map((e) => {
                const a = nodeMap.get(e.from);
                const b = nodeMap.get(e.to);
                if (!a || !b) return null;
                return (
                  <path
                    key={`sp-${e.from}-${e.to}`}
                    d={spousePath(a.x, a.y, b.x, b.y)}
                    fill="none"
                    stroke="#a1a1aa"
                    strokeWidth={2}
                  />
                );
              })}
              {nodes.map((child) => {
                const boxes = visibleParentsOfChild(tree, visible, child.id)
                  .map((p) => nodeMap.get(p.id))
                  .filter((b): b is NonNullable<typeof b> => Boolean(b))
                  .sort((a, b) => a.x - b.x);
                if (boxes.length === 0) return null;
                /* Position among the cards in this row that also have parents on screen. */
                const lane = nodes.filter(
                  (o) => o.y === child.y && o.x < child.x && visibleParentsOfChild(tree, visible, o.id).length > 0,
                ).length;
                return (
                  <path
                    key={`pc-${child.id}`}
                    d={
                      boxes.length === 1
                        ? parentChildPathSingle(boxes[0]!, child, lane)
                        : parentChildPathFork(boxes[0]!, boxes[1]!, child, lane)
                    }
                    fill="none"
                    stroke="#a1a1aa"
                    strokeWidth={2}
                  />
                );
              })}
              {nodes.map((n) => {
                const p = n.person;
                const c = cardColors(p);
                const parents = getParents(tree, n.id).filter((x): x is Person => Boolean(x));
                const hiddenParents = parents.some((x) => !visible.has(x.id));
                const siblings = getSiblings(tree, n.id);
                const siblingsShown = siblings.every((x) => visible.has(x.id));
                const siblingsOpen = state.siblings.has(n.id) && siblingsShown;
                const kids = getChildren(tree, n.id);
                const hiddenKids = kids.filter((x) => !visible.has(x.id)).length;
                const kidsOpen = state.children.has(n.id) && hiddenKids === 0;
                const kidsText = kidsOpen
                  ? "− children"
                  : hiddenKids < kids.length
                    ? `+ ${hiddenKids} more`
                    : hiddenKids === 1
                      ? "+ 1 child"
                      : `+ ${hiddenKids} children`;
                const name = p.displayName ?? n.id;
                const unconfirmed = isUnconfirmed(p);
                const isSelected = panelId === n.id;
                const isFocus = n.id === state.focus;
                const open = () => setSelected(n.id);
                return (
                  <g key={n.id} transform={`translate(${n.x},${n.y})`}>
                    <g
                      data-person={n.id}
                      role="button"
                      tabIndex={0}
                      aria-label={`${p.displayName ?? n.id} ${yearRange(p)}`}
                      className="cursor-pointer outline-none [&:focus-visible>rect]:stroke-sky-600"
                      onClick={open}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.preventDefault();
                          open();
                        }
                      }}
                    >
                      <rect
                        width={CARD_W}
                        height={CARD_H}
                        rx={14}
                        fill={c.bg}
                        stroke={isSelected || isFocus ? "#0284c7" : unconfirmed ? "#d97706" : "rgba(0,0,0,0.12)"}
                        strokeWidth={isSelected ? 4 : isFocus ? 3 : unconfirmed ? 2 : 1}
                        strokeDasharray={unconfirmed && !isSelected && !isFocus ? "6 4" : undefined}
                      />
                      {/* WebKit bug 23113: nothing in here may create its own layer (no position,
                          transform, opacity), or iOS paints it at the SVG origin. */}
                      <foreignObject width={CARD_W} height={CARD_H} style={{ pointerEvents: "none" }}>
                        <div
                          style={{
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            boxSizing: "border-box",
                            height: CARD_H,
                            padding: "10px 6px 6px",
                            textAlign: "center",
                            lineHeight: 1.2,
                          }}
                        >
                          <Avatar person={p} photo={photoInfos[n.id]} size={76} />
                          <div
                            style={{
                              marginTop: 6,
                              color: c.name,
                              fontSize: 15,
                              fontWeight: 650,
                              display: "-webkit-box",
                              WebkitLineClamp: 2,
                              WebkitBoxOrient: "vertical",
                              overflow: "hidden",
                            }}
                          >
                            {p.displayName ?? n.id}
                          </div>
                          <div style={{ marginTop: 3, color: c.muted, fontSize: 13 }}>{yearRange(p)}</div>
                          <div
                            style={{
                              color: c.muted,
                              fontSize: 12,
                              maxWidth: "100%",
                              whiteSpace: "nowrap",
                              overflow: "hidden",
                              textOverflow: "ellipsis",
                            }}
                          >
                            {shortPlace(p)}
                          </div>
                        </div>
                      </foreignObject>
                    </g>
                    {/* As in the panel: offered only when pressing it changes what is on screen. */}
                    {siblings.length > 0 && (siblingsOpen || !siblingsShown) ? (
                      <CardButton
                        id={n.id}
                        x={17}
                        on={siblingsOpen}
                        label={`${siblingsOpen ? "Hide" : "Show"} brothers and sisters of ${name}`}
                        onPress={() => toggle("siblings", n.id)}
                      >
                        <g fill={siblingsOpen ? "#fff" : "#0369a1"}>
                          <circle cx={-3.5} cy={-3} r={2.8} />
                          <circle cx={4} cy={-2} r={2.4} />
                          <path d="M -8.5 6 a 5 5.5 0 0 1 10 0 Z M 1.5 6 a 4 4.5 0 0 1 7 -2.5 l 0 2.5 Z" />
                        </g>
                      </CardButton>
                    ) : null}
                    {!isFocus ? (
                      <CardButton id={n.id} x={CARD_W - 17} label={`Remove ${name} from view`} onPress={() => remove(n.id)}>
                        <path d="M -4.5 -4.5 L 4.5 4.5 M 4.5 -4.5 L -4.5 4.5" stroke="#3f3f46" strokeWidth={2} />
                      </CardButton>
                    ) : null}
                    {hiddenParents ? (
                      <g
                        data-person={n.id}
                        role="button"
                        tabIndex={0}
                        aria-label={`Show parents of ${p.displayName ?? n.id}`}
                        className="cursor-pointer outline-none [&:focus-visible>rect]:stroke-sky-600"
                        transform={`translate(${CARD_W / 2 - 48},${-TAB_H + 3})`}
                        onClick={() => {
                          anchorRef.current = n.id;
                          const next = clonePedigreeUrlState(state);
                          next.parents.add(n.id);
                          for (const x of parents) next.dismissed.delete(x.id);
                          push(next);
                        }}
                        onKeyDown={(e) => {
                          if (e.key === "Enter") (e.currentTarget as SVGGElement).dispatchEvent(new MouseEvent("click", { bubbles: true }));
                        }}
                      >
                        <rect width={96} height={24} rx={12} fill="#fff" stroke="#a1a1aa" />
                        <text x={48} y={16.5} textAnchor="middle" fontSize={13} fontWeight={600} fill="#0369a1">
                          + parents
                        </text>
                      </g>
                    ) : null}
                    {hiddenKids > 0 || kidsOpen ? (
                      <g
                        data-person={n.id}
                        role="button"
                        tabIndex={0}
                        aria-label={`${kidsOpen ? "Hide" : "Show"} children of ${name}`}
                        aria-pressed={kidsOpen}
                        className="cursor-pointer outline-none [&:focus-visible>rect]:stroke-sky-600"
                        transform={`translate(${CARD_W / 2 - 52},${CARD_H - 3})`}
                        onClick={() => toggle("children", n.id)}
                        onKeyDown={(e) => {
                          if (e.key === "Enter" || e.key === " ") {
                            e.preventDefault();
                            toggle("children", n.id);
                          }
                        }}
                      >
                        <rect width={104} height={24} rx={12} fill={kidsOpen ? "#0369a1" : "#fff"} stroke="#a1a1aa" />
                        <text x={52} y={16.5} textAnchor="middle" fontSize={13} fontWeight={600} fill={kidsOpen ? "#fff" : "#0369a1"}>
                          {kidsText}
                        </text>
                      </g>
                    ) : null}
                  </g>
                );
              })}
            </g>
          </g>
        </svg>
        {panelId ? (
          <PersonPanel
            tree={tree}
            photoInfos={photoInfos}
            id={panelId}
            state={state}
            visible={visible}
            onToggle={toggle}
            onFocus={focusOn}
            onRemove={remove}
            onClose={() => setSelected(null)}
          />
        ) : (
          <p className="pointer-events-none absolute bottom-2 left-3 text-xs text-zinc-400">
            Click a person for their story and relatives. Drag to move, scroll to zoom.
          </p>
        )}
      </div>
    </div>
  );
}

const PHONE_QUERY = "(max-width: 639px)";

function subscribePhone(onChange: () => void) {
  const mq = window.matchMedia(PHONE_QUERY);
  mq.addEventListener("change", onChange);
  return () => mq.removeEventListener("change", onChange);
}

function PedigreeChartLoaded({ tree, photoInfos }: { tree: FamilyTree; photoInfos: PhotoMap }) {
  const paramStr = useSearchParams().toString();
  const router = useRouter();
  const pathname = usePathname();
  const phone = useSyncExternalStore(subscribePhone, () => window.matchMedia(PHONE_QUERY).matches, () => false);
  const state = useMemo(() => parsePedigreeSearchParams(new URLSearchParams(paramStr), tree), [paramStr, tree]);

  const push = useCallback(
    (next: PedigreeUrlState) =>
      router.push(`${pathname}?${serializePedigreeSearchParams({ ...next, k: 1, x: 0, y: 0 })}`, { scroll: false }),
    [pathname, router],
  );
  const onFocus = useCallback((id: string) => push(pedigreeStateForNewFocus(tree, state, id)), [push, tree, state]);

  if (phone) return <PedigreePhone tree={tree} photoInfos={photoInfos} focus={state.focus} onFocus={onFocus} />;
  return <PedigreeCanvas tree={tree} photoInfos={photoInfos} state={state} push={push} onFocus={onFocus} />;
}

/** Depends on the URL and the screen width, so render only after mount. */
export function PedigreeChart(props: { tree: FamilyTree; photoInfos: PhotoMap }) {
  const mounted = useSyncExternalStore(
    () => () => {},
    () => true,
    () => false,
  );
  if (!mounted) return <div className="flex-1 bg-zinc-50" aria-busy />;
  return <PedigreeChartLoaded {...props} />;
}
