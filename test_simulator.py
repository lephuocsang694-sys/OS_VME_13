import unittest
from itertools import product
from models import POLICIES, SAMPLE_INPUTS, SimulationInput, sample_result
from simulator import compare, simulate
from main import rows


class Tests(unittest.TestCase):
    def test_examples(self):
        for name in POLICIES:
            with self.subTest(name=name):
                self.assertEqual(simulate(SAMPLE_INPUTS[name]), sample_result(name))

    def test_belady(self):
        seq = "1 2 3 4 1 2 5 1 2 3 4 5"
        self.assertEqual([compare(seq,n)["FIFO"].faults for n in (3,4)], [9,10])

    def test_recent_hit(self):
        result = compare("1,2,1,3",2)
        self.assertEqual(result["LRU"].steps[-1].victim,2)
        self.assertEqual(result["FIFO"].steps[-1].victim,1)

    def test_zero(self):
        for r in compare("0 0 1",1).values():
            self.assertEqual([s.victim for s in r.steps], [None,None,0])
            self.assertEqual(list(rows(r))[-1][-4],"0")

    def test_clock(self):
        steps = compare("7 0 1 2 0",3)["Second-Chance"].steps
        self.assertEqual(steps[3].clock.bits,(1,0,0))
        self.assertEqual(steps[4].clock.bits,(1,1,0))
        self.assertEqual(steps[4].clock.pointer,1)

    def test_opt(self):
        self.assertEqual(compare("1 2 3 1",2)["OPT"].steps[2].victim,2)
        self.assertEqual(compare("1 2 3",2)["OPT"].steps[2].victim,1)

    def test_limits(self):
        for r in compare("0 "*500,50).values():
            self.assertEqual((r.hits,r.faults),(499,1))
        for raw,n in [("",1),("0",0),("1",51),("-1",2),("1,,2",2),("2 "*501,1)]:
            with self.assertRaises(ValueError):
                compare(raw,n)

    def test_short_sequences(self):
        for seq in product("012",repeat=5):
            results = compare(" ".join(seq),2)
            for r in results.values():
                self.assertEqual(r.hits+r.faults,5)
                self.assertLessEqual(results["OPT"].faults,r.faults)


if __name__ == "__main__":
    unittest.main()
