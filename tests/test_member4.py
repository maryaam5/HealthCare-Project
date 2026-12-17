"""Independent brute-force checks on small randomized data."""
import unittest,sys,random
from itertools import combinations
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eclat_model import run_eclat,minimum_count
from member4_native import apriori_native,fpgrowth_native
from benchmark_member4 import rules

class TestMining(unittest.TestCase):
    def test_brute_force(self):
        rng=random.Random(42)
        for _ in range(15):
            baskets=[tuple(i for i in 'ABCDE' if rng.random()<.5) for j in range(12)]
            for s in [.1,.25,.5,1]:
                expected={}
                for k in range(1,6):
                    for key in combinations('ABCDE',k):
                        count=sum(set(key)<=set(b) for b in baskets)
                        if count>=minimum_count(len(baskets),s): expected[key]=count
                for miner in [run_eclat,apriori_native,fpgrowth_native]: self.assertEqual(expected,miner(baskets,s))
    def test_rules(self):
        found=run_eclat(['AB','AC','ABC','BC','AB'],.4)
        self.assertEqual(found[('A','B')],3)
        self.assertEqual(rules(found,5,.6)[(('A',),('B',))],(.6,.75,.9375))
if __name__=='__main__': unittest.main()
