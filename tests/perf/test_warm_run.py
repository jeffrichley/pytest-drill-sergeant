"""The speed budget: a warm run with nothing changed takes a sliver of the cold run
that filled the cache, about 1.4% of it on a Mac (2.56 s cold, 36 ms warm). The test
allows about twice that, 3%, measured against the cold run on the same machine, so a
slow CI machine passes and a real slowdown doesn't. A very fast machine is held to no
less than 150 ms, where timer noise would otherwise decide.

The suite in `suite/` is committed, never generated at run time: 300 small test
files of the everyday kinds, a few with the slips drill-sergeant reports. It is
analysed, never run.
"""

import statistics
import time
from pathlib import Path

import pytest

from pytest_drill_sergeant.engine import Config, inspect

SUITE = Path(__file__).parent / "suite"

# The share of the cold run a warm run with nothing changed may take, and its floor.
WARM_SHARE = 0.03
FLOOR_SECONDS = 0.150


@pytest.mark.perf
def test_warm_run_with_nothing_changed_stays_within_its_share_of_the_cold_run(
    cache_dir,
):
    files = sorted(SUITE.rglob("test_*.py"))
    start = time.perf_counter()
    inspect(files, Config(), cache_dir=cache_dir)
    cold = time.perf_counter() - start
    times = []
    for _ in range(5):
        start = time.perf_counter()
        inspect(files, Config(), cache_dir=cache_dir)
        times.append(time.perf_counter() - start)

    assert len(files) == 300
    assert statistics.median(times) <= max(WARM_SHARE * cold, FLOOR_SECONDS)
