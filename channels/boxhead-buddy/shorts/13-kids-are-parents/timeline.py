"""If kids were the parents: story beats from ../../family/scenes2.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "If kids were the parents", beats.shots("13-kids-are-parents")
COVER, CREST, CUT_VOICES = (0, 0.55), 10, True
overlay = beats.story
