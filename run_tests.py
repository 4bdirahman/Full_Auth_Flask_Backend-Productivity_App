"""Run pytest after the Python 3.14 ast shim is installed.

Pytest 7.2.0, which this lab pins, still calls ast.Str while rewriting
assertions. That name is gone on Python 3.14 and newer, so the shim has
to load before pytest starts.
"""

import server.compat  # noqa: F401

import pytest

raise SystemExit(pytest.main(["-q"]))
