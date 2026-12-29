import fs from "fs";
import { repoPath } from "./paths";

export type TimelineStatus = "confirmed" | "reported" | "uncertain";

export type PersonTimelineEvent = {
  id: string;
  date: string;
  dateLabel: string;
  place?: string;
  title: string;
  summary: string;
  status: TimelineStatus;
  href?: string;
  hrefLabel?: string;
};

export type PersonTimeline = {
  person: string;
  title: string;
  intro?: string;
  events: PersonTimelineEvent[];
};

export function loadPersonTimeline(slug: string): PersonTimeline | null {
  const abs = repoPath("people", `${slug}.timeline.json`);
  if (!fs.existsSync(abs)) return null;
  const raw = JSON.parse(fs.readFileSync(abs, "utf8")) as PersonTimeline;
  if (!raw || !Array.isArray(raw.events) || raw.events.length === 0) return null;
  return raw;
}
