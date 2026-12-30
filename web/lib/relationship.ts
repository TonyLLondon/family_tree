import { surnameOf } from "./surname";
import { getParents, type FamilyTree } from "./genealogy";

/** The two children the site is drawn around; relationships are told from their side. */
const ROOT_IDS = ["I7", "I6"];
const ROOT_NAMES = "Archer and Sloan";

export type Relation = {
  text: string;
  /** Surname of the grandparent whose side of the family this is. */
  side: string | null;
  direct: boolean;
  /** True when a parent link between the root and this person is not yet proved. */
  unconfirmed: boolean;
};

function ancestorWord(generation: number, sex: string | undefined): string {
  const base = sex === "M" ? "father" : sex === "F" ? "mother" : "parent";
  if (generation === 1) return base;
  if (generation === 2) return `grand${base}`;
  if (generation === 3) return `great-grand${base}`;
  return `${generation - 2}× great-grand${base}`;
}

/** "CERPA-PEREZ" → "Cerpa-Perez". */
function titleCase(surname: string | null): string | null {
  return surname?.toLowerCase().replace(/(^|[-' ])\p{L}/gu, (c) => c.toUpperCase()) ?? null;
}

type Ancestor = { generation: number; sex?: string; side: string | null; unconfirmed: boolean };

function walkAncestors(tree: FamilyTree): Map<string, Ancestor> {
  const found = new Map<string, Ancestor>();
  const root = ROOT_IDS.find((id) => tree.people[id]);
  if (!root) return found;
  let layer: [string, Ancestor][] = [[root, { generation: 0, side: null, unconfirmed: false }]];
  while (layer.length > 0) {
    const next: [string, Ancestor][] = [];
    for (const [id, at] of layer) {
      const unconfirmed = at.unconfirmed || tree.people[id]?.birthLinkStatus === "unconfirmed";
      for (const parent of getParents(tree, id)) {
        // Cousin marriages give two routes; the shorter one was reached first.
        if (!parent || found.has(parent.id)) continue;
        const generation = at.generation + 1;
        const side = generation === 2 ? titleCase(surnameOf(parent.displayName)) : at.side;
        const entry = { generation, sex: parent.sex, side, unconfirmed };
        found.set(parent.id, entry);
        next.push([parent.id, entry]);
      }
    }
    layer = next;
  }
  return found;
}

/**
 * How each person relates to the children: direct ancestors, their brothers and
 * sisters, and people who married into the line. Anyone further off is absent.
 */
export function buildRelations(tree: FamilyTree): Map<string, Relation> {
  const ancestors = walkAncestors(tree);
  const out = new Map<string, Relation>();
  const sideNote = (side: string | null) => (side ? ` · ${side} side` : "");
  const add = (id: string, lead: string, a: Ancestor, direct: boolean) => {
    const word = ancestorWord(a.generation, a.sex);
    out.set(id, {
      text: `${lead}${ROOT_NAMES}'s ${word}${sideNote(a.side)}${a.unconfirmed ? " · through an unproved link" : ""}`,
      side: a.side,
      direct,
      unconfirmed: a.unconfirmed,
    });
  };

  for (const [id, a] of ancestors) add(id, "", a, true);

  for (const [id, a] of ancestors) {
    const person = tree.people[id]!;
    const birth = person.birthUnionId ? tree.unions[person.birthUnionId] : undefined;
    for (const sibling of birth?.childIds ?? []) {
      const s = tree.people[sibling];
      if (!s || out.has(sibling) || ROOT_IDS.includes(sibling)) continue;
      const word = s.sex === "M" ? "Brother" : s.sex === "F" ? "Sister" : "Sibling";
      add(sibling, `${word} of `, a, false);
    }
  }
  for (const [id, a] of ancestors) {
    for (const unionId of tree.people[id]!.spouseUnionIds ?? []) {
      for (const partner of tree.unions[unionId]?.partnerIds ?? []) {
        if (partner === id || !tree.people[partner] || out.has(partner)) continue;
        add(partner, "Married to ", a, false);
      }
    }
  }
  return out;
}
