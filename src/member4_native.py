"""Independent reference implementations, NOT Member 3's mlxtend implementations."""
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
from eclat_model import minimum_count


def apriori_native(transactions, support):
    """Breadth-first candidate generation, subset pruning, horizontal Boolean scans."""
    cutoff = minimum_count(len(transactions), support)
    singles = Counter(i for b in transactions for i in set(b))
    items = sorted(i for i,c in singles.items() if c>=cutoff)
    cols = {i:j for j,i in enumerate(items)}
    matrix = np.zeros((len(transactions),len(items)),dtype=bool)
    for row,b in enumerate(transactions):
        for i in b:
            if i in cols: matrix[row,cols[i]]=True
    result = {(i,):singles[i] for i in items}; level=set(result)
    while level:
        groups=defaultdict(list); nxt=set()
        for key in sorted(level): groups[key[:-1]].append(key[-1])
        for prefix,suffix in groups.items():
            for a,b in combinations(suffix,2):
                key=prefix+(a,b)
                if not all(key[:j]+key[j+1:] in level for j in range(len(key))): continue
                count=int(np.count_nonzero(np.all(matrix[:,[cols[i] for i in key]],axis=1)))
                if count>=cutoff: result[key]=count; nxt.add(key)
        level=nxt
    return result


class Node:
    __slots__=('item','count','parent','children')
    def __init__(self,item,parent):
        self.item,self.parent=item,parent; self.count=0; self.children={}


def fpgrowth_native(transactions,support):
    """Weighted FP-tree and recursive conditional pattern bases."""
    cutoff=minimum_count(len(transactions),support); result={}
    def mine(paths,prefix):
        counts=Counter()
        for path,w in paths:
            for i in path: counts[i]+=w
        freq={i:c for i,c in counts.items() if c>=cutoff}
        if not freq: return
        root=Node(None,None); header=defaultdict(list)
        for path,w in paths:
            node=root
            for i in sorted((i for i in path if i in freq),key=lambda i:(-freq[i],i)):
                if i not in node.children:
                    child=Node(i,node); node.children[i]=child; header[i].append(child)
                node=node.children[i]; node.count+=w
        for i in sorted(freq,key=lambda i:(freq[i],i)):
            suffix=prefix+(i,); result[tuple(sorted(suffix))]=freq[i]; conditional=[]
            for node in header[i]:
                path=[]; parent=node.parent
                while parent.item is not None: path.append(parent.item); parent=parent.parent
                if path: conditional.append((path,node.count))
            mine(conditional,suffix)
    mine(list(Counter(tuple(sorted(set(b))) for b in transactions).items()),())
    return result
