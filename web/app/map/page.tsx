import Link from "next/link";
import { SiteNav } from "@/components/SiteNav";
import { FamilyMapLoader } from "@/components/FamilyMapLoader";
import { loadFamilyTree } from "@/lib/tree";
import { buildMapData, MAP_START_YEAR } from "@/lib/geo";

export const metadata = {
  title: "Map – The Lewis Line",
  description: `Where the family\u2019s direct ancestors were born, lived, died and were buried, from ${MAP_START_YEAR} to today.`,
};

export default function MapPage() {
  const tree = loadFamilyTree();
  const data = buildMapData(tree);

  return (
    <div className="flex h-dvh flex-col bg-white">
      <SiteNav />
      <main
        id="main-content"
        tabIndex={-1}
        className="flex min-h-0 min-w-0 flex-1 flex-col outline-none focus-visible:ring-2 focus-visible:ring-sky-500 focus-visible:ring-offset-2"
      >
        <div className="flex items-center gap-4 border-b border-zinc-100 bg-white px-4 py-1.5 text-xs">
          <Link
            href="/map/london"
            className="shrink-0 whitespace-nowrap rounded-full border border-sky-200 bg-sky-50 px-3 py-1 font-medium text-sky-700 transition hover:bg-sky-100"
          >
            London street map &rarr;
          </Link>
          <span className="min-w-0 text-zinc-400">
            Islington, Clerkenwell &amp; Holloway addresses 1851&ndash;1926
          </span>
          <span className="ml-auto hidden shrink-0 text-zinc-500 sm:inline">
            Direct ancestors from {MAP_START_YEAR} to today
          </span>
        </div>
        <FamilyMapLoader data={data} />
      </main>
    </div>
  );
}
