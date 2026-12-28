"""How many balloons to fly?: beats from ../../family/scenes5.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "How many balloons to fly?", beats.shots("17-balloons")
COVER, CREST, CUT_VOICES = (4, 0.93), 10, True
overlay = beats.balloons
