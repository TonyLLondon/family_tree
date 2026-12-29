import sharp from "sharp";
import { loadRawPhotoMap, parseEntry } from "@/lib/photos";
import { CARD_KEY, cropKey, cropSquare, PORTRAIT_PIXELS } from "@/lib/portraits";
import { repoPath } from "@/lib/paths";
import { decodeUriPathSegment } from "@/lib/vaultLinks";

/**
 * Small copies of the portraits in `photo-map.json`, made at build time:
 * a face crop for the charts, and the whole picture (`card`) for listing cards.
 */
export const dynamic = "force-static";
/** Only listed portraits are served; nothing is resized on request. */
export const dynamicParams = false;

export function generateStaticParams() {
  const seen = new Map<string, { crop: string; path: string[] }>();
  for (const value of Object.values(loadRawPhotoMap())) {
    const entry = parseEntry(value);
    if (!entry) continue;
    for (const crop of [cropKey(entry.focal, entry.zoom), CARD_KEY]) {
      seen.set(`${crop}/${entry.src}`, { crop, path: entry.src.split("/") });
    }
  }
  return [...seen.values()];
}

export async function GET(_req: Request, context: { params: Promise<{ crop: string; path: string[] }> }) {
  const { crop, path } = await context.params;
  const source = repoPath(...path.map(decodeUriPathSegment));
  if (crop === CARD_KEY) {
    return webp(
      await sharp(source)
        .rotate()
        .resize({ width: 800, height: 600, fit: "outside", withoutEnlargement: true })
        .flatten({ background: "#ffffff" })
        .webp({ quality: 80 })
        .toBuffer(),
    );
  }

  // Rotate first, so the width and height are the ones the browser would see.
  const { data, info } = await sharp(source)
    .rotate()
    .flatten({ background: "#ffffff" })
    .raw()
    .toBuffer({ resolveWithObject: true });
  const raw = { width: info.width, height: info.height, channels: info.channels };

  const { side, left, top } = cropSquare(info.width, info.height, crop);
  // A wide picture can be shorter than the square; pad it with white.
  const above = Math.max(0, -top);
  const height = Math.min(side - above, info.height - Math.max(0, top));
  const face = await sharp(data, { raw })
    .extract({ left, top: Math.max(0, top), width: side, height })
    .extend({ top: above, bottom: side - above - height, background: "#ffffff" })
    .raw()
    .toBuffer();

  const image = await sharp(face, { raw: { ...raw, width: side, height: side } })
    .resize({ width: PORTRAIT_PIXELS, height: PORTRAIT_PIXELS, withoutEnlargement: true })
    .webp({ quality: 80 })
    .toBuffer();
  return webp(image);
}

function webp(image: Buffer) {
  return new Response(new Uint8Array(image), {
    headers: { "Content-Type": "image/webp", "Cache-Control": "public, max-age=86400" },
  });
}
