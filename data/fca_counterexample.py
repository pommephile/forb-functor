#!/usr/bin/env python3
"""Counterexample to "pseudo-intents with empty extent enumerate forbidden
constraints" (Forbidden_Pattern_Functor.html, Prop. 4.7 remark).

Context: S={a,b}, one feature bit, corpus C={(a,a),(a,b),(b,a)}; the only
forbidden bigram is (b,b). Attributes M={1a,1b,2a,2b}.
Prints minimal empty-extent sets and pseudo-intents (recursive definition).
"""
from itertools import combinations

G = [('a', 'a'), ('a', 'b'), ('b', 'a')]
ATTRS = ['1a', '1b', '2a', '2b']


def sat(g, m):
    return (g[0] == m[1]) if m[0] == '1' else (g[1] == m[1])


def extent(P):
    return frozenset(g for g in G if all(sat(g, m) for m in P))


def closure(P):
    return frozenset(m for m in ATTRS if all(sat(g, m) for g in extent(P)))


subs = [frozenset(c) for k in range(len(ATTRS) + 1) for c in combinations(ATTRS, k)]
subs.sort(key=len)
pseudo = []
for P in subs:
    if closure(P) == P:
        continue
    if all(closure(Q) <= P for Q in pseudo if Q < P):
        pseudo.append(P)

minimal_empty = [sorted(S) for S in subs
                 if not extent(S)
                 and all(extent(Q) for Q in subs if Q < S)]
print('minimal empty-extent sets:', minimal_empty)
print('pseudo-intents:', [sorted(P) for P in pseudo])
print('empty-extent pseudo-intents:', [sorted(P) for P in pseudo if not extent(P)])
assert ['1b', '2b'] in minimal_empty
assert ['1b', '2b'] not in [sorted(P) for P in pseudo]
print('counterexample checked: {1b,2b} minimal, not a pseudo-intent')
