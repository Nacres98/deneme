"""When mom leaves: story beats from ../../family/scenes2.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "When mom leaves", beats.shots("15-mom-leaves")
COVER, CREST, CUT_VOICES = (1, 0.7), 10, True
overlay = beats.story
