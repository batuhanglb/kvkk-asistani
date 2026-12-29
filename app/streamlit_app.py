"""Main entry point. Run from the project root with Streamlit."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.interface import run

run()
