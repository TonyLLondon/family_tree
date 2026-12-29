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

export function PersonTimeline({ timeline }: { timeline: PersonTimelineData }) {
  const events = [...timeline.events].sort((a, b) => a.date.localeCompare(b.date));

  return (
    <section
      id="timeline"
      className="mb-12 overflow-hidden rounded-2xl border border-zinc-200 bg-white shadow-sm"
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

      <ol className="relative px-5 py-6 sm:px-8">
        <span
          className="absolute bottom-8 left-[1.85rem] top-8 w-px bg-zinc-200 sm:left-[6.35rem]"
          aria-hidden
        />
        {events.map((event, index) => {
          const year = yearOf(event.date);
          const prevYear = index > 0 ? yearOf(events[index - 1].date) : null;
          const showYear = year !== prevYear;
          return (
            <li key={event.id} className="relative grid gap-3 pb-8 last:pb-0 sm:grid-cols-[5.5rem_1fr] sm:gap-6">
              <div className="flex items-start gap-3 sm:block sm:pt-1">
                <span className="relative z-10 mt-1.5 h-3 w-3 shrink-0 rounded-full border-2 border-white bg-sky-600 shadow-sm sm:absolute sm:left-[5.95rem] sm:mt-2" />
                <p className="font-serif text-lg font-semibold tabular-nums text-zinc-900 sm:text-right">
                  {showYear ? year : <span className="sr-only">{year}</span>}
                </p>
              </div>
              <article className="rounded-xl border border-zinc-100 bg-zinc-50/60 p-4 sm:ml-4">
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
    </section>
  );
}
