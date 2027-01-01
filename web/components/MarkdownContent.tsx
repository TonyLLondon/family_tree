"use client";

import Link from "next/link";
import { isValidElement, type ReactNode } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { remarkVaultLinks } from "@/lib/vaultLinks";
import { useLightbox, LightboxOverlay } from "@/components/Lightbox";
import { MermaidBlock } from "@/components/MermaidBlock";
import { isPictureHref, rehypeInlinePictures } from "@/lib/inlinePictures";
import { headingId } from "@/lib/headingId";

type Props = {
  content: string;
  /** Path relative to repo root, POSIX slashes (e.g. `people/foo.md`). */
  filePath: string;
  /** `/files/…` URLs of pictures the page already shows; these stay plain links. */
  shownImages?: string[];
  /** Better captions for picture links, keyed `link words|file name` (see VaultMarkdown). */
  captions?: Record<string, string>;
};

function decoded(url: string): string {
  try {
    return decodeURIComponent(url);
  } catch {
    return url;
  }
}

function textOf(node: ReactNode): string {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(textOf).join("");
  if (isValidElement<{ children?: ReactNode }>(node)) return textOf(node.props.children);
  return "";
}

export function MarkdownContent({ content, filePath, shownImages = [], captions = {} }: Props) {
  const filePosix = filePath.replace(/\\/g, "/");
  const shown = new Set(shownImages.map(decoded));

  const isPicture = (href: unknown) => isPictureHref(href) && !shown.has(decoded(href));

  const lightbox = useLightbox();

  return (
    <div className="prose prose-zinc min-w-0 w-full max-w-none overflow-x-auto break-words prose-headings:scroll-mt-24 prose-pre:max-w-full prose-pre:overflow-x-auto prose-a:text-sky-700 prose-a:underline prose-a:break-words">
      <LightboxOverlay src={lightbox.src} alt={lightbox.alt} onClose={lightbox.close} />
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkVaultLinks(filePosix)]}
        rehypePlugins={[rehypeInlinePictures(isPicture)]}
        components={{
          div: ({ node, children, ...rest }) =>
            node?.properties?.dataPictures ? (
              <div className="not-prose my-4 flex flex-wrap items-start gap-x-4 gap-y-3 [&>span]:my-0">{children}</div>
            ) : (
              <div {...rest}>{children}</div>
            ),
          a: ({ node, href, children }) => {
            // Links to pictures: shown as the picture unless the URL has a #fragment (use that to force a text link).
            if (href && isPicture(href)) {
              const words = textOf(children).trim();
              const label = captions[`${words}|${decoded(href).split("/").pop()}`] ?? words;
              if (node?.properties?.dataInline) {
                return (
                  <a
                    href={href}
                    className="cursor-zoom-in font-medium"
                    onClick={(e) => {
                      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
                      e.preventDefault();
                      lightbox.open(href, label || words);
                    }}
                  >
                    {children}
                  </a>
                );
              }
              return (
                <span className="not-prose my-3 block">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={href}
                    alt={label || words}
                    className="max-h-64 cursor-zoom-in rounded-md border border-zinc-200 object-contain transition hover:shadow-lg active:shadow-lg active:ring-2 active:ring-sky-300"
                    onClick={() => lightbox.open(href, label || words)}
                  />
                  {label && <span className="mt-1 block max-w-xs first-letter:uppercase text-xs text-zinc-500">{label}</span>}
                </span>
              );
            }
            if (href?.startsWith("/")) {
              return (
                <Link href={href} className="font-medium">
                  {children}
                </Link>
              );
            }
            return (
              <a href={href} className="font-medium" target="_blank" rel="noreferrer">
                {children}
              </a>
            );
          },
          h2: ({ children }) => (
            <h2 id={headingId(textOf(children))} className="scroll-mt-20!">
              {children}
            </h2>
          ),
          img: ({ src, alt }) => typeof src === "string" && shown.has(decoded(src)) ? (
            <a href={src} target="_blank" rel="noreferrer">
              {alt || "Image"}
            </a>
          ) : (
            <span className="not-prose my-3 block">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={src}
                alt={alt ?? ""}
                className="max-h-64 cursor-zoom-in rounded-md border border-zinc-200 object-contain transition hover:shadow-lg active:shadow-lg active:ring-2 active:ring-sky-300"
                onClick={() => src && typeof src === "string" && lightbox.open(src, alt ?? "")}
              />
              {alt && <span className="mt-1 block text-xs text-zinc-500">{alt}</span>}
            </span>
          ),
          table: ({ children }) => (
            <div className="max-w-full overflow-x-auto overscroll-x-contain">
              <table className="w-full max-sm:[&_:is(td,th):not(:first-child)]:min-w-24 sm:w-max sm:min-w-full">
                {children}
              </table>
            </div>
          ),
          pre: ({ children, className, ...rest }) => (
            <pre
              className={`max-w-full overflow-x-auto overscroll-x-contain ${className ?? ""}`}
              {...rest}
            >
              {children}
            </pre>
          ),
          code: ({ className, children, ...rest }) => {
            const match = /language-mermaid/.test(className ?? "");
            if (match) {
              const text = String(children).replace(/\n$/, "");
              return <MermaidBlock chart={text} key={text} />;
            }
            return (
              <code className={className} {...rest}>
                {children}
              </code>
            );
          },
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
