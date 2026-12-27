#!/usr/bin/env python3
import sys
from core.utils import check_for_updates
from core.menu import run_menu

if __name__ == "__main__":
    try:
        check_for_updates()
        run_menu()
    except KeyboardInterrupt:
        sys.exit(0)
