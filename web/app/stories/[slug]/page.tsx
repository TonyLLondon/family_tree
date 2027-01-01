import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { VaultMarkdown } from "@/components/VaultMarkdown";
import { PageShell } from "@/components/PageShell";
import {
  StoryNarrative,
  type StoryPage,
} from "@/components/StoryNarrative";
import { getStorySlugs, readMarkdownFile, resolveTitleAndMarkdownBody } from "@/lib/content";
import {
  readScrollySidecar,
  resolveScrollySteps,
  resolveScrapbookPages,
  splitMarkdownSections,
} from "@/lib/scrollytelling";
import { repoPath } from "@/lib/paths";
import { readerMarkdown } from "@/lib/siteTargets.mjs";
import { photoPublicPath } from "@/lib/photos";
import fs from "fs";

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return getStorySlugs().map((slug) => ({ slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const sidecar = readScrollySidecar(slug);

  if (sidecar) {
    const heroSrc =
      sidecar.hero.image ??
      (sidecar.layout === "scrapbook" && sidecar.pages?.[0]
        ? sidecar.pages[0].image
        : sidecar.steps[0]?.media.src);

    return {
      title: sidecar.hero.title,
      description: sidecar.hero.subtitle,
      openGraph: {
        title: sidecar.hero.title,
        description: sidecar.hero.subtitle,
        ...(heroSrc ? { images: [heroSrc] } : {}),
      },
    };
  }

  const abs = repoPath("stories", `${slug}.md`);
  if (!fs.existsSync(abs)) return {};

  const parsed = readMarkdownFile(abs);
  const { title } = resolveTitleAndMarkdownBody(
    parsed.data,
    parsed.content,
    slug.replace(/-/g, " "),
  );

  return { title };
}

export default async function StoryPage({ params }: Props) {
  const { slug } = await params;
  const abs = repoPath("stories", `${slug}.md`);
  if (!fs.existsSync(abs)) notFound();

  const parsed = readMarkdownFile(abs);
  const sidecar = readScrollySidecar(slug);

  if (sidecar) {
    const { sections } = splitMarkdownSections(readerMarkdown(parsed.content, parsed.filePath));

    let storyPages: StoryPage[];
    let pagedSections: typeof sections;
    let appendixSections: typeof sections;

    if (sidecar.layout === "scrapbook" && sidecar.pages) {
      storyPages = resolveScrapbookPages(sidecar).map((p) => ({
        media: { src: p.image, alt: p.alt },
      }));
      pagedSections = sections;
      appendixSections = [];
    } else {
      storyPages = resolveScrollySteps(sidecar).map((s) => ({
        media: s.media,
        era: s.era,
      }));
      pagedSections = sections.slice(0, sidecar.scrollyStepCount);
      appendixSections = sections.slice(sidecar.scrollyStepCount);
    }

    return (
      <div id="main-content" tabIndex={-1} className="min-h-dvh outline-none focus-visible:ring-2 focus-visible:ring-sky-500 focus-visible:ring-inset">
        <StoryNarrative
          hero={{
            ...sidecar.hero,
            image: sidecar.hero.image && photoPublicPath(sidecar.hero.image),
          }}
          sections={pagedSections}
          pages={storyPages}
          appendixSections={appendixSections}
          filePath={parsed.filePath}
        />
      </div>
    );
  }

  const { title, content } = resolveTitleAndMarkdownBody(
    parsed.data,
    parsed.content,
    slug.replace(/-/g, " "),
  );

  return (
    <PageShell title={title}>
      <article className="mx-auto min-w-0 max-w-prose">
        <VaultMarkdown content={content} filePath={parsed.filePath} />
      </article>
    </PageShell>
  );
}
