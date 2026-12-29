#!/usr/bin/env python3
"""chaos-ctl — executable entry point for chaos control."""

import os
import sys

ROOT = os.path.dirname(os.path.realpath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from chaos_control.cli import main

if __name__ == "__main__":
    sys.exit(main())
