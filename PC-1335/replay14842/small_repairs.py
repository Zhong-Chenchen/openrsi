"""Apply the same method to all six 800-vertex controls in the cited table."""
from pathlib import Path

from repair import repair


if __name__ == "__main__":
    for seed in range(101, 107):
        repair(f"N800_s{seed}_unreg_src_cell", Path(__file__).with_name(f"repaired_{seed}.npz"), 7)
