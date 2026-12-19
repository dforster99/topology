import pytest
import random
from itertools import chain
from pi1tools.presentation import _canonical, _clean, _solve_for, _find_elimination, Presentation
from pi1tools.words import *

NUMTESTS = 500
NUMGENS = 3
MAXRELS = 4

#----HELPER FUNCTIONS------------------------
def random_word(rng, max_len=12, n_gens=NUMGENS):
    letters = [g for g in range(1,n_gens+1)]+[-g for g in range(1,n_gens+1)]
    return [rng.choice(letters) for i in range(rng.randint(0,max_len))]

def random_relators(rng, max_len=3, n_gens=NUMGENS):
    return [random_word(rng, n_gens=n_gens) for _ in range(rng.randint(1,max_len))]

def random_solvable_relator(rng, g, max_len=8, n_gens=NUMGENS):
    others = [h for h in range(1, n_gens+1) if h != g]
    letters = others + [-h for h in others]
    body = [rng.choice(letters) for _ in range(rng.randint(0,max_len))]
    pos = rng.randint(0,len(body))
    sgn = rng.choice([1,-1])
    return body[:pos]+[sgn*g]+body[pos:]

def random_presentation(rng, max_gens=NUMGENS,max_rels=MAXRELS):
    n_gens = rng.choice(range(1,max_gens+1))
    gens = [i for i in range(1,n_gens+1)]
    rels = random_relators(rng,max_rels,n_gens)
    names = {}
    for pos, g in enumerate(gens):
        names[g] = f"x_{pos+1}"
    return Presentation(gens, rels, names)

def canon_set(relators):
    return {_canonical(r) for r in relators}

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
@pytest.mark.parametrize("rel, gen, expected",[
    ([1],1,[]),
    ([1,2],1,[-2]),
    ([-1,2],1,[2]),
    ([1,2,-1],2,[-1,1])
], ids=[
    "trivial",
    "simple",
    "inverse",
    "central"
])
def test_solve_for_examples(rel, gen, expected):
    assert _solve_for(rel, gen) == expected

def test_solve_for_single_instance_eliminated():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        g = rng.randint(1,NUMGENS)
        r = random_solvable_relator(rng,g)
        assert substitute(r, g, _solve_for(r, g)) == []

def test_solve_for_removes_gen():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        g = rng.randint(1,NUMGENS)
        r = random_solvable_relator(rng,g)
        assert all(abs(letter)!=g for letter in _solve_for(r,g))

def test_solve_for_input_not_mutated():
    rel = [1,2,-1]
    snapshot = rel.copy()
    l = _solve_for(rel,2)
    assert l is not rel
    assert rel == snapshot
#----------------------------------------------------------------------

#----SIMPLIFY TESTS----------------------------------------------------
@pytest.mark.parametrize("generators, relators, e_gens, e_rels, e_lenrel",[
    ([1,2],[],2,0,0),
    ([1],[],1,0,0),
    ([1,2],[[2]],1,0,0),
    ([1,2],[[1,-2]],1,0,0),
    ([1,2,3],[[1,-2],[2,-3]],1,0,0),
    ([1,2],[[1],[1]],1,0,0),
    ([1],[[1,1]],1,1,2),
    ([1,2],[[1,2,-1,-2]],2,1,4),
    ([1,2],[[1,2],[2,2]],1,1,2)
], ids=[
    "F2",
    "F1",
    "one generator eliminated",
    "one generator solved",
    "two generators solved",
    "duplicates removed",
    "Z/2Z basic",
    "torus",
    "Z/2Z"
])
def test_simplify_examples(generators, relators, e_gens, e_rels, e_lenrel):
    group = Presentation(generators, relators)
    simplified = group.simplify()
    assert len(simplified.generators) == e_gens
    assert len(simplified.relators) == e_rels
    assert not simplified.relators or e_lenrel == len(simplified.relators[0])

def test_simplify_does_not_mutate():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        params = [pres.generators, pres.relators, pres.names]
        copies = [k.copy() for k in params]
        res = pres.simplify()
        assert res is not pres
        assert params == copies

def test_simplify_monotonic():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        res = pres.simplify()
        assert len(res.generators) <= len(pres.generators)
        assert len(res.relators) <= len(pres.relators)

def test_simplify_subset_of_original():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        res = pres.simplify()
        assert all(k in pres.generators for k in res.generators)
        assert all(abs(k) in pres.generators for k in list(chain.from_iterable(res.relators)))

def test_simplify_clean_output():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        res = pres.simplify()
        for r in res.relators:
            assert r != []
            assert cyclic_reduce(r) == r

def test_simplify_is_fixed_point():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        res = pres.simplify()
        assert _find_elimination(res.relators) is None

def test_simplify_idempotent():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        res = pres.simplify()
        reres = res.simplify()
        assert reres.generators == res.generators
        assert canon_set(reres.relators) == canon_set(res.relators)

def test_simplify_names_follow_surviving_generators():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        names = pres.names.copy()
        res = pres.simplify()
        assert set(res.names) == set(res.generators)
        for g in res.generators:
            assert res.names[g] == names[g]
#---------------------------------------------------------------------

#----DATACLASS TESTS--------------------------------------------------
def test_Presentation_no_names():
    gens = [1,2]
    rels = [[1,2,-1,-2]]
    pres = Presentation(gens, rels)
    assert pres.generators == gens
    assert pres.relators == rels
    assert pres.names == {}

def test_Presentation_names_not_shared_between_instances():
    assert Presentation([1],[]).names is not Presentation([1],[]).names

def test_Presentation_fields_create_unique_object():
    assert Presentation([1],[]) == Presentation([1],[])
#----------------------------------------------------------------------

#----EXPONENT_MATRIX TESTS---------------------------------------------
@pytest.mark.parametrize("gens, rels, expected", [
    ([1,2],[[1,2,-1,-2]],[[0,0]]),
    ([1],[[1,1,1]],[[3]]),
    ([1,2],[[1,-2,-2]],[[1, -2]]),
    ([1],[],[]),
    ([5, 2],[[5, 5, -2]],[[2, -1]]),
    ([3, 7, 9],[[9, 3, 3]],[[2, 0, 1]]),
    ([2, 1],[[1, 2, -1, -2]],[[0, 0]]),
    ([4, 1],[[1], [4, 4]],[[0, 1], [2, 0]]),
])
def test_exponent_matrix_examples(gens, rels, expected):
    assert Presentation(gens, rels).exponent_matrix() == expected

def test_exponent_matrix_unchanged_after_relabelling():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        pres = random_presentation(rng)
        relabel = lambda x: (10*abs(x) + 3)*(1 if x>0 else -1)
        moved = Presentation(
            [relabel(g) for g in pres.generators],
            [[relabel(x) for x in r] for r in pres.relators]
        )
        assert moved.exponent_matrix() == pres.exponent_matrix()
#-----------------------------------------------------------------------