"""Import shim for the upstream SituationalTesting code.

The upstream package was renamed SitCoT -> SitTest but two modules still
import `SitCoT.*`. We alias the package in sys.modules so the clone can be
used untouched.
"""
import os
import sys

UPSTREAM_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "upstream"))
if UPSTREAM_ROOT not in sys.path:
    sys.path.insert(0, UPSTREAM_ROOT)

import SitTest  # noqa: E402

sys.modules.setdefault("SitCoT", SitTest)
