/**
 * Draws the maps of the Royal Dalmatian Regiment's campaigns of 1809 and 1812 for the story
 * "The General and the Diary", from the route-*.json files in the diary's corpus folder.
 *
 *   node web/scripts/draw-regiment-route.mjs <folder with Natural Earth geojson>
 *
 * The folder holds ne_50m_land, ne_50m_lakes, ne_10m_rivers_lake_centerlines and ne_10m_rivers_europe (.geojson) from
 * https://github.com/nvkelso/natural-earth-vector (public domain).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { geoConicConformal, geoPath } from "d3";
import sharp from "sharp";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const OUT_DIR = path.join(ROOT, "media/context/simeone-diary");
const readRoute = (years) =>
  JSON.parse(fs.readFileSync(path.join(ROOT, `sources/corpus/addobbati-reggimento-reale-dalmata-1899/route-${years}.json`), "utf8"));
const route = { ...readRoute("1809-1810"), ...readRoute("1812-1813") };
const load = (name) => JSON.parse(fs.readFileSync(path.join(process.argv[2], `${name}.geojson`), "utf8"));
const land = load("ne_50m_land");
const lakes = load("ne_50m_lakes");
const rivers = load("ne_10m_rivers_lake_centerlines");
const smallRivers = load("ne_10m_rivers_europe");

const SEA = "#cfdde2", LAND = "#f4ecd9", RIVER = "#9dbccb", INK = "#2b2622", RED = "#b3402a", BLUE = "#1f4e79", GREEN = "#4d7a33";
const W = 1600;
const ZARA = [15.23, 44.12];
const esc = (s) => s.replace(/&/g, "&amp;");

const stop = (leg, diary) => {
  const s = route[leg].find((x) => x.diary.startsWith(diary));
  if (!s) throw new Error(`No stop ${diary}`);
  return s.at;
};

/** One map panel. labels: [longitude/latitude, lines, dx, dy, anchor, colour] */
function panel({ id, height, box, legs, labels, waters, heading, headingColour, size, minArrow = 70, extraDots = [], detail = false }) {
  const proj = geoConicConformal().parallels([48, 56]).rotate([-(box[0] + box[2]) / 2, 0]);
  const corners = { type: "MultiPoint", coordinates: [[box[0], box[1]], [box[2], box[1]], [box[0], box[3]], [box[2], box[3]]] };
  proj.fitExtent([[0, 0], [W, height]], corners).clipExtent([[-20, -20], [W + 20, height + 20]]);
  const p = geoPath(proj);
  const xy = (at) => proj(at);
  let svg = `<clipPath id="${id}"><rect width="${W}" height="${height}"/></clipPath><g clip-path="url(#${id})">`;
  svg += `<rect width="${W}" height="${height}" fill="${SEA}"/><path d="${p(land)}" fill="${LAND}" stroke="#a9b7b5" stroke-width="1.5"/>`;
  svg += `<path d="${p(rivers)}" fill="none" stroke="${RIVER}" stroke-width="2.5"/><path d="${p(lakes)}" fill="${SEA}"/>`;
  if (detail) svg += `<path d="${p(smallRivers)}" fill="none" stroke="${RIVER}" stroke-width="2.5"/>`;
  for (const [at, text, rot = 0] of waters) {
    const [x, y] = xy(at);
    svg += `<text x="${x}" y="${y}" transform="rotate(${rot} ${x} ${y})" font-size="${size * 0.8}" font-style="italic" fill="#54788a" text-anchor="middle">${text}</text>`;
  }
  for (const { stops, colour, shift = 0, dashedFrom = Infinity } of legs) {
    const pts = stops.map((s) => xy(s.at));
    for (let i = 1; i < pts.length; i++) {
      const [ax, ay] = pts[i - 1], [bx, by] = pts[i];
      const len = Math.hypot(bx - ax, by - ay);
      const nx = (-(by - ay) / len) * shift, ny = ((bx - ax) / len) * shift;
      const dash = i >= dashedFrom ? ` stroke-dasharray="4 16"` : "";
      svg += `<line x1="${ax + nx}" y1="${ay + ny}" x2="${bx + nx}" y2="${by + ny}" stroke="${colour}" stroke-width="7" stroke-linecap="round"${dash}/>`;
      if (len > minArrow && !dash) {
        const a = (Math.atan2(by - ay, bx - ax) * 180) / Math.PI;
        svg += `<path d="M-15,-15 L15,0 L-15,15 Z" fill="${colour}" transform="translate(${ax + (bx - ax) * 0.6 + nx} ${ay + (by - ay) * 0.6 + ny}) rotate(${a})"/>`;
      }
    }
  }
  for (const stops of [...legs.map((l) => l.stops), extraDots])
    for (const s of stops) {
      const [x, y] = xy(s.at);
      svg += `<circle cx="${x}" cy="${y}" r="8" fill="#fff" stroke="${INK}" stroke-width="4"/>`;
    }
  for (const [at, lines, dx, dy, anchor = "start", colour = INK] of labels) {
    const [x, y] = xy(at);
    lines.forEach((t, i) => {
      const fs_ = i === 0 ? size : size * 0.8;
      svg += `<text x="${x + dx}" y="${y + dy + i * size * 0.98}" font-size="${fs_}" font-weight="${i === 0 ? 700 : 400}" fill="${i === 0 ? INK : colour}" text-anchor="${anchor}" stroke="${LAND}" stroke-width="7" stroke-linejoin="round" paint-order="stroke">${esc(t)}</text>`;
    });
  }
  if (heading) svg += `<text x="28" y="56" font-size="42" font-weight="700" fill="${headingColour}" stroke="${LAND}" stroke-width="8" paint-order="stroke">${heading}</text>`;
  return `${svg}</g>`;
}

async function save(name, height, body) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${height}" font-family="Georgia, serif">${body}</svg>`;
  await sharp(Buffer.from(svg)).png({ palette: true }).toFile(path.join(OUT_DIR, name));
}

const { out, back } = route;
const H1 = 1240;
const key = `<g transform="translate(620 ${H1 - 190})"><rect width="610" height="164" rx="8" fill="#fffaf0" stroke="#b9ab8e" stroke-width="2"/>
<line x1="28" y1="42" x2="98" y2="42" stroke="${RED}" stroke-width="8"/><text x="118" y="53" font-size="31">Out, February to September 1812</text>
<line x1="28" y1="84" x2="98" y2="84" stroke="${BLUE}" stroke-width="8"/><text x="118" y="95" font-size="31">Back, from October 1812</text>
<line x1="32" y1="126" x2="98" y2="126" stroke="${BLUE}" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 16"/><text x="118" y="137" font-size="31">Way home, road not recorded</text></g>`;
await save(
  "regiment-route-1812-overview.png",
  H1,
  panel({
    id: "a", height: H1, box: [6.5, 43.4, 39.5, 57.6], size: 36, minArrow: 110, extraDots: [{ at: ZARA }],
    legs: [
      { stops: out, colour: RED, shift: -5 },
      { stops: back, colour: BLUE, shift: -5, dashedFrom: back.length - 1 },
    ],
    waters: [[[18.6, 55.9], "Baltic Sea"], [[14.6, 43.9], "Adriatic", 35]],
    labels: [
      [ZARA, ["Zara"], 20, 12],
      [stop("out", "Bassano"), ["Bassano"], -20, 0, "end"],
      [stop("back", "Venice"), ["Venice"], 20, 14],
      [stop("out", "Innsbruck"), ["Innsbruck"], 20, 8],
      [stop("out", "Augsburg"), ["Augsburg"], 20, 14],
      [stop("out", "Glogau"), ["Glogau"], -20, -14, "end"],
      [stop("back", "Marienwerder"), ["Marienwerder"], -18, -14, "end"],
      [stop("back", "Kovno"), ["Kovno"], -12, -24, "end"],
      [stop("back", "Vilna"), ["Vilna"], 4, -26],
      [stop("out", "Vitebsk"), ["Vitebsk"], -14, -26, "end"],
      [stop("back", "Smolensk"), ["Smolensk"], 4, 50],
      [stop("out", "Petrovskoe"), ["Moscow"], -4, -28, "middle"],
      [stop("back", "River Berezina"), ["Berezina"], 0, 50, "middle"],
    ],
  }) + `<g>${key}</g>`,
);

const PH = 640;
const box = [23.2, 53.5, 38.4, 56.4];
const waters = [];
await save(
  "regiment-route-1812-russia.png",
  PH * 2 + 12,
  panel({
    id: "b", height: PH, box, size: 31, waters, heading: "Out: July to September 1812", headingColour: RED,
    legs: [{ stops: out.slice(out.findIndex((s) => s.diary === "Pilony")), colour: RED, shift: -5 }],
    labels: [
      [stop("out", "Pilony"), ["Niemen", "1 July"], -14, -58, "start", RED],
      [stop("out", "Smorgon"), ["Smorgon", "July"], 14, 40, "start", RED],
      [stop("out", "Vitebsk"), ["Vitebsk", "28 July"], -6, 48, "middle", RED],
      [stop("out", "Surazh"), ["Surazh", "29 July"], 0, -58, "middle", RED],
      [stop("out", "Smolensk"), ["Smolensk", "20 August"], 6, 46, "start", RED],
      [stop("out", "Dorogobuzh"), ["Dorogobuzh"], 10, 44, "start", RED],
      [stop("out", "Vyazma"), ["Vyazma"], -4, -26, "end", RED],
      [stop("out", "Mozhaisk"), ["Borodino", "8 September"], 6, 44, "start", RED],
      [stop("out", "Petrovskoe"), ["Moscow", "15 September"], 10, -58, "middle", RED],
    ],
  }) +
    `<g transform="translate(0 ${PH + 12})">` +
    panel({
      id: "c", height: PH, box, size: 31, waters, heading: "Back: October to December 1812", headingColour: BLUE,
      legs: [{ stops: back.slice(0, back.findIndex((s) => s.diary === "Kovno") + 1), colour: BLUE }],
      labels: [
        [stop("back", "Petrovskoe"), ["Moscow", "19 October"], 10, -58, "middle", BLUE],
        [stop("back", "Maloyaroslavets"), ["Maloyaroslavets", "24 October"], 0, 46, "middle", BLUE],
        [stop("back", "Vyazma"), ["Vyazma"], -4, -34, "middle", BLUE],
        [stop("back", "Dorogobuzh"), ["Dorogobuzh", "6 November"], 6, 46, "start", BLUE],
        [stop("back", "River Vop"), ["River Vop", "9 November"], -10, -58, "middle", BLUE],
        [stop("back", "Smolensk"), ["Smolensk", "13 November"], -20, -44, "end", BLUE],
        [stop("back", "Krasny"), ["Krasny", "16 November"], 6, 46, "start", BLUE],
        [stop("back", "River Berezina"), ["Berezina", "28 November"], 0, 46, "middle", BLUE],
        [stop("back", "Vilna"), ["Vilna", "9 December"], 14, 46, "start", BLUE],
        [stop("back", "Kovno"), ["Kovno", "12 December"], 0, -54, "start", BLUE],
      ],
    }) +
    "</g>",
);

const legend = (x, y, w, rows) =>
  `<g transform="translate(${x} ${y})"><rect width="${w}" height="${rows.length * 44 + 28}" rx="8" fill="#fffaf0" stroke="#b9ab8e" stroke-width="2"/>` +
  rows
    .map(([colour, text], i) => `<line x1="24" y1="${38 + i * 44}" x2="84" y2="${38 + i * 44}" stroke="${colour}" stroke-width="8"/><text x="104" y="${48 + i * 44}" font-size="30">${text}</text>`)
    .join("") +
  "</g>";

const { first, second, summer, autumn, home } = route;
await save(
  "regiment-route-1809-raab.png",
  1230,
  panel({
    id: "d", height: 1230, box: [11.2, 45.1, 18.1, 48.4], size: 34, minArrow: 90, detail: true,
    legs: [
      { stops: first, colour: RED, shift: -5 },
      { stops: second, colour: BLUE, shift: 5 },
    ],
    waters: [[[13.2, 45.3], "Adriatic"]],
    labels: [
      [stop("first", "Malghera"), ["Venice", "23 April"], 24, 26, "start", RED],
      [stop("first", "Treviso"), ["Treviso", "6 May"], -22, -8, "end", RED],
      [stop("first", "Dignano"), ["Tagliamento", "11 May"], -22, -36, "end", RED],
      [stop("second", "Stalli"), ["Plöcken Pass", "27 May"], -20, -14, "end", BLUE],
      [stop("first", "Tarvis"), ["Tarvisio", "16–17 May"], 28, 36, "start", RED],
      [stop("first", "Villach"), ["Villach"], 20, 34],
      [stop("first", "Judenburg"), ["Judenburg"], 16, 42, "start"],
      [stop("first", "Leoben"), ["Leoben"], -20, -46, "end"],
      [stop("first", "Wiener Neustadt"), ["Wiener Neustadt"], -10, -28, "middle"],
      [stop("second", "Steinamanger"), ["Steinamanger"], -22, 24, "end"],
      [stop("first", "Pápa"), ["Pápa", "13 June"], 22, 20, "start", RED],
      [stop("first", "Raab"), ["Raab", "14 June"], 0, -58, "middle"],
    ],
  }) + legend(1010, 1080, 520, [[RED, "1st Battalion"], [BLUE, "2nd Battalion"]]),
);
await save(
  "regiment-route-1809-tyrol.png",
  1150,
  panel({
    id: "e", height: 1150, box: [10.8, 45.2, 18, 48.4], size: 34, minArrow: 90, detail: true,
    legs: [
      { stops: summer, colour: BLUE, shift: -5 },
      { stops: autumn, colour: RED, shift: 5 },
      { stops: home, colour: GREEN },
    ],
    waters: [[[13.3, 45.3], "Adriatic"]],
    labels: [
      [stop("summer", "Raab"), ["Raab", "28 June"], 10, 48, "middle", BLUE],
      [stop("summer", "Pressburg"), ["Pressburg", "1–13 July"], 22, -16, "start", BLUE],
      [stop("summer", "Wiener Neustadt"), ["Wiener Neustadt", "19 July"], -22, -30, "end", BLUE],
      [stop("summer", "Leoben"), ["Leoben", "23 July"], -14, -58, "middle", BLUE],
      [stop("summer", "Klagenfurt"), ["Klagenfurt", "to 18 October"], 20, 34, "start", BLUE],
      [stop("autumn", "Spittal"), ["Spittal", "21–28 October"], -40, 82, "middle", RED],
      [stop("summer", "Lienz"), ["Lienz", "3 August"], 0, -58, "middle", BLUE],
      [stop("autumn", "Brixen"), ["Brixen", "12 November"], 0, -92, "middle", RED],
      [stop("autumn", "Bolzano"), ["Bolzano", "17 November"], 22, 30, "start", RED],
      [stop("home", "Bassano"), ["Bassano", "20 March"], -22, 20, "end", GREEN],
      [stop("home", "Venice"), ["Venice", "25 March"], 22, 20, "start", GREEN],
    ],
  }) + legend(900, 946, 640, [[BLUE, "June to August 1809"], [RED, "October to November 1809"], [GREEN, "Home, March 1810"]]),
);
