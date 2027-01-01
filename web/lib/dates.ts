const MONTHS = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];
const SHORT = MONTHS.map((m) => m.slice(0, 3).toUpperCase());
const QUALIFIERS: [RegExp, string][] = [
  [/^(ABT\.?|c\.|~)\s*/i, "about "],
  [/^BEF\.?\s+/i, "before "],
  [/^AFT\.?\s+/i, "after "],
];

/** Tree date as a reader would write it. Anything not recognised is returned unchanged. */
export function formatDate(raw: string): string {
  let rest = raw.trim();
  let qualifier = "";
  for (const [pattern, word] of QUALIFIERS) {
    if (pattern.test(rest)) {
      qualifier = word;
      rest = rest.replace(pattern, "");
      break;
    }
  }

  /* Years before 1000 are stored with a leading zero (0814). */
  const year = (y: string) => String(Number(y));

  let m = rest.match(/^(\d{4})-(\d{2})(?:-(\d{2}))?$/);
  if (m) {
    const month = MONTHS[Number(m[2]) - 1];
    if (!month) return raw;
    return `${qualifier}${m[3] ? `${Number(m[3])} ` : ""}${month} ${year(m[1]!)}`;
  }
  m = rest.match(/^(?:(\d{1,2}) )?([A-Za-z]{3}) (\d{4})$/);
  if (m) {
    const month = MONTHS[SHORT.indexOf(m[2]!.toUpperCase())];
    if (!month) return raw;
    return `${qualifier}${m[1] ? `${Number(m[1])} ` : ""}${month} ${year(m[3]!)}`;
  }
  /* English registration quarters. */
  m = rest.match(/^Q([1-4]) (\d{4})$/);
  if (m) {
    const quarter = ["January–March", "April–June", "July–September", "October–December"][Number(m[1]) - 1];
    return `${qualifier}${quarter} ${m[2]}`;
  }
  return /^\d{4}$/.test(rest) ? `${qualifier}${year(rest)}` : raw;
}
