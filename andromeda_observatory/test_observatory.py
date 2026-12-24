import tempfile
import unittest
from pathlib import Path
from observatory import terms, load, analyze, PERIODS

class ObservatoryTests(unittest.TestCase):
    def test_presence(self):
        self.assertEqual(terms("Trauma trauma and mental health"),
                         {"trauma","trauma trauma","mental","health","mental health"})
    def test_qa(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.csv"
            p.write_text("article_id,journal_key,year,title_raw\n1,a,2005,Trauma\n1,a,2005,Trauma\n2,a,bad,Loss\n",encoding="utf-8")
            rows,qa=load(p)
            self.assertEqual(len(rows),1)
            self.assertEqual(qa["duplicate_key"],1)
            self.assertEqual(qa["invalid_year"],1)
    def test_balanced_change(self):
        rows=[]
        for j in ("a","b"):
            for p,(lo,hi) in enumerate(PERIODS):
                for y in range(lo,hi+1):
                    for i in range(4):
                        rows.append((j,y,{"trauma"} if p else {"loss"}))
        a=analyze(rows)
        x=next(x for x in a["terms"] if x["term"]=="trauma")
        self.assertAlmostEqual(x["delta_pp"],100)
        self.assertEqual(a["eligible_journals"],["a","b"])

if __name__=="__main__":
    unittest.main()
