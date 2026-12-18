import pytest
import random
from pi1tools.presentation import _canonical, _clean, _solve_for, _find_elimination
from pi1tools.words import *

NUMTESTS = 500
NUMGENS = 3

#----HELPER FUNCTIONS------------------------
def random_word(rng, max_len=12, n_gens=NUMGENS):
    letters = [g for g in range(1,n_gens+1)]+[-g for g in range(1,n_gens+1)]
    return [rng.choice(letters) for i in range(rng.randint(0,max_len))]

def random_relators(rng, max_len=12, n_gens=NUMGENS):
    return [random_word(rng, max_len, n_gens) for _ in range(rng.randint(1,max_len))]

#----_CANONICAL TESTS-------------------------------------
def test_canonical_returns_tuple():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert type(_canonical(w)) is tuple

def test_canonical_rotation_invariant():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        if len(w)==0:
            break
        pivot = random.choice(range(1,len(w)+1))
        rotated = w[pivot:]+w[:pivot]
        assert _canonical(w) == _canonical(rotated)

def test_canonical_inversion_invariant():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert _canonical(w) == _canonical(inverse(w))
#--------------------------------------------------------

#----_CLEAN TESTS----------------------------------------
@pytest.mark.parametrize("relators, expected",[
    ([[]],[]),
    ([[1, -1]],[]),
    ([[1,2,-1]],[[2]]),
    ([[1,2],[2,1]],[[1,2]]),
], ids=[
    "empty",
    "trivial",
    "cyclic reduction",
    "rotations collapse"
])
def test_clean_examples(relators, expected):
    assert _clean(relators) == expected

@pytest.mark.parametrize("relators, expected",[
    ([[1,2], [-2,-1]],1),
    ([[1,2],[1,1]],2)
], ids=[
    "inversions eliminate",
    "distinct rels kept"
])
def test_clean_len_examples(relators, expected):
    assert len(_clean(relators)) == expected

def test_clean_idempotent():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        rels = random_relators(rng)
        assert _clean(_clean(rels))==_clean(rels)

def test_clean_lists_not_mutated():
    rels = [[1,2,1,2],[1,2,-1,-2],[1,1]]
    snapshot = rels.copy()
    r = _clean(rels)
    assert r is not rels
    assert rels == snapshot
#-----------------------------------------------------------

#----_FIND_ELIMINATION TESTS---------------------------------------
@pytest.mark.parametrize("rels, expected", [
    ([[]],None),
    ([[1,1]],None),
    ([[1,2,-1,-2]],None),
    ([[1,2,1]],(0,2)),
    ([[1,2,-1]],(0,2)),
], ids=[
    "empty",
    "1 gen at least twice",
    "2 gens at least twice",
    "simple example",
    "inverses counted"
])
def test_find_elimination_examples(rels, expected):
    assert _find_elimination(rels) == expected

def test_find_elimination_prefers_shortest():
    rels = [[1,2,1,3],[2,3]]
    idx, g = _find_elimination(rels)
    assert idx == 1 and g in {2,3}
#------------------------------------------------------------------

#----_SOLVE_FOR TESTS----------------------------------------------
@pytest.mark.parametrize("rels, gen, expected",[
    ([1],1,[]),
    ([1,2],1,[-2]),
    ([-1,2],1,[2]),
    ([1,2,-1],2,[-1,1]),
    
])