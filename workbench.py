"""Convenience launcher usable by absolute path from any current directory."""
import sys
# Keep Python from writing caches into the integrity-checked bundled runtime.
sys.dont_write_bytecode = True
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.workbench.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
