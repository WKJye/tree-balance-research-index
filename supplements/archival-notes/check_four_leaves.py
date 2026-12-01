"""Check the four-leaf example by enumerating labelled trees without unary nodes."""
from collections import Counter
from functools import lru_cache
from itertools import product
from fractions import Fraction


def partitions(labels):
    if not labels:
        yield ()
        return
    first, *rest = labels
    for blocks in partitions(rest):
        yield ((first,),) + blocks
        for i, block in enumerate(blocks):
            yield blocks[:i] + ((first,) + block,) + blocks[i + 1:]


@lru_cache(None)
def outcomes(labels):
    """Each entry gives the full-score and binary flags of one labelled tree."""
    if len(labels) == 1:
        return ((True, True),)
    result = []
    for blocks in partitions(labels):
        if len(blocks) < 2:
            continue
        for child_outcomes in product(*(outcomes(block) for block in blocks)):
            full = len({len(block) for block in blocks}) == 1 and all(a for a, _ in child_outcomes)
            binary = len(blocks) == 2 and all(b for _, b in child_outcomes)
            result.append((full, binary))
    return tuple(result)


trees = Counter(outcomes(tuple(range(4))))
n = sum(trees.values())
binary = sum(count for (_, is_binary), count in trees.items() if is_binary)
full = sum(count for (is_full, _), count in trees.items() if is_full)
assert (n, binary, full, trees[True, True]) == (26, 15, 4, 3)
print(f"Uniform mixed-degree: {full}/{n} = {Fraction(full, n)}")
print(f"Uniform binary: {trees[True, True]}/{binary} = {Fraction(trees[True, True], binary)}")
