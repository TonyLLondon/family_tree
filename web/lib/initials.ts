/** First and last initial of a name, shown where a portrait is missing or still loading. */
export function initialsOf(name: string | undefined): string {
  return (name ?? "?")
    .split(/\s+/)
    .filter((w) => /^\p{L}/u.test(w))
    .map((w) => w[0]!.toUpperCase())
    .filter((_, i, all) => i === 0 || i === all.length - 1)
    .join("");
}
