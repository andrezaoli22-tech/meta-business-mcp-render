#!/usr/bin/env python3
"""Caixa do rosto e altura do QUEIXO quadro a quadro com o detector YuNet (OpenCV).

Mais preciso que rostos.py (que estima pelo matte e costuma subestimar o queixo em planos fechados).
Uso:
  python3 queixo.py video.mp4 --saida trabalho/rostos.json
Saída igual à do rostos.py: {"fps", "quadros":[{"t","x0","x1","y0","y1","boca"}]} em frações do quadro;
y1 = base do rosto (≈ queixo + 2% de folga). Instala opencv-python-headless e baixa o modelo se faltar.
"""
import argparse
import json
import os
import subprocess
import sys

MODELO = os.path.expanduser("~/.cache/edicao-reels/modelos/face_detection_yunet_2023mar.onnx")
URL = "https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--saida", default="rostos.json")
    a = ap.parse_args()
    try:
        import cv2
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "opencv-python-headless"], check=True)
        import cv2
    if not os.path.exists(MODELO):
        os.makedirs(os.path.dirname(MODELO), exist_ok=True)
        subprocess.run(["curl", "-sSfL", "-o", MODELO, URL], check=True)
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w0, h0 = int(cap.get(3)), int(cap.get(4))
    W = 540
    H = int(round(h0 * W / w0))
    det = cv2.FaceDetectorYN.create(MODELO, "", (W, H), 0.6)
    out, n = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        _, faces = det.detect(cv2.resize(f, (W, H)))
        q = {"t": round(n / fps, 3)}
        if faces is not None and len(faces):
            fc = max(faces, key=lambda r: r[2] * r[3])
            x, y, w, h = (float(v) for v in fc[:4])
            q.update(x0=round(x / W, 4), x1=round((x + w) / W, 4), y0=round(y / H, 4),
                     y1=round((y + h) / H, 4), boca=round(float(fc[11] + fc[13]) / 2 / H, 4))
        out.append(q)
        n += 1
    with open(a.saida, "w") as fh:
        json.dump({"fps": fps, "quadros": out}, fh)
    achados = sum(1 for q in out if "y1" in q)
    print(f"OK → {a.saida} ({achados}/{n} quadros com rosto)")


if __name__ == "__main__":
    main()
