import unittest
from itertools import product
from models import MAX_PAGE, POLICIES, SAMPLE_INPUTS, SimulationInput, sample_result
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

    def test_invalid_reference_strings(self):
        for raw in ("", "  ", "1,,2", "1, ,2", ",1", "1,", "1 -2", "1.5",
                    "0 x", "1;2", str(MAX_PAGE + 1), "1 " * 501):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                SimulationInput.parse(raw, 3, "FIFO")

    def test_frame_boundaries(self):
        for count in (-1, 0, 51, 1.5, True, "3"):
            with self.subTest(count=count), self.assertRaises(ValueError):
                SimulationInput.parse("0 1", count, "FIFO")
        for count in (1, 50):
            request = SimulationInput.parse("0, 1  2", count, "FIFO")
            self.assertEqual(request.pages, (0, 1, 2))
            self.assertEqual(len(simulate(request).steps[-1].frames), count)

    def test_fifo_hits_preserve_eviction_order(self):
        result = compare("1 2 3 1 2 4 3 5 6", 3)["FIFO"]
        self.assertEqual([s.victim for s in result.steps if s.victim is not None],
                         [1, 2, 3])
        for i in (3, 4, 6):
            step = result.steps[i]
            self.assertTrue(step.hit)
            self.assertIsNone(step.victim)
            self.assertEqual(step.frames, result.steps[i - 1].frames)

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
