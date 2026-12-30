"""Folha de conferência: um quadro no fim de cada cena. Uso: python3 videos/folha.py videos/<slug>"""
import json, subprocess, sys, pathlib
d = pathlib.Path(sys.argv[1]); s = d/"saida"
ts = [round(c["fim"]-0.3, 1) for c in json.loads((s/"tempos.json").read_text())["cenas"]]
subprocess.run(["node", ".claude/skills/videos-flamme/scripts/render.cjs", str(d), "--quadros", ",".join(map(str, ts))], check=True, capture_output=True)
args, f = [], ""
for i, t in enumerate(ts): args += ["-i", str(s/f"q_{t:g}.jpg")]; f += f"[{i}]scale=360:640[s{i}];"
lay = "|".join(f"{(i%5)*360}_{(i//5)*640}" for i in range(len(ts)))
f += "".join(f"[s{i}]" for i in range(len(ts))) + f"xstack=inputs={len(ts)}:layout={lay}:fill=white"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f, str(s/"folha.jpg")], check=True)
