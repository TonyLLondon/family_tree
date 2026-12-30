/** Field dumps from a record's header, not a description of it. */
const FIELD_DUMP = /^(Source( record)?|Research|Collection|Archive|FamilySearch (persona )?(ID|Record)( ID)?)\s*:?\s*[^.]{0,20}(:|\s[A-Z0-9]{4}-)/;
/** Sentences about our files and tools. */
const WORKING_NOTE = /\.(py|md|ya?ml|txt|pdf)\b|\b(research|archive|media|sources)\/|legacy import|\bvault\b|\bcorpus\b|\brepo\b|playbook|wishlist|canonical|record id|ark:/i;

/** A listing summary fit for a reader, or nothing. */
export function readerSummary(blurb: string | undefined): string | undefined {
  const text = blurb?.trim();
  if (!text || FIELD_DUMP.test(text)) return undefined;
  const kept = text
    .split(/(?<=[.!?])\s+(?=[A-Z“"(])/)
    .filter((sentence) => !WORKING_NOTE.test(sentence))
    .join(" ");
  return kept || undefined;
}
