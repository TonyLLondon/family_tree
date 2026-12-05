import fs from "fs";
import { repoPath } from "./paths";
import type { FamilyTree } from "./genealogy";

export type { Person, Union, FamilyTree, AncestorNode } from "./genealogy";
export {
  personSlugFromPage,
  getPersonBySlug,
  getParents,
  getSpouses,
  getChildren,
  getSiblings,
  collectDirectAncestorIds,
  lineageChildTowardFocus,
  buildAncestorTree,
  maxAncestorRingGeneration,
  getGenerationCount,
  getYearSpan,
} from "./genealogy";

let cached: FamilyTree | null = null;

export function loadFamilyTree(): FamilyTree {
  // Dev: re-read repo-root JSON on each request so vault/tree edits show without restarting `npm run dev`.
  if (process.env.NODE_ENV === "development") {
    const raw = fs.readFileSync(repoPath("family-tree.json"), "utf8");
    return JSON.parse(raw) as FamilyTree;
  }
  if (cached) return cached;
  const raw = fs.readFileSync(repoPath("family-tree.json"), "utf8");
  cached = JSON.parse(raw) as FamilyTree;
  return cached;
}
