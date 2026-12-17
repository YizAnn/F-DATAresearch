"""Synthetic queue-ranking example. No F-DATA records or official replay code."""
from collections import defaultdict
from dataclasses import dataclass
from math import isclose

DAY = 24
PRIOR_JOBS = 20


@dataclass(frozen=True)
class History:
    account: str
    finished: int
    burden_per_node: float


@dataclass(frozen=True)
class Job:
    key: str
    account: str
    submitted: int
    starts: int  # replay uses this only to check 'not started'
    nodes: int


def history_at(hour, rows):
    """Use a 30-day completion window ending 24 hours before decision."""
    cutoff = hour - DAY
    accounts = defaultdict(list)
    for row in rows:
        if cutoff - 30 * DAY <= row.finished < cutoff:
            accounts[row.account].append(row.burden_per_node)
    mature = [value for values in accounts.values() for value in values]
    if not mature:
        raise ValueError("This example needs mature pooled history")
    return accounts, sum(mature) / len(mature)


def eligible_at(hour, jobs, selected, max_age=4):
    return [j for j in jobs if 0 < hour - j.submitted <= max_age
            and hour < j.starts and j.key not in selected]


def main():
    now = 1_000
    history = [History("h", now - 48, 30.)] * 4
    history += [History("l", now - 48, 0.)] * 8
    history += [History("h", now - 23, 1_000.),  # immature
                History("l", now - 31 * DAY - 1, 1_000.)]  # too old
    jobs = [Job("A", "l", now - 3, now + 5, 12),
            Job("B", "h", now - 2, now + 5, 8),
            Job("C", "h", now - 8, now - 1, 40),  # already started
            Job("D", "l", now + 1, now + 4, 20)]  # future arrival
    eligible = eligible_at(now, jobs, set())
    accounts, pooled = history_at(now, history)

    def score(job):
        h = accounts.get(job.account, [])
        return job.nodes * (sum(h) + PRIOR_JOBS * pooled) / (len(h) + PRIOR_JOBS)

    capacity = 1  # same fixed toy capacity; not official budget accounting
    baseline = sorted(eligible, key=lambda j: (-j.nodes, j.key))[:capacity]
    shrunk = sorted(eligible, key=lambda j: (-score(j), j.key))[:capacity]
    realized = {"A": 0, "B": 80}  # invented outcome, never used in scoring
    assert {j.key for j in eligible} == {"A", "B"}
    # Next tick: a selected job cannot come back; an unselected job may remain.
    assert [j.key for j in eligible_at(now + 1, jobs, {"B"})] == ["A"]
    assert [j.key for j in eligible_at(now + 2, jobs, {"B"})] == ["D"]
    assert isclose(pooled, 10.) and len(accounts["h"]) == 4 and len(accounts["l"]) == 8
    assert baseline[0].key == "A" and shrunk[0].key == "B"
    assert isclose(score(baseline[0]), 85.71428571428571)
    assert isclose(score(shrunk[0]), 106.66666666666667)
    for method, selection in [("requested nodes", baseline), ("shrunk burden", shrunk)]:
        job = selection[0]
        print(f"{method:16s}: job {job.key}, nodes={job.nodes:2d}, "
              f"shrunk score={score(job):6.2f}, toy covered node-hours={realized[job.key]}")
    print("Synthetic checks passed. These are not research results.")


if __name__ == "__main__":
    main()
