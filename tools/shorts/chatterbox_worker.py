"""Chatterbox TTS worker. Runs inside .venv-cb (its own torch), started by tools/shorts/voice.py:tts_chatterbox.

job.json: {"ref": wav, "exaggeration": .5, "cfg_weight": .5, "gap": .12, "seed": 0,
           "lines": [{"text": "...", "out": "x.wav"}]}
Each line is spoken sentence by sentence (long inputs are where Chatterbox drops or invents words) and the
sentences are joined with a short pause. Every output keeps Chatterbox's PerTh watermark.
"""
import json
import re
import sys
import warnings

warnings.filterwarnings("ignore")
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import torch  # noqa: E402
from chatterbox.tts import ChatterboxTTS  # noqa: E402


def sentences(text):
    parts = re.split(r'(?<=[.!?])["”]?\s+(?=["“]?[A-Z0-9$])', text.strip())
    out = []
    for p in parts:  # glue very short bits ("Gone.") to the previous sentence: alone they come out rushed
        if out and len(p.split()) <= 2 and len(out[-1].split()) < 25:
            out[-1] += " " + p
        else:
            out.append(p)
    return [p for p in out if p.strip()]


def trim(w, sr, db=-42):
    """Drop leading/trailing near-silence so the sentence gap is ours, not the model's."""
    a = np.abs(w)
    thr = 10 ** (db / 20) * max(a.max(), 1e-6)
    idx = np.where(a > thr)[0]
    if not len(idx):
        return w
    pad = int(0.03 * sr)
    return w[max(idx[0] - pad, 0): idx[-1] + pad]


def main():
    job = json.load(open(sys.argv[1]))
    torch.manual_seed(job.get("seed", 0))
    m = ChatterboxTTS.from_pretrained(device="cpu")
    m.prepare_conditionals(job["ref"], exaggeration=job.get("exaggeration", 0.5))
    gap = np.zeros(int(job.get("gap", 0.12) * m.sr), np.float32)
    for item in job["lines"]:
        chunks = []
        for s in sentences(item["text"]):
            w = m.generate(s, exaggeration=job.get("exaggeration", 0.5), cfg_weight=job.get("cfg_weight", 0.5),
                           temperature=job.get("temperature", 0.8))
            chunks += [trim(w.squeeze(0).numpy(), m.sr), gap]
        aud = np.concatenate(chunks[:-1]) if chunks else np.zeros(2400, np.float32)
        sf.write(item["out"], aud, m.sr)
        print(item["out"], round(len(aud) / m.sr, 2), flush=True)


if __name__ == "__main__":
    main()
