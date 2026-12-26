#!/usr/bin/env python3
"""Draw the gate100 frame-pair constraint graphs from saved BA run records.

Layout: rows VGGT-1B / VGGT-Omega, columns hard gating / soft gating / ungated BA.
All six panels use one pairing scheme, one seed and one node layout.

Input (``--runs-dir``): the six ``{base}__{method}__{seed}.json`` files written by
``experiments/gate100/run100.py``. See experiments/gate100/records. For the default figure:

    vggt__gated_p3d__0.json        vggt_omega__gated_p3d__0.json
    vggt__soft_p3d__0.json         vggt_omega__soft_p3d__0.json
    vggt__uncond_p3d_cauchy__0.json  vggt_omega__uncond_p3d_cauchy__0.json

``info.pair_weights`` holds ``[i, j, weight, valid_start, valid_end]``. An edge is drawn
only if ``valid_end > 0``. The recomputed edge, component and isolated-node counts must
equal ``info.graph``; otherwise the script stops without writing a figure.

Usage:
    python scripts/plot_gate100_graph.py --runs-dir experiments/gate100/records \
        --output report/figs/gate100_constraint_graph.png

Dependencies: Pillow only.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

N = 100                      # frames
COLS, ROWS = 20, 5           # serpentine capture-order layout
W, H, SS = 2880, 1010, 2     # output size and supersampling factor
BASES = (("vggt", "VGGT-1B"), ("vggt_omega", "VGGT-Ω"))
MODES = (("gated_p3d", "Hard gating"), ("soft_p3d", "Soft gating"),
         ("uncond_p3d_cauchy", "Ungated BA"))
PAIRINGS = {"original": ("", "original pairing (99 adjacent + 21 two frames apart)"),
            "multi": ("multi_", "multi-stride pairing (gaps 1, 2, 4, 8, 10)")}
NAVY, TEAL, RED, GREY, INK = "#1B3A6B", "#00A6A6", "#D64550", "#9AA5B4", "#0F1B2D"


def topology(n, edges):
    """Return (components, isolated) by union-find."""
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in edges:
        parent[find(i)] = find(j)
    linked = {k for e in edges for k in e}
    return len({find(k) for k in range(n)}), n - len(linked)


def load_panel(runs_dir, base, method, seed):
    path = Path(runs_dir) / f"{base}__{method}__{seed}.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    if (record["base"], record["method"], record["seed"]) != (base, method, seed):
        raise SystemExit(f"{path.name}: record identity does not match its file name")
    info = record["info"]
    pairs = info["pair_weights"]
    if len({(p[0], p[1]) for p in pairs}) != len(pairs):
        raise SystemExit(f"{path.name}: duplicate candidate pairs")
    if any(not 0 <= p[0] < p[1] < N for p in pairs):
        raise SystemExit(f"{path.name}: frame index out of range")
    edges = [(p[0], p[1], p[2]) for p in pairs if p[4] > 0]
    comps, isolated = topology(N, [e[:2] for e in edges])
    got = {"components": comps, "isolated": isolated, "edges": len(edges)}
    if got != info["graph"]:
        raise SystemExit(f"{path.name}: recomputed {got} != saved {info['graph']}")
    return {"edges": edges, "candidates": [(p[0], p[1]) for p in pairs], **{
        k: got[k] for k in ("components", "isolated")}}


def font(size, bold=False):
    names = (("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf") if bold
             else ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf"))
    for name in names:
        try:
            return ImageFont.truetype(name, size * SS)
        except OSError:
            continue
    raise SystemExit("no usable TrueType font (install DejaVu Sans or Arial)")


def blend(color, alpha):
    """Opaque equivalent of `color` at `alpha` on white."""
    rgb = [int(color[k:k + 2], 16) for k in (1, 3, 5)]
    return tuple(round(255 + (c - 255) * alpha) for c in rgb)


def edge_style(weight):
    return round((2 + 6 * weight) * SS), blend(TEAL, 0.30 + 0.70 * weight)


def node_xy(k, box):
    x0, y0, x1, y1 = box
    row, col = divmod(k, COLS)
    if row % 2:
        col = COLS - 1 - col                 # serpentine: consecutive frames stay adjacent
    return x0 + (x1 - x0) * col / (COLS - 1), y0 + (y1 - y0) * row / (ROWS - 1)


def draw_edge(d, i, j, weight, box):
    (xa, ya), (xb, yb) = node_xy(i, box), node_xy(j, box)
    width, color = edge_style(weight)
    if j - i == 1:
        pts = [(xa, ya), (xb, yb)]
    else:                                    # bow longer gaps so they do not hide on the row
        bow = (26 + 5 * (j - i)) * SS
        cx, cy = (xa + xb) / 2, (ya + yb) / 2
        if abs(ya - yb) < 1:
            cy -= bow
        else:
            cx += bow if i // COLS % 2 == 0 else -bow
        pts = [((1 - t) ** 2 * xa + 2 * t * (1 - t) * cx + t * t * xb,
                (1 - t) ** 2 * ya + 2 * t * (1 - t) * cy + t * t * yb)
               for t in (k / 16 for k in range(17))]
    d.line(pts, fill=color, width=width, joint="curve")


def draw_node(d, x, y, linked):
    r = (10 if linked else 9) * SS
    if linked:
        d.ellipse((x - r, y - r, x + r, y + r), fill=NAVY)
    else:
        d.ellipse((x - r, y - r, x + r, y + r), fill="white", outline=GREY, width=3 * SS)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs-dir", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--seed", type=int, default=0, choices=(0, 1, 2))
    ap.add_argument("--pairing", choices=PAIRINGS, default="original")
    a = ap.parse_args()
    prefix, pairing = PAIRINGS[a.pairing]
    panels = {(b, m): load_panel(a.runs_dir, b, prefix + m, a.seed)
              for b, _ in BASES for m, _ in MODES}
    if len({tuple(p["candidates"]) for p in panels.values()}) != 1:
        raise SystemExit("panels do not share the same candidate pairs")

    img = Image.new("RGB", (W * SS, H * SS), "white")
    d = ImageDraw.Draw(img)
    left, gap, top, pw, ph = 110, 40, 66, 890, 390

    def text(x, y, s, size, color=INK, bold=False, anchor="mm"):
        d.text((x * SS, y * SS), s, font=font(size, bold), fill=color, anchor=anchor)

    for c, (_, title) in enumerate(MODES):
        text(left + c * (pw + gap) + pw / 2, 32, title, 46, bold=True)
    for r, (base, name) in enumerate(BASES):
        y0 = top + r * (ph + 24)
        tag = Image.new("RGB", (ph * SS, 70 * SS), "white")
        ImageDraw.Draw(tag).text((ph * SS / 2, 35 * SS), name, font=font(46, True),
                                 fill=NAVY, anchor="mm")
        img.paste(tag.rotate(90, expand=True), (16 * SS, y0 * SS))
        for c, (method, _) in enumerate(MODES):
            p = panels[base, method]
            x0 = left + c * (pw + gap)
            d.rounded_rectangle((x0 * SS, y0 * SS, (x0 + pw) * SS, (y0 + ph) * SS),
                                radius=14 * SS, outline="#CBD3DE", width=2 * SS)
            box = tuple(v * SS for v in (x0 + 52, y0 + 52, x0 + pw - 52, y0 + 300))
            for i, j, w in sorted(p["edges"], key=lambda e: e[2]):
                draw_edge(d, i, j, w, box)
            linked = {k for e in p["edges"] for k in e[:2]}
            for k in range(N):
                draw_node(d, *node_xy(k, box), k in linked)
            comp = "component" if p["components"] == 1 else "components"
            text(x0 + pw / 2, y0 + 352,
                 f"{len(p['edges'])} edges · {p['components']} {comp} · {p['isolated']} isolated",
                 39, RED if p["isolated"] else INK, True)
            print(f"{base:11s} {prefix + method:24s} seed={a.seed} edges={len(p['edges'])} "
                  f"components={p['components']} isolated={p['isolated']} matches info.graph")

    y = 924
    draw_node(d, 130 * SS, y * SS, True)
    text(152, y, "frame with a pair edge", 34, anchor="lm")
    draw_node(d, 640 * SS, y * SS, False)
    text(662, y, "isolated frame (no pair edge)", 34, anchor="lm")
    x = 1330
    text(x, y, "edge weight w:", 34, anchor="lm")
    x += 290
    for w in (0.1, 0.5, 1.0):
        width, color = edge_style(w)
        d.line((x * SS, y * SS, (x + 80) * SS, y * SS), fill=color, width=width)
        text(x + 94, y, f"{w:.1f}", 34, anchor="lm")
        x += 190
    text(2230, y, "frames snake from top left", 34, anchor="lm")
    text(W / 2, 980, f"{pairing} · seed {a.seed} · edges with valid observations after BA "
         "(60-evaluation budget)", 34, "#56627A")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(a.output, optimize=True)
    print("wrote", a.output)


if __name__ == "__main__":
    main()
