import os
import sys

SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from Search.uninformed.metrics import SearchTracker, compare_algorithms, compare_all_algorithms

__all__ = ["SearchTracker", "compare_algorithms", "compare_all_algorithms"]