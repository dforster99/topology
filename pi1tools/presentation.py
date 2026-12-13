from dataclasses import dataclass
from pi1tools.words import *

#----HELPER FUNCTIONS--------------------------
def _canonical(word):
    candidates = []
    for w in (word, inverse(word)):
        for i in range(len(w)):
            candidates.append(tuple(w[i:]+w[:i]))
    return min(candidates)

def _clean(relators):
    seen, out = set(), []
    for r in relators:
        r = cyclic_reduce(r)
        if not r:
            continue
        key = _canonical(r)
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out

def _find_elimination(relators):
    best = None
    for idx, r in enumerate(relators):
        for g in {abs(letter) for letter in r}:
            if sum(1 for letter in r if abs(letter) == g) == 1:
                if best is None or len(r)<best[0]:
                    best = (len(r),idx,g)
    return None if best is None else (best[1], best[2])

def _solve_for(relator, g):
    p = next(i for i, letter in enumerate(relator) if abs(letter)==g)
    rotated = relator[p:]+relator[:p]
    power, w = rotated[0], rotated[1:]
    return inverse(w) if power>0 else w
#--------------------------------------------------

@dataclass
class Presentation:
    generators: list[int]
    relators: list[list[int]]
    names: dict[int, str] = {
        1: "a",
        2: "b",
        3: "c",
        4: "d",
        5: "e"
    }

    def __str__(self):
        return "< {gens} | {relators}>".format(gens = ', '.join(self.generators), relators = ', '.join(self.relators))

    def simplify(self):
        # Clean relators
        gens = self.generators.copy()
        rels = _clean([r.copy() for r in self.relators])
        names = self.names.copy()
        while True:
            choice = _find_elimination(rels)
            if choice is None:
                break
            idx, g = choice
            repl = _solve_for(rels[idx], g)
            others = rels[:idx]+rels[idx+1:]
            rels = _clean([substitute(r, g, repl) for r in others])
            gens.remove(g)
            names.pop(g, None)
        return Presentation(gens,rels,names)