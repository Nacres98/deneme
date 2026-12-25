"""When I was a kid: story beats from ../../family/scenes2.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "When I was a kid", beats.shots("16-was-a-kid")
COVER, CREST, CUT_VOICES = (0, 0.85), 10, True
overlay = beats.story
