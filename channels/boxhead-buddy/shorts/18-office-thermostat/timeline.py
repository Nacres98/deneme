"""How to fix an office: beats from ../../family/scenes6.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "How to fix an office", beats.shots("18-office")
COVER, CREST, CUT_VOICES = (0, 0.88), 10, True
LOWPASS = {"s_drill": 2600, "s_tapeoff": 3500, "s_tick": 3000}
overlay = beats.office
