"""Readable reference implementation of the frozen history score and queue rules.

Times are integer seconds on one consistent clock. Input order defines duplicate
occurrence numbers. No F-DATA records are bundled. This is not the optimized
Numba runner used in the full-scale experiment.
"""
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from hashlib import blake2b
from heapq import heappush, heappop
from math import isfinite
from struct import pack

DAY = 86400


@dataclass(frozen=True)
class Job:
    jid: str
    account: str
    submitted: int
    starts: int
    ended: int
    requested: int
    allocated: int
    duration: float
    exit_code: int

    @property
    def burden(self):
        return (self.exit_code != 0) * self.allocated * self.duration / 3600


def _prefix(rows):
    times, sums = [], [(0., 0., 0.)]
    for j in sorted(rows, key=lambda j: (j.ended, j.submitted)):
        times.append(j.ended)
        d, y, z = sums[-1]
        sums.append((d + (j.exit_code != 0), y + j.burden,
                     z + j.burden / max(j.requested, 1)))
    return times, sums


def _window(index, t, days, lag):
    times, sums = index
    left = bisect_left(times, t - (days + lag) * DAY)
    right = bisect_left(times, t - lag * DAY)
    return right - left, tuple(b - a for a, b in zip(sums[left], sums[right]))


def scores(jobs, days=30, lag=1, shrink=20.):
    """Scores fixed at submission; window indexed by completed-job timestamps."""
    if days <= 0 or lag <= 0 or shrink <= 0:
        raise ValueError('positive window, lag and shrinkage required')
    groups = defaultdict(list)
    for j in jobs:
        if not (j.submitted <= j.starts <= j.ended and
                min(j.requested, j.allocated, j.duration) >= 0 and
                isfinite(j.duration)):
            raise ValueError('invalid job')
        groups[j.account].append(j)
    pooled = _prefix(jobs)
    local = {u: _prefix(rows) for u, rows in groups.items()}
    out = {name: [] for name in ('anchor', 'nodes', 'p_nodes', 'raw', 'fifo')}
    for j in jobs:
        n, total = _window(pooled, j.submitted, days, lag)
        m, own = _window(local[j.account], j.submitted, days, lag)
        g = [(v + .5) / (n + 1) for v in total]
        p, y, z = [(v + shrink * c) / (m + shrink) for v, c in zip(own, g)]
        r = max(j.requested, 1)
        for name, value in zip(out, (r*z, j.requested, r*p, y, -j.submitted)):
            out[name].append(value)
    return out


def tie_keys(jobs, seed=20261214):
    counts, keys = defaultdict(int), []
    for j in jobs:
        fields = (j.jid, j.account, j.submitted, j.requested)
        occurrence = counts[fields]
        counts[fields] += 1
        encoded = [str(x).encode('utf-8') for x in fields]
        msg = b''.join(pack('>I', len(x)) + x for x in encoded)
        keys.append(blake2b(msg + pack('>Q', occurrence), digest_size=16,
                            key=pack('>Q', seed), person=b'FDATA-R4-tie-v1').digest())
    if len(set(keys)) != len(keys):
        raise ValueError('tie key collision')
    return keys


def replay(jobs, values, *, origin, end, step=3600, age=14400, cap=20, seed=20261214):
    """Continuous ticks origin+step ... end; returns row index -> review time.

    A job is eligible iff submitted < tick < starts and tick-submitted <= age.
    Unfilled capacity expires. A selected row never returns to the queue.
    Pass warm-up records and origin explicitly when evaluating a later cohort.
    """
    if step <= 0 or age <= 0 or cap < 0 or end < origin or len(values) != len(jobs):
        raise ValueError('invalid replay inputs')
    if not all(isfinite(v) for v in values):
        raise ValueError('nonfinite score')
    ties = tie_keys(jobs, seed)
    arrivals = sorted(range(len(jobs)), key=lambda i: jobs[i].submitted)
    heap, selected, pos = [], {}, 0
    for t in range(origin + step, end + 1, step):
        while pos < len(arrivals) and jobs[arrivals[pos]].submitted < t:
            i = arrivals[pos]
            pos += 1
            j = jobs[i]
            if t < j.starts and t - j.submitted <= age:
                heappush(heap, (-values[i], ties[i], i))
        filled = 0
        while heap and filled < cap:
            _, _, i = heappop(heap)
            j = jobs[i]
            if t >= j.starts or t - j.submitted > age:
                continue
            selected[i] = t
            filled += 1
    return selected


def coverage(jobs, selected, *, start, end):
    """By submission cohort [start, end), not review month; undefined if Y=0."""
    cohort = [i for i, j in enumerate(jobs) if start <= j.submitted < end]
    total = sum(jobs[i].burden for i in cohort)
    captured = sum(jobs[i].burden for i in cohort if i in selected)
    return captured / total if total else None
