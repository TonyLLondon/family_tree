import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { cache } from "react";
import { FolderGallery } from "@/components/FolderGallery";
import { PageShell } from "@/components/PageShell";
import { fileCaption } from "@/lib/fileCaption.mjs";
import { linkedFolders, listFolder, withoutCopies } from "@/lib/siteTargets.mjs";
import { GALLERY_IMAGE, GALLERY_KEY } from "@/lib/sourceThumb";
import { resolveSource } from "@/lib/sourceResolver";
import { folderUrl, toFilesUrl } from "@/lib/vaultHref.mjs";

/** A folder of evidence that some page links to: its pictures, files and subfolders. */
type Props = { params: Promise<{ path: string[] }> };

export const dynamicParams = false;

export function generateStaticParams() {
  return [...linkedFolders().keys()].map((url) => ({ path: url.split("/").slice(2) }));
}

// Reading every link takes seconds in dev, so the page and its title share one pass.
const findFolder = cache((path: string) => {
  const linked = linkedFolders();
  const folder = linked.get(`/folder/${path}`);
  const list = folder && listFolder(folder.rel);
  if (!folder || !list) return null;
  const parts = folder.rel.split("/");
  const sourceSlug = parts[0] === "sources" ? parts[2]! : null;
  return {
    list: { ...list, files: withoutCopies(list) },
    title: folder.title || fileCaption(folder.rel),
    source: sourceSlug ? { slug: sourceSlug, title: resolveSource(sourceSlug)?.title ?? sourceSlug } : null,
    parent: linked.get(folderUrl(parts.slice(0, -1).join("/"))),
  };
});

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return { title: findFolder((await params).path.join("/"))?.title };
}

export default async function FolderPage({ params }: Props) {
  const found = findFolder((await params).path.join("/"));
  if (!found) notFound();
  const { list, title, source, parent } = found;

  const pictures = list.files.filter((f) => GALLERY_IMAGE.test(f.name));
  const others = list.files.filter((f) => !GALLERY_IMAGE.test(f.name));
  const up = source
    ? { href: `/sources/${encodeURIComponent(source.slug)}`, title: source.title }
    : parent && { href: folderUrl(parent.rel), title: parent.title || fileCaption(parent.rel) };

  return (
    <PageShell
      title={title}
      subtitle={pictures.length ? `${pictures.length} ${pictures.length === 1 ? "picture" : "pictures"}` : undefined}
    >
      {up && (
        <p className="mb-6 text-sm text-zinc-600">
          Part of{" "}
          <Link href={up.href} className="font-medium text-sky-700 underline">
            {up.title}
          </Link>
        </p>
      )}
      {list.folders.length > 0 && (
        <ul className="mb-8 flex flex-wrap gap-2">
          {list.folders.map((f) => (
            <li key={f.rel}>
              <Link
                href={folderUrl(f.rel)}
                className="inline-block rounded-full border border-zinc-200 px-4 py-2 text-sm text-zinc-700 hover:border-zinc-400"
              >
                {fileCaption(f.rel)}
              </Link>
            </li>
          ))}
        </ul>
      )}
      <FolderGallery
        pictures={pictures.map((f) => ({
          src: toFilesUrl(f.rel),
          thumb: `/portraits/${GALLERY_KEY}/${f.rel.split("/").map(encodeURIComponent).join("/")}`,
          name: fileCaption(f.rel),
        }))}
      />
      {others.length > 0 && (
        <section className="mt-10">
          <h2 className="text-lg font-semibold text-zinc-900">Other files</h2>
          <ul className="mt-3 space-y-2 text-sm">
            {others.map((f) => (
              <li key={f.rel}>
                <a href={toFilesUrl(f.rel)} className="break-words text-sky-700 underline">
                  {fileCaption(f.rel)}
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}
    </PageShell>
  );
}
