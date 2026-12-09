"""Pytest configuration: makes the repo root importable and exposes the
computed benchmark metrics as a fixture so the test suite never
recomputes anything."""

import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pytest


@pytest.fixture(scope="session")
def metrics():
    with open(os.path.join(ROOT, "outputs", "benchmark_metrics.json"),
              encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="session")
def inputs():
    with open(os.path.join(ROOT, "data", "filings_inputs.json"),
              encoding="utf-8") as fh:
        return json.load(fh)
