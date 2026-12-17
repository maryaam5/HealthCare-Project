"""Vertical ECLAT with transaction-ID sets and depth-first intersections."""
from collections import defaultdict
from fractions import Fraction
from math import ceil


def minimum_count(n, support):
    if not 0 < support <= 1: raise ValueError('Support must be in (0,1]')
    return ceil(Fraction(str(support))*n)


def run_eclat(transactions, min_support=0.05):
    """Return sorted item tuples mapped to their exact support counts."""
    cutoff = minimum_count(len(transactions), min_support)
    vertical = defaultdict(set)
    for tid, basket in enumerate(transactions):
        for item in set(basket):
            vertical[item].add(tid)
    result = {}
    def extend(prefix, candidates):
        for pos, (item, tids) in enumerate(candidates):
            key = prefix+(item,)
            result[key] = len(tids)
            suffix = []
            for other, other_tids in candidates[pos+1:]:
                common = tids & other_tids
                if len(common) >= cutoff: suffix.append((other, common))
            extend(key, suffix)
    extend((), sorted((item,tids) for item,tids in vertical.items() if len(tids)>=cutoff))
    return result
