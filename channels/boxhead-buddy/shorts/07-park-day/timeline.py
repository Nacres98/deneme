"""Boxhead Buddy 07-park-day: one family day, mom vs dad. Beats, voices and SFX live in ../../family/scenes.py."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"
sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "Mom vs dad", beats.shots("07-park-day")
COVER, CREST, CUT_VOICES = (7, 0.4), 10, True
overlay = beats.overlay
