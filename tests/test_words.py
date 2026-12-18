import random
import pytest
from pi1tools.words import *

NUMTESTS = 500
NUMGENS = 3

# ----HELPER FUNCTIONS----
def random_word(rng, max_len=12, n_gens=NUMGENS):
    letters = [g for g in range(1,n_gens+1)]+[-g for g in range(1,n_gens+1)]
    return [rng.choice(letters) for i in range(rng.randint(0,max_len))]

def same_cyclic_word(a,b):
    if len(a) != len(b):
        return False
    return not a or any(a[i:]+a[:i] == b for i in range(len(a)))
#-------------------------

#----INVERSE TESTS----------------------------------------------------
@pytest.mark.parametrize("word, expected",[
    ([],[]),
    ([1],[-1]),
    ([1,2,-3],[3,-2,-1])
],ids=[
    "empty",
    "simple inverse",
    "3gen word inverse"
])
def test_inverse_examples(word, expected):
    assert inverse(word) == expected

def test_inverse_involution():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert inverse(inverse(w))==w

def test_inverse_antiautomorphism():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        u = random_word(rng)
        v = random_word(rng)
        assert inverse(u + v) == inverse(v) + inverse(u)
#-----------------------------------------------------------------

#----FREE_REDUCE TESTS--------------------------------------------
@pytest.mark.parametrize("word, expected", [
    ([],[]),
    ([1],[1]),
    ([1,-1],[]),
    ([-1,1],[]),
    ([1,2,-2,-1],[]),
    ([1,2,-2,3],[1,3]),
    ([1,1,-1],[1]),
    ([1,2,-1,-2],[1,2,-1,-2]),
    ([1,1],[1,1])
], ids=[
    "trivial",
    "one letter",
    "right inverse",
    "left inverse",
    "nested cancellation",
    "central cancellation",
    "partial cancellation",
    "reduced word unchanged",
    "squares not reduced"
])
def test_free_reduce_examples(word, expected):
    assert free_reduce(word) == expected

def test_free_reduce_idempotent():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert free_reduce(free_reduce(w))==free_reduce(w)

def test_free_reduce_fully_reduced():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        if len(free_reduce(w))>0:
            assert not any(i==-j for i,j in zip(free_reduce(w),free_reduce(w)[1:]))

def test_free_reduce_length_changes():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert len(free_reduce(w))<=len(w)
        assert (len(w)-len(free_reduce(w)))%2==0

def test_free_reduce_with_concatenated_inverse():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert free_reduce(w + inverse(w))==[]

def test_free_reduce_stress():
    assert free_reduce([1]*5000+[-1]*5000)==[]
#-----------------------------------------------------------------

#----CYCLIC_REDUCE TESTS-------------------------------------------
@pytest.mark.parametrize("word, expected", [
    ([],[]),
    ([1,-1],[]),
    ([1,2,-1],[2]),
    ([1,2,3,-2,-1],[3]),
    ([1,2,-1,-2],[1,2,-1,-2]),
    ([1],[1]),
    ([1,1],[1,1])
], ids=[
    "trivial",
    "free reduce",
    "remainder",
    "repeated strip",
    "reduced word unchanged",
    "single letter",
    "equal ends not reduced"
])
def test_cyclic_reduce_examples(word, expected):
    assert cyclic_reduce(word) == expected

def test_cyclic_reduce_idempotent():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        assert cyclic_reduce(cyclic_reduce(w)) == cyclic_reduce(w)

def test_cyclic_reduce_fully_reduced():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        if len(cyclic_reduce(w)) != 0:
            assert cyclic_reduce(w)[0] != -cyclic_reduce(w)[-1]
            assert free_reduce(cyclic_reduce(w)) == cyclic_reduce(w)

def test_cyclic_reduce_conjugation_invariance():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        v = random_word(rng)
        assert same_cyclic_word(cyclic_reduce(w + v + inverse(w)),cyclic_reduce(v))
#------------------------------------------------------------------

#----SUBSTITUTE TESTS----------------------------------------------
@pytest.mark.parametrize("word, gen, sub, expected",[
    ([1,2,-1],1,[3],[3,2,-3]),
    ([1,2],1,[],[2]),
    ([1,-1],1,[2,3],[]),
    ([-1],1,[2,3],[-3,-2]),
    ([2,3],1,[4],[2,3]),
    ([1,2],2,[-1],[]),
    ([1,1],1,[2,-3],[2,-3,2,-3])
], ids=[
    "simple substitution",
    "trivial substitution",
    "trivial pair reduced after substitution",
    "inverse of substitution",
    "absent substitution",
    "seam cancellation",
    "repeated occurrence",
])
def test_substitute_examples(word, gen, sub, expected):
    assert substitute(word, gen, sub) == expected

def test_substitute_identity_sub():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        g = random.choice(range(1,NUMGENS+1))
        assert substitute(w,g,[g]) == free_reduce(w)

def test_substitute_automorphism():
    rng = random.Random(0)
    for _ in range(NUMTESTS):
        w = random_word(rng)
        v = random_word(rng)
        sub = random_word(rng)
        g = random.choice(range(1,NUMGENS+1))
        assert substitute(w+v,g,sub) == free_reduce(substitute(w,g,sub)+substitute(v,g,sub))

@pytest.mark.parametrize("badgen",[0,-1,-4])
def test_substitute_inverse_gen_raises(badgen):
    with pytest.raises(AssertionError):
        substitute([1,2,-1],badgen,[3])

def test_substitute_does_not_mutate_sub():
    sub = [2,3]
    snapshot = sub.copy()
    substitute([1,1,-1],1,sub)
    assert sub == snapshot
#------------------------------------------------------------------


#----ALL-FUNCTION TESTS-------------------------------------------
@pytest.mark.parametrize("func, args",[
    (inverse, ()),
    (free_reduce, ()),
    (cyclic_reduce, ()),
    (substitute, (1,[2,3]))
])
def test_functions_do_not_mutate_input(func, args):
    w = [1,2,-2,-1,3,-1]
    snapshot = w.copy()
    result = func(w, *args)
    assert w == snapshot
    assert result is not w