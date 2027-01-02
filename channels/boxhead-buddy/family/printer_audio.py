"""#19 office printer: spoken lines (same voices as #18) and soft effects. python3 printer_audio.py"""
import json
from concurrent.futures import ThreadPoolExecutor
from office_audio import C, G, HERE, L, R, SFX as OLD, sfxgen, tts

SAY = dict(l_hates=(L, "[exasperated, fed up] It HATES me!"), l_maint=(L, "[shouting] Maintenance!"), g_maint=(G, "[shouting] Maintenance!"), l_serious=(L, "[flat, offended disbelief] Seriously?"),
           l_works=(L, "[delighted, amazed] It works!"), g_thanks=(G, "[warm, grateful] Thanks, man."), r_emp=(R, "[proud, warm] Employee of the month!"), r_best=(R, "[quiet, sincere] Great listener."))
SFX = {k: OLD[k] for k in ("s_ofc", "s_press", "s_sipc", "s_tick")} | dict(
    s_jam=("Office printer jamming, paper crunching softly inside, low dull mechanical groan", 1.0), s_spit=("Crumpled paper ball pops out with a soft puff", .5), s_print=("Office laser printer smoothly printing one page, soft low whirr", 1.3),
    s_ready=("Two soft friendly rising notes, low pitched electronic chime", .7), s_error=("One short low soft error buzz, dull and round", .5), s_step2=("Two soft footsteps in sneakers on office carpet", .8),
    s_cardput=("Large cardboard sheet placed upright on a carpet floor, soft thud", .8), s_cardfall=("Large flat cardboard sheet falls over onto carpet, soft flat slap", .9), s_mugput=("Ceramic coffee mug set down gently on a plastic surface", .5), s_clap=("Three people clapping politely in a small carpeted office", 1.6))
if __name__ == "__main__":
    P = json.loads((HERE / "audio" / "prompts.json").read_text())
    with ThreadPoolExecutor(2) as p:
        list(p.map(tts, [(k, i, v) for k, v in SAY.items() for i in range(2)])); list(p.map(lambda a: sfxgen.gen(HERE / "audio", a[0], a[1][0] + C, a[1][1]), SFX.items()))
        list(p.map(lambda k: sfxgen.gen(HERE / "audio", k, P[k]["text"], P[k].get("dur"), P[k].get("infl", .55)), ("b_huh2", "b_mmm2")))
