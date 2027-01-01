import { MarkdownContent } from "./MarkdownContent";
import { pictureCaption } from "@/lib/fileCaption.mjs";
import { readerMarkdown } from "@/lib/siteTargets.mjs";

/** Captions for picture links whose words only say "scan" or "image", by file name. */
function captionsFor(content: string): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [, words, url] of content.matchAll(/\[([^\]]+)\]\(([^)\s#]+\.(?:jpe?g|png|gif|webp|jfif))\)/gi)) {
    const name = decodeURIComponent(url.split("/").pop() ?? url);
    const caption = pictureCaption(name, words);
    if (caption !== words.trim()) out[`${words.trim()}|${name}`] = caption;
  }
  return out;
}

/** Vault markdown on a server page: links are checked first (see readerMarkdown). */
export function VaultMarkdown({
  content,
  filePath,
  shownImages,
}: React.ComponentProps<typeof MarkdownContent>) {
  const checked = readerMarkdown(content, filePath);
  return (
    <MarkdownContent
      content={checked}
      captions={captionsFor(checked)}
      filePath={filePath}
      shownImages={shownImages}
    />
  );
}
