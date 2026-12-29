/**
 * Small square face crops for the charts. The framing from `photo-map.json`
 * travels in the URL, so a changed crop is a new file.
 */

export const PORTRAIT_PIXELS = 300; // circles are at most 112 CSS px
/** The whole picture, small: for rectangular listing cards. */
export const CARD_KEY = "card";

/** `/files/…` address of a listed portrait → its card-sized copy. */
export function cardPortraitUrl(url: string): string {
  return url.replace("/files/", `/portraits/${CARD_KEY}/`);
}

/** `[0.45, 0.25]` at zoom 3.2 → `320-45-25`. */
export function cropKey(focal: [number, number], zoom: number): string {
  return [zoom, focal[0], focal[1]].map((n) => Math.round(n * 100)).join("-");
}

export function parseCropKey(key: string): { zoom: number; fx: number; fy: number } {
  const [zoom, fx, fy] = key.split("-").map((n) => Number(n) / 100);
  return { zoom: zoom!, fx: fx!, fy: fy! };
}

/** The square of the source that `faceCropStyle` shows in a square box. */
export function cropSquare(width: number, height: number, key: string) {
  const { zoom, fx, fy } = parseCropKey(key);
  // Up to zoom 1 the picture covers the box; beyond it, its width is zoom × the box.
  const side = Math.round(zoom > 1 ? width / zoom : Math.min(width, height));
  return { side, left: Math.round((width - side) * fx), top: Math.round((height - side) * fy) };
}
