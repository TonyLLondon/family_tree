import Link from "next/link";
import type { PersonTimeline as PersonTimelineData, TimelineStatus } from "@/lib/personTimeline";

const STATUS_LABEL: Record<TimelineStatus, string> = {
  confirmed: "Record",
  reported: "Reported",
  uncertain: "Unsettled",
};

const STATUS_CLASS: Record<TimelineStatus, string> = {
  confirmed: "bg-emerald-50 text-emerald-800 ring-emerald-200",
  reported: "bg-sky-50 text-sky-800 ring-sky-200",
  uncertain: "bg-amber-50 text-amber-900 ring-amber-200",
};

function yearOf(date: string): string {
  const m = date.match(/^(\d{4})/);
  return m ? m[1] : date;
}

const SHOWN = 6;

function EventList({ events, previous }: { events: PersonTimelineData["events"]; previous: string | null }) {
  return (
    <ol className="relative px-4 py-6 sm:px-8">
      <span
        className="absolute hidden sm:block bottom-8 left-[1.35rem] top-8 w-px bg-zinc-200 sm:left-[6.35rem]"
        aria-hidden
      />
      {events.map((event, index) => {
        const year = yearOf(event.date);
        const before = index > 0 ? events[index - 1]!.date : previous;
        const prevYear = before ? yearOf(before) : null;
        const showYear = year !== prevYear;
        return (
          <li key={event.id} className="relative grid gap-3 pb-8 last:pb-0 sm:grid-cols-[5.5rem_1fr] sm:gap-6">
            {/* On a phone a repeated year would leave an empty row, so the whole marker goes. */}
            <div className={`${showYear ? "flex" : "hidden"} items-start gap-3 sm:block sm:pt-1`}>
              <span className="relative z-10 mt-1.5 h-3 w-3 shrink-0 rounded-full border-2 border-white bg-sky-600 shadow-sm sm:absolute sm:left-[5.95rem] sm:mt-2" />
              <p className="font-serif text-lg font-semibold tabular-nums text-zinc-900 sm:text-right">
                {showYear ? year : <span className="sr-only">{year}</span>}
              </p>
            </div>
            <article className="border-l-2 border-zinc-200 pl-4 sm:ml-4 sm:rounded-xl sm:border sm:border-zinc-100 sm:bg-zinc-50/60 sm:p-4">
              <div className="flex flex-wrap items-center gap-2">
                <time className="text-xs font-semibold uppercase tracking-wide text-zinc-500" dateTime={event.date}>
                  {event.dateLabel}
                </time>
                <span
                  className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ring-inset ${STATUS_CLASS[event.status]}`}
                >
                  {STATUS_LABEL[event.status]}
                </span>
              </div>
              <h3 className="mt-1 font-serif text-lg font-semibold text-zinc-900">
                {event.title}
              </h3>
              {event.place ? (
                <p className="mt-0.5 text-sm text-zinc-500">{event.place}</p>
              ) : null}
              <p className="mt-2 text-sm leading-relaxed text-zinc-700">{event.summary}</p>
              {event.href ? (
                <p className="mt-3 text-sm">
                  <Link href={event.href} className="font-medium text-sky-700 hover:underline">
                    {event.hrefLabel ?? "Source"}
                  </Link>
                </p>
              ) : null}
            </article>
          </li>
        );
      })}
    </ol>
  );
}

export function PersonTimeline({ timeline }: { timeline: PersonTimelineData }) {
  const events = [...timeline.events].sort((a, b) => a.date.localeCompare(b.date));
  /* A long life pushes the story far down the page: open with the first few events. */
  const shown = events.length > SHOWN + 2 ? SHOWN : events.length;

  return (
    <section
      id="timeline"
      className="mb-12 scroll-mt-20 overflow-hidden rounded-2xl border border-zinc-200 bg-white shadow-sm"
      aria-labelledby="person-timeline-heading"
    >
      <div className="border-b border-zinc-100 bg-zinc-50/80 px-5 py-4 sm:px-6">
        <p className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
          Chronology
        </p>
        <h2
          id="person-timeline-heading"
          className="mt-1 font-serif text-2xl font-semibold tracking-tight text-zinc-900"
        >
          {timeline.title}
        </h2>
        {timeline.intro ? (
          <p className="mt-2 max-w-3xl text-sm leading-relaxed text-zinc-600">
            {timeline.intro}
          </p>
        ) : null}
        <div className="mt-3 flex flex-wrap gap-2 text-xs">
          {(Object.keys(STATUS_LABEL) as TimelineStatus[]).map((status) => (
            <span
              key={status}
              className={`inline-flex items-center rounded-full px-2.5 py-0.5 font-medium ring-1 ring-inset ${STATUS_CLASS[status]}`}
            >
              {STATUS_LABEL[status]}
            </span>
          ))}
        </div>
      </div>

      <EventList events={events.slice(0, shown)} previous={null} />
      {shown < events.length ? (
        <details className="group border-t border-zinc-100">
          <summary className="flex min-h-12 cursor-pointer list-none items-center justify-center px-4 text-sm font-semibold text-sky-700 hover:bg-sky-50 [&::-webkit-details-marker]:hidden">
            <span className="group-open:hidden">Show all {events.length} events</span>
            <span className="hidden group-open:inline">Show fewer</span>
          </summary>
          <EventList events={events.slice(shown)} previous={events[shown - 1]!.date} />
        </details>
      ) : null}
    </section>
  );
}
