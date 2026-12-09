# SPDX-License-Identifier: Apache-2.0
"""Rebuild dist and llms.txt from approved records only."""

from __future__ import annotations

import sys

from engine.cli import main

if __name__ == "__main__":
    sys.exit(main(["build-public"]))
