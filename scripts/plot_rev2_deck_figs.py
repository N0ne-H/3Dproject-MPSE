#!/usr/bin/env python3
"""Redraw two English deck charts from repository data (NumPy + Pillow).

--calibration PNG  page 9 : per-scene Spearman rho against pairwise pose error,
                            from results/l2_calibration.jsonl (nine report scenes).
--trajectory PNG   page 15: camera centres after Sim(3) alignment to COLMAP and the
                            per-frame distance, from predictions/*/nantou/gate100.npy.

Usage (repository root):
    python scripts/plot_rev2_deck_figs.py --repo . --calibration calib.png --trajectory traj.png
"""
import argparse
import json
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SS = 2
NAVY, TEAL, ORANGE, RED, GREY, INK = "#1B3A6B", "#00A6A6", "#E87722", "#D64550", "#7A8696", "#0F1B2D"
DEV = {("7scenes", "chess"), ("tum_rgbd", "rgbd_dataset_freiburg2_desk")}


def font(size, bold=False):
    for name in (("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf") if bold
                 else ("DejaVuSans.ttf", "arial.ttf", "Arial.ttf")):
        try:
            return ImageFont.truetype(name, size * SS)
        except OSError:
            continue
    raise SystemExit("no usable TrueType font")


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * SS, h * SS), "white")
        self.d = ImageDraw.Draw(self.img)

    def line(self, pts, color, width=2):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=color, width=round(width * SS), joint="curve")

    def text(self, x, y, s, size, color=INK, bold=False, anchor="mm"):
        self.d.text((x * SS, y * SS), s, font=font(size, bold), fill=color, anchor=anchor)

    def rect(self, x0, y0, x1, y1, color):
        self.d.rectangle((x0 * SS, min(y0, y1) * SS, x1 * SS, max(y0, y1) * SS), fill=color)

    def dot(self, x, y, r, fill, outline="white"):
        self.d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=fill,
                       outline=outline, width=SS)

    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.resize((self.w, self.h), Image.Resampling.LANCZOS).save(path, optimize=True)
        print("wrote", path)


def calibration(repo, out):
    scenes = {}
    for line in (repo / "results/l2_calibration.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["method"] == "vggt_calib" and (r["dataset"], r["scene"]) not in DEV:
            scenes[r["dataset"], r["scene"]] = r["extra"]
    assert len(scenes) == 9, len(scenes)
    c = Canvas(1300, 440)
    y_of = lambda v: 52 + (0.5 - v) / 1.3 * 330          # axis from +0.5 to -0.8
    for v in (0.4, 0.2, 0.0, -0.2, -0.4, -0.6, -0.8):
        c.line([(150, y_of(v)), (1290, y_of(v))], INK if v == 0 else "#E1E6ED", 2)
        c.text(140, y_of(v), f"{v:+.1f}" if v else "0", 30, GREY, anchor="rm")
    tag = Image.new("RGB", (340 * SS, 44 * SS), "white")
    ImageDraw.Draw(tag).text((170 * SS, 22 * SS), "Spearman ρ", font=font(32), fill=INK, anchor="mm")
    c.img.paste(tag.rotate(90, expand=True), (4 * SS, 46 * SS))
    specs = (("parallax_spearman", "parallax", TEAL), ("conf_spearman", "confidence", ORANGE),
             ("overlap_spearman", "overlap", NAVY), ("relrot_spearman", "rotation", GREY))
    for k, (key, name, color) in enumerate(specs):
        x = 262 + k * 270
        vals = sorted(e[key] for e in scenes.values())
        m = median(vals)
        c.rect(x - 70, y_of(0), x + 70, y_of(m), color)
        for n, v in enumerate(vals):
            c.dot(x + ((n * 5) % 9 - 4) * 12, y_of(v), 8, INK)
        c.text(x + 78, y_of(m) + (24 if m < 0 else -24), f"{m:+.2f}", 34, color, True, "lm")
        c.text(x, 414, name, 34, INK, True)
        print(f"{key}: median {m:+.4f} over {len(vals)} scenes, range {vals[0]:+.4f}..{vals[-1]:+.4f}")
    c.text(720, 22, "bars: median of 9 report scenes · dots: single scenes", 30, GREY)
    c.save(out)


def sim3(src, dst):
    ms, md = src.mean(0), dst.mean(0)
    u, s, vt = np.linalg.svd((dst - md).T @ (src - ms) / len(src))
    fix = np.diag([1, 1, np.sign(np.linalg.det(u) * np.linalg.det(vt))])
    rot = u @ fix @ vt
    scale = np.trace(np.diag(s) @ fix) / ((src - ms) ** 2).sum(1).mean()
    return scale * (src - ms) @ rot.T + md


def trajectory(repo, out):
    load = lambda m: np.load(repo / f"predictions/{m}/nantou/gate100.npy")
    ref = load("colmap")
    gt = ref[:, :3, 3]
    up = lambda p: (p - gt[0]) @ ref[0, :3, :3]          # axes of the first COLMAP camera
    runs = {}
    for m in ("vggt", "vggt_omega"):
        aligned = sim3(load(m)[:, :3, 3], gt)
        err = np.linalg.norm(aligned - gt, axis=1)
        print(f"{m}: ATE RMSE {np.sqrt((err ** 2).mean()):.6f}, max frame error {err.max():.4f}")
        runs[m] = up(aligned), err
    c = Canvas(1800, 560)
    # left: top view, equal axes
    g = up(gt)
    allp = np.vstack([g] + [r[0] for r in runs.values()])[:, [0, 2]]
    lo, hi = allp.min(0), allp.max(0)
    x0, y0, x1, y1 = 90, 76, 640, 460
    s = min((x1 - x0) / (hi[0] - lo[0]), (y1 - y0) / (hi[1] - lo[1]))
    to = lambda p: [(x0 + (q[0] - lo[0]) * s, y1 - (q[2] - lo[1]) * s) for q in p]
    for v in range(int(np.ceil(lo[0] / 2) * 2), int(hi[0]) + 1, 2):
        x = x0 + (v - lo[0]) * s
        c.line([(x, y0), (x, y1)], "#E1E6ED")
        c.text(x, y1 + 26, str(v), 28, GREY)
    for v in range(int(np.ceil(lo[1] / 2) * 2), int(hi[1]) + 1, 2):
        y = y1 - (v - lo[1]) * s
        c.line([(x0, y), (x0 + (hi[0] - lo[0]) * s, y)], "#E1E6ED")
        c.text(x0 - 16, y, str(v), 28, GREY, anchor="rm")
    c.line(to(g), NAVY, 9)
    c.line(to(runs["vggt"][0]), ORANGE, 4)
    c.line(to(runs["vggt_omega"][0]), TEAL, 4)
    c.dot(*to(g)[0], 11, INK)
    c.text(to(g)[0][0] + 4, to(g)[0][1] - 58, "frame 0", 28, INK, anchor="lm")
    c.text(330, 34, "Camera path, top view", 34, INK, True)
    c.text(330, 532, "X right, Z forward (COLMAP units)", 28, GREY)
    # right: per-frame error
    a0, b0, a1, b1, top = 780, 76, 1770, 460, 0.5
    assert max(r[1].max() for r in runs.values()) < top
    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        y = b1 - v / top * (b1 - b0)
        c.line([(a0, y), (a1, y)], "#E1E6ED")
        c.text(a0 - 14, y, f"{v:.1f}", 28, GREY, anchor="rm")
    for v in (0, 25, 50, 75, 99):
        c.text(a0 + v / 99 * (a1 - a0), b1 + 26, str(v), 28, GREY)
    for m, color in (("vggt", ORANGE), ("vggt_omega", TEAL)):
        c.line([(a0 + k / 99 * (a1 - a0), b1 - e / top * (b1 - b0)) for k, e in enumerate(runs[m][1])], color, 5)
    c.text(1275, 34, "Distance to COLMAP camera center", 34, INK, True)
    c.text(1275, 532, "frame index", 28, GREY)
    # legends
    for x, y, name, color in ((112, 104, "COLMAP", NAVY), (112, 146, "VGGT-1B", ORANGE), (112, 188, "VGGT-Ω", TEAL),
                              (1230, 104, "VGGT-1B", ORANGE), (1480, 104, "VGGT-Ω", TEAL)):
        c.line([(x, y), (x + 46, y)], color, 8)
        c.text(x + 58, y, name, 30, anchor="lm")
    c.save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=Path("."))
    ap.add_argument("--calibration", type=Path)
    ap.add_argument("--trajectory", type=Path)
    a = ap.parse_args()
    if a.calibration:
        calibration(a.repo, a.calibration)
    if a.trajectory:
        trajectory(a.repo, a.trajectory)
