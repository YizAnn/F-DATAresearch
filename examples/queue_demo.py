"""Small synthetic example using the submission-time reference implementation."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ranking import DAY, Job, scores, replay, coverage


def main():
    now = 100 * DAY
    history = [Job(str(i), "h", now-3*DAY, now-3*DAY, now-2*DAY,
                   1, 1, 30*3600, 1) for i in range(4)]
    history += [Job(str(i+4), "l", now-3*DAY, now-3*DAY, now-2*DAY,
                    1, 1, 3600, 0) for i in range(8)]
    jobs = history + [
        Job("A", "l", now-3*3600, now+3600, now+7200, 12, 12, 3600, 0),
        Job("B", "h", now-2*3600, now+3600, now+7200, 8, 8, 36000, 1),
    ]
    sc = scores(jobs)
    for name in ("nodes", "anchor"):
        selected = replay(jobs, sc[name], origin=now-3600, end=now, cap=1)
        print(name, [jobs[i].jid for i in selected],
              "synthetic coverage:", coverage(jobs, selected, start=now-4*3600, end=now))
        assert [jobs[i].jid for i in selected] == (["A"] if name == "nodes" else ["B"])


if __name__ == "__main__":
    main()
