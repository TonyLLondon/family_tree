/**
 * The surname in a tree display name, where it is written in capitals
 * ("Giuseppe ROVARO BRIZZI"). Names without capitals fall back to the last word;
 * a single given name has no surname.
 */
export function surnameOf(displayName: string): string | null {
  const words = displayName.replace(/\([^)]*\)|“[^”]*”|"[^"]*"/g, " ").split(/\s+/).filter(Boolean);
  const capitals = words.filter((w) => /^(Mc|Mac)?[\p{Lu}'’.-]{2,}$/u.test(w) && /\p{Lu}{2}|'\p{Lu}/u.test(w));
  if (capitals.length > 0) return capitals.join(" ");
  return words.length > 1 ? words[words.length - 1]!.toUpperCase() : null;
}
