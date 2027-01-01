"use client";

import { LightboxOverlay, useLightbox } from "@/components/Lightbox";

export type GalleryPicture = { src: string; thumb: string; name: string };

/** Grid of small pictures; each opens full size. */
export function FolderGallery({ pictures }: { pictures: GalleryPicture[] }) {
  const lightbox = useLightbox();
  return (
    <>
      <LightboxOverlay src={lightbox.src} alt={lightbox.alt} onClose={lightbox.close} />
      <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
        {pictures.map((p) => (
          <li key={p.src} className="min-w-0">
            <button
              type="button"
              onClick={() => lightbox.open(p.src, p.name)}
              className="block w-full cursor-zoom-in text-left focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-500"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={p.thumb}
                alt=""
                loading="lazy"
                className="aspect-3/4 w-full rounded-md border border-zinc-200 bg-zinc-50 object-contain"
              />
              <span className="mt-1 block break-words text-xs text-zinc-600">{p.name}</span>
            </button>
          </li>
        ))}
      </ul>
    </>
  );
}
