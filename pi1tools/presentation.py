from dataclasses import dataclass, field
from pi1tools.words import *
import string
from itertools import groupby

#----HELPER FUNCTIONS--------------------------
def _canonical(word):
    candidates = []
    for w in (word, inverse(word)):
        for i in range(len(w)):
            candidates.append(tuple(w[i:]+w[:i]))
    return min(candidates,default=())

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

def _format_word(word, labels):
    if not word:
        return "1"
    parts = []
    for letter, run in groupby(word):
        n = len(list(run))
        base = labels[abs(letter)]
        exp = n if letter > 0 else -n
        parts.append(base if exp == 1 else f"{base}^{exp}")
    return " ".join(parts)
#--------------------------------------------------

@dataclass
class Presentation:
    generators: list[int]
    relators: list[list[int]]
    names: dict[int, str] = field(default_factory = dict)

    def _labels(self):
        labels = {}
        for pos, g in enumerate(sorted(self.generators)):
            labels[g] = string.ascii_lowercase[pos] if pos < 26 else f"x{pos+1}"
        return labels

    def __str__(self):
        labels = self._labels()
        gens = ", ".join(labels[g] for g in sorted(self.generators))
        rels = ", ".join(_format_word(r, labels) for r in self.relators)
        return f"< {gens} | {rels} >"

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

    def exponent_matrix(self):
        index = {g: j for j, g in enumerate(self.generators)}
        matrix = [[0]*len(self.generators) for _ in self.relators]
        for i,r in enumerate(self.relators):
            for letter in r:
                matrix[i][index[abs(letter)]] +=1 if letter > 0 else -1
        return matrix