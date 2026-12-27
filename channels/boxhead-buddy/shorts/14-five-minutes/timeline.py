"""Before mom gets home: story beats from ../../family/scenes4.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "Before mom gets home", beats.shots("14-five-minutes")
COVER, CREST, CUT_VOICES = (1, 0.27), 10, False
overlay = beats.story_v3
