import Link from "next/link";
import { SiteNav } from "@/components/SiteNav";
import { MasterSearch } from "@/components/MasterSearch";
import { StoryCarousel, type StorySlide } from "@/components/StoryCarousel";
import { RandomizedPortraits, type PortraitEntry } from "@/components/RandomizedPortraits";
import { loadFamilyTree, getYearSpan } from "@/lib/tree";
import { buildAncestorTree, maxAncestorRingGeneration } from "@/lib/genealogy";
import { LEWIS_LINEAGE_FOCUS_ID } from "@/lib/lewisLineageFocus";
import { buildPhotoInfoMap } from "@/lib/photos";
import { getTopicSlugs, countBiographicalPersonPages } from "@/lib/content";
import { getSiteSearchItems } from "@/lib/siteSearchIndex";
import { getAllSourcePageSlugs } from "@/lib/sourceResolver";
import { buildAllStoryCards } from "@/lib/browse";

function getAllPortraits(): PortraitEntry[] {
  const tree = loadFamilyTree();
  const allIds = Object.keys(tree.people);
  const infoMap = buildPhotoInfoMap(allIds);
  const seen = new Set<string>();
  const out: PortraitEntry[] = [];
  for (const id of allIds) {
    const info = infoMap[id];
    if (!info) continue;
    if (seen.has(info.url)) continue;
    seen.add(info.url);
    const person = tree.people[id];
    if (!person) continue;
    const slug = person.personPage?.replace(/^people\//, "").replace(/\.md$/, "") ?? "";
    if (!slug) continue;
    out.push({ id, name: person.displayName ?? id, photo: info.url, slug, focal: info.focal, zoom: info.zoom });
  }
  return out;
}

function getStorySlides(): StorySlide[] {
  return buildAllStoryCards();
}

export default function HomePage() {
  const tree = loadFamilyTree();
  // Same figures as the fan chart and the People list.
  const generationCount = maxAncestorRingGeneration(buildAncestorTree(tree, LEWIS_LINEAGE_FOCUS_ID, 64));
  const yearSpan = getYearSpan(tree);
  const allPortraits = getAllPortraits();
  const storySlides = getStorySlides();
  const topicCount = getTopicSlugs().filter((s) => s !== "index").length;
  const personPageCount = countBiographicalPersonPages();
  const sourcePageCount = getAllSourcePageSlugs().length;
  const siteSearchItems = getSiteSearchItems();

  return (
    <div className="flex min-h-dvh flex-col bg-white">
      <SiteNav />

      <main
        id="main-content"
        tabIndex={-1}
        className="flex flex-1 flex-col outline-none focus-visible:ring-2 focus-visible:ring-sky-500 focus-visible:ring-offset-2"
      >
      {/* Hero */}
      <section className="relative overflow-hidden border-b border-zinc-100 bg-linear-to-br from-zinc-50 via-white to-sky-50">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:py-24">
          <p className="mb-3 text-sm font-medium uppercase tracking-widest text-sky-700/70">
            The Lewis Line
          </p>
          <h1 className="font-serif text-4xl font-bold tracking-tight text-zinc-900 sm:text-6xl">
            Lewis · Evans · Zerauschek · Cerpa
          </h1>
          <p className="mt-4 max-w-2xl text-lg leading-relaxed text-zinc-600">
            {generationCount} generations from South Wales and London to Chile — through Qajar Persia,
            Habsburg Dalmatia, and Baltic Tallinn. Pieced together from parish registers,
            military citations, diplomatic letters, and family portraits.
          </p>
          <MasterSearch items={siteSearchItems} />
          <div className="mt-6 flex flex-wrap items-center gap-x-6 gap-y-1 text-sm text-zinc-500">
            <span><strong className="text-zinc-900">{personPageCount}</strong> people</span>
            <span><strong className="text-zinc-900">{generationCount}</strong> generations</span>
            <span><strong className="text-zinc-900">{yearSpan}</strong> years</span>
            <span><strong className="text-zinc-900">{storySlides.length}</strong> stories</span>
            <span><strong className="text-zinc-900">{topicCount}</strong> topics</span>
          </div>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              href="/chart"
              className="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-sky-700"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10"/><path d="M2 12h20"/></svg>
              Family tree
            </Link>
            <Link
              href="/people"
              className="inline-flex items-center gap-2 rounded-lg border border-zinc-300 bg-white px-5 py-2.5 text-sm font-semibold text-zinc-700 shadow-sm transition hover:bg-zinc-50"
            >
              Browse all people
            </Link>
          </div>
        </div>
      </section>

      {/* Narrative carousel */}
      <StoryCarousel slides={storySlides} />

      {/* Featured portraits — randomized on each visit */}
      <RandomizedPortraits portraits={allPortraits} />

      {/* Quick links grid */}
      <section className="py-14">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="mb-8 font-serif text-2xl font-bold tracking-tight text-zinc-900">Explore</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {([
              { href: "/people", label: "People", desc: `${personPageCount} biographical pages`, icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg> },
              { href: "/sources", label: "Sources", desc: `${sourcePageCount} records and documents`, icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg> },
              { href: "/topics", label: "Topics", desc: "Places, institutions, themes", icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg> },
              { href: "/chart", label: "Family tree", desc: "Ancestor fan chart", icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10"/><path d="M2 12h20"/></svg> },
            ]).map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="group flex items-start gap-3 rounded-lg border border-zinc-200 bg-white p-4 transition hover:border-sky-200 hover:shadow-sm"
              >
                <span className="mt-0.5 flex-none text-zinc-400 group-hover:text-sky-600 transition">{item.icon}</span>
                <div>
                  <h3 className="font-semibold text-zinc-800 group-hover:text-sky-700">{item.label}</h3>
                  <p className="text-xs text-zinc-500">{item.desc}</p>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-zinc-200/60 bg-zinc-50 py-10 text-center">
        <div className="mx-auto flex flex-col items-center gap-2">
          <svg width="24" height="24" viewBox="0 0 32 32" aria-hidden="true" className="text-zinc-300">
            <line x1="16" y1="29" x2="16" y2="18" stroke="currentColor" strokeWidth="3" strokeLinecap="round"/>
            <line x1="16" y1="18" x2="10" y2="12" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"/>
            <line x1="16" y1="18" x2="22" y2="12" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"/>
            <line x1="10" y1="12" x2="6" y2="6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            <line x1="10" y1="12" x2="14" y2="6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            <line x1="22" y1="12" x2="18" y2="6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            <line x1="22" y1="12" x2="26" y2="6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
            <circle cx="6" cy="5" r="2.2" fill="currentColor" opacity="0.6"/>
            <circle cx="14" cy="5" r="2.2" fill="currentColor" opacity="0.6"/>
            <circle cx="18" cy="5" r="2.2" fill="currentColor" opacity="0.6"/>
            <circle cx="26" cy="5" r="2.2" fill="currentColor" opacity="0.6"/>
          </svg>
          <p className="font-serif text-sm text-zinc-400">
            Lewis · Evans · Zerauschek · Cerpa
          </p>
          <p className="text-xs text-zinc-400/70">
            {personPageCount} people · {generationCount} generations · {yearSpan} years · {storySlides.length} stories · {topicCount} topics
          </p>
        </div>
      </footer>
      </main>
    </div>
  );
}
