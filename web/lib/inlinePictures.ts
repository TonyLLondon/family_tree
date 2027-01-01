/**
 * Keeps sentences whole around links to pictures.
 *
 * A link to an image is shown as the picture itself. In the middle of a sentence that would cut the
 * sentence in two, so the words stay as a link and the picture goes after the paragraph, list item
 * or table cell. A paragraph that holds only picture links is left alone.
 */

type HastNode = {
  type: string;
  tagName?: string;
  value?: string;
  properties?: Record<string, unknown>;
  children?: HastNode[];
};

/** Elements that start their own block, so their pictures are not their parent's. */
const BLOCKS = new Set([
  "p", "ul", "ol", "li", "table", "thead", "tbody", "tr", "td", "th",
  "blockquote", "pre", "div", "h1", "h2", "h3", "h4", "h5", "h6", "hr",
]);

/** True for a link that is shown as a picture. A `#fragment` forces a plain link. */
export function isPictureHref(href: unknown): href is string {
  return typeof href === "string" && !href.includes("#") && /\.(jpe?g|png|gif|webp|jfif)(\?.*)?$/i.test(href);
}

function isBlock(node: HastNode): boolean {
  return node.type === "element" && BLOCKS.has(node.tagName ?? "");
}

/** Picture links in this run of inline content, and whether any words stand beside them. */
function scan(nodes: HastNode[], isPicture: (href: unknown) => boolean) {
  const links: HastNode[] = [];
  let words = false;
  const walk = (node: HastNode) => {
    if (node.type === "text") {
      if (/[\p{L}\p{N}]/u.test(node.value ?? "")) words = true;
    } else if (node.type === "element" && node.tagName === "a" && isPicture(node.properties?.href)) {
      links.push(node);
    } else {
      node.children?.forEach(walk);
    }
  };
  nodes.forEach(walk);
  return { links, words };
}

function pictureRow(links: HastNode[]): HastNode {
  const seen = new Set<unknown>();
  const pictures: HastNode[] = [];
  for (const link of links) {
    const href = link.properties?.href;
    if (!seen.has(href)) {
      seen.add(href);
      pictures.push({ ...link, properties: { ...link.properties } });
    }
    link.properties = { ...link.properties, dataInline: "true" };
  }
  return { type: "element", tagName: "div", properties: { dataPictures: "true" }, children: pictures };
}

export function rehypeInlinePictures(isPicture: (href: unknown) => boolean) {
  return () => (tree: HastNode) => {
    const visit = (node: HastNode) => {
      if (!node.children) return;
      const out: HastNode[] = [];
      let run: HastNode[] = [];
      /* Loose text directly inside a list item or table cell. */
      const ownText = node.tagName === "li" || node.tagName === "td" || node.tagName === "th";
      const closeRun = () => {
        if (!run.length) return;
        out.push(...run);
        const { links, words } = scan(run, isPicture);
        if (links.length && words) out.push(pictureRow(links));
        run = [];
      };
      for (const child of node.children) {
        if (ownText && !isBlock(child)) {
          run.push(child);
          continue;
        }
        closeRun();
        out.push(child);
        if (child.tagName === "p") {
          const { links, words } = scan(child.children ?? [], isPicture);
          if (links.length && words) out.push(pictureRow(links));
        } else {
          visit(child);
        }
      }
      closeRun();
      node.children = out;
    };
    visit(tree);
  };
}
