# A 'word' is interpreted as a list of integers, where the integers represent a generator (numbered from 1) and the sign of the integer distinguishes the generator from its inverse.
# The following functions are provided to manipulate words.

def inverse(word):
    return [-w for w in word][::-1]

def free_reduce(word):
    stack=[]
    for w in word:
        if (len(stack)>0) and (-w == stack[-1]):
            stack.pop(-1)
        else:
            stack.append(w)
    return stack

def cyclic_reduce(word):
    free = free_reduce(word)
    if len(free) == 0:
        return free
    while free[0] == -free[-1]:
        free.pop(0)
        free.pop(-1)
    return free

def substitute(word, gen, sub):
    assert gen>0
    result = []
    invsub = inverse(sub)
    for w in word:
        if w == gen:
            result += sub
        elif w == -gen:
            result += invsub
        else:
            result.append(w)
    return free_reduce(result)

