import fs from "fs";
import { repoPath, WEB_ROOT } from "./paths";
import path from "path";
import type { AddressEntry, AddressPerson, LondonAddressData } from "@/components/LondonAddressMap";

/**
 * The London map is built from the filed records. Each corpus bundle on the map has a
 * `household.json` (address, position, person links); the names, relationships, ages and
 * occupations are read from the table in its `transcription.md`.
 */
type Household = {
  address: string;
  area: string;
  lat: number;
  lng: number;
  family: string;
  year: number;
  source: string;
  note?: string;
  /** Keyed by "Name, Relationship" exactly as the table has them. */
  links?: Record<string, string>;
  /** For records with no household table, such as a newspaper report. */
  people?: AddressPerson[];
};

/** Index transcripts mark unreadable words with "?"; leave those off the map. */
const readable = (cell: string | undefined) => (cell && !/\?|^—$/.test(cell) ? cell : "");

function tableRows(markdown: string): Record<string, string>[] {
  const lines = markdown.split("\n");
  const cells = (line: string) => line.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
  for (let i = 0; i < lines.length; i++) {
    if (!lines[i].startsWith("|")) continue;
    const head = cells(lines[i]);
    if (!head.includes("Name") || !head.some((h) => h.startsWith("Relation"))) continue;
    const rows: Record<string, string>[] = [];
    for (let j = i + 2; lines[j]?.startsWith("|"); j++) {
      const row = cells(lines[j]);
      rows.push(Object.fromEntries(head.map((h, k) => [h, row[k] ?? ""])));
    }
    return rows;
  }
  return [];
}

function people(household: Household, transcription: string): AddressPerson[] {
  if (household.people) return household.people;
  return tableRows(transcription).map((row) => {
    const column = (start: string) => Object.entries(row).find(([k]) => k.startsWith(start))?.[1];
    const relation = column("Relation") ?? "";
    const slug = household.links?.[`${row.Name}, ${relation}`];
    const age = readable(column("Age"))?.replace(/ y \d+ m$/, "");
    const detail = [readable(relation), age, readable(column("Occupation"))].filter(Boolean).join(", ");
    return { name: row.Name.replace(/[[\]]/g, ""), detail, ...(slug ? { slug } : {}) };
  });
}

export function loadLondonAddresses(): LondonAddressData {
  const families = JSON.parse(
    fs.readFileSync(path.join(WEB_ROOT, "london-families.json"), "utf8"),
  ) as LondonAddressData["families"];
  const corpus = repoPath("sources/corpus");
  const addresses = new Map<string, LondonAddressData["addresses"][number]>();

  for (const slug of fs.readdirSync(corpus).sort()) {
    const file = path.join(corpus, slug, "household.json");
    if (!fs.existsSync(file)) continue;
    const household = JSON.parse(fs.readFileSync(file, "utf8")) as Household;
    const transcription = path.join(corpus, slug, "transcription.md");
    const entry: AddressEntry = {
      year: household.year,
      source: household.source,
      corpusSlug: slug,
      people: people(household, fs.existsSync(transcription) ? fs.readFileSync(transcription, "utf8") : ""),
      ...(household.note ? { note: household.note } : {}),
    };
    // One marker for each family at each address, however many records name it.
    const id = `${household.family} ${household.address} ${household.area}`.toLowerCase().replace(/[^a-z0-9]+/g, "-");
    const at = addresses.get(id);
    if (at) at.entries.push(entry);
    else {
      const { address, area, lat, lng, family } = household;
      addresses.set(id, { id, address, area, lat, lng, familyId: family, entries: [entry] });
    }
  }

  const list = [...addresses.values()];
  for (const a of list) a.entries.sort((x, y) => x.year - y.year);
  list.sort((a, b) => a.entries[0].year - b.entries[0].year);
  return { families, addresses: list };
}
