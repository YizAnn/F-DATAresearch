import random
import unittest
from ranking import DAY, Job, coverage, replay, scores, tie_keys


def job(key, u, a, s, e, r=1, y=0):
    return Job(key, u, a, s, e, r, 1, y*3600, int(y != 0))


class RankingTests(unittest.TestCase):
    def test_history_bounds_and_future_mutation(self):
        a = 100 * DAY
        rows = [job('old','u',a-32*DAY,a-32*DAY,a-31*DAY, y=2),
                job('recent','u',a-2*DAY,a-2*DAY,a-DAY,y=900),
                job('new','u',a,a+3600,a+7200, r=10, y=999)]
        result = scores(rows)['anchor'][-1]
        self.assertAlmostEqual(result, 10*(2+20*1.25)/21)
        rows[-1] = job('new','u',a,a+3600,a+7200,r=10,y=123456)
        self.assertEqual(scores(rows)['anchor'][-1], result)

    def test_empty_history(self):
        self.assertEqual(scores([job('a','new',0,5,10,r=4)])['anchor'], [2.])

    def test_queue_boundaries_and_duplicate_keys(self):
        rows = [job('x','u',0,60,70), job('x','u',0,61,70),
                job('b','u',60,121,125), job('c','u',59,121,125)]
        self.assertEqual(len(set(tie_keys(rows))), 4)
        self.assertEqual(replay(rows,[9,8,7,6],origin=0,end=120,step=60,age=60,cap=1), {1:60,2:120})
        self.assertEqual(replay(rows,[9,8,7,6],origin=0,end=120,step=60,age=60,cap=2), {1:60,3:60,2:120})

    def test_heap_matches_direct_scan(self):
        rng = random.Random(825)
        for _ in range(100):
            rows = []
            for i in range(100):
                a = rng.randrange(-60,1440)
                s = a + rng.randrange(0,500)
                rows.append(job(str(i),'u',a,s,s+1))
            values = [rng.randrange(5) for _ in rows]
            cap, age = rng.randrange(1,11), rng.choice([60,240,1440])
            ties = tie_keys(rows)
            direct = {}
            for t in range(60,1441,60):
                ix = [i for i,j in enumerate(rows) if j.submitted<t<j.starts and t-j.submitted<=age and i not in direct]
                for i in sorted(ix,key=lambda i:(-values[i],ties[i]))[:cap]:
                    direct[i] = t
            self.assertEqual(replay(rows,values,origin=0,end=1440,step=60,age=age,cap=cap),direct)

    def test_coverage_uses_submission_cohort(self):
        rows = [job('a','u',0,120,180,y=2),job('b','u',60,120,180,y=8)]
        self.assertEqual(coverage(rows,{0:60},start=0,end=120),.2)
        self.assertIsNone(coverage(rows,{},start=120,end=240))


if __name__ == '__main__':
    unittest.main()
