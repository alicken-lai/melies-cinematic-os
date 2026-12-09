# SPDX-License-Identifier: Apache-2.0
"""Run the local source audit."""

from __future__ import annotations

import sys

from engine.cli import main

if __name__ == "__main__":
    sys.exit(main(["audit", "--source-dir", "sources/private"]))
