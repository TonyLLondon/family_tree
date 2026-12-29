#!/usr/bin/env python3
"""IRDC harvest CLI shim — projects/irdc_harvest/runner/irdc_search.py"""
from __future__ import annotations

import runpy
from pathlib import Path

TARGET = (
    Path(__file__).resolve().parents[1]
    / "projects"
    / "irdc_harvest"
    / "runner"
    / "irdc_search.py"
)

if __name__ == "__main__":
    runpy.run_path(str(TARGET), run_name="__main__")
