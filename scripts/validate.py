# SPDX-License-Identifier: Apache-2.0
"""Validate public contracts."""

from __future__ import annotations

import sys

from engine.cli import main

if __name__ == "__main__":
    sys.exit(main(["validate"]))
