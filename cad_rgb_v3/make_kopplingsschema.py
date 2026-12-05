#!/usr/bin/env python3
"""Kopplingsschema för den lysande pennan, RGB-version (svenska etiketter)."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle

OUT = (Path(__file__).resolve().parents[1] / "kopplingsschema.png")

SANS = (Path(__file__).resolve().parents[1] / "_fonts")
MONO = Path("/usr/share/fonts/truetype/sand-box/google/IBM Plex Mono")
NOTO_VAR = Path("/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-VariableFont_wdth,wght.ttf")
NOTO_ITA = Path("/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-Italic-VariableFont_wdth,wght.ttf")


def ensure_fonts():
    """Instantiate static Noto Sans weights if they are not already on disk."""
    needed = {
        "NotoSans-Regular.ttf": (NOTO_VAR, 400),
        "NotoSans-Medium.ttf": (NOTO_VAR, 500),
        "NotoSans-SemiBold.ttf": (NOTO_VAR, 600),
        "NotoSans-Bold.ttf": (NOTO_VAR, 700),
        "NotoSans-Italic.ttf": (NOTO_ITA, 400),
    }
    if all((SANS / name).exists() for name in needed):
        return
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    SANS.mkdir(parents=True, exist_ok=True)
    for name, (src, weight) in needed.items():
        dest = SANS / name
        if dest.exists():
            continue
        font = TTFont(str(src))
        instantiateVariableFont(font, {"wght": weight, "wdth": 100}, inplace=True)
        font.save(str(dest))


def _fp(folder, name, size):
    return FontProperties(fname=str(folder / name), size=size)


def F_REG(s):
    return _fp(SANS, "NotoSans-Regular.ttf", s)


def F_MED(s):
    return _fp(SANS, "NotoSans-Medium.ttf", s)


def F_SEM(s):
    return _fp(SANS, "NotoSans-SemiBold.ttf", s)


def F_BLD(s):
    return _fp(SANS, "NotoSans-Bold.ttf", s)


def F_ITA(s):
    return _fp(SANS, "NotoSans-Italic.ttf", s)


def M_REG(s):
    return _fp(MONO, "IBMPlexMono-Regular.ttf", s)


def M_MED(s):
    return _fp(MONO, "IBMPlexMono-Medium.ttf", s)


def M_BLD(s):
    return _fp(MONO, "IBMPlexMono-Bold.ttf", s)


BG = "#F6F1E8"
INK = "#1C1917"
INK_SOFT = "#57534E"
PAPER = "#FFFCF7"
INNER = "#FFFDF8"
INNER_EDGE = "#C4B8A4"
YELLOW = "#E8B931"
RED_FERRULE = "#9F1239"

C_5V = "#BE123C"
C_GND = "#1C1917"
C_3V3 = "#D97706"
C_DIN = "#15803D"
C_CLK = "#1D4ED8"
C_DT = "#7C3AED"
C_SW = "#0F766E"


def rounded(ax, x, y, w, h, r=0.10, fc=PAPER, ec=INK, lw=1.0, z=2, ls="-"):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=z,
        mutation_aspect=1,
        clip_on=False,
    )
    ax.add_patch(p)
    return p


def text(ax, x, y, s, font, color=INK, ha="left", va="center", z=8, rot=0):
    return ax.text(
        x, y, s,
        fontproperties=font,
        color=color,
        ha=ha,
        va=va,
        zorder=z,
        rotation=rot,
        clip_on=False,
    )


def wire(ax, pts, color, lw=2.15, z=5):
    xs, ys = zip(*pts)
    ax.plot(
        xs, ys,
        color=color,
        linewidth=lw,
        solid_capstyle="round",
        solid_joinstyle="round",
        zorder=z,
        clip_on=False,
    )


def halo_dot(ax, x, y, color, r=0.055, z=7):
    ax.add_patch(Circle((x, y), r + 0.024, facecolor=PAPER, edgecolor="none", zorder=z - 0.2, clip_on=False))
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor=color, zorder=z, lw=0, clip_on=False))


def arrow_line(ax, x0, y0, x1, y1, color=INK, lw=1.2):
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops=dict(
            arrowstyle="-|>",
            color=color,
            lw=lw,
            mutation_scale=11,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=6,
        clip_on=False,
    )


def euro_plug(ax, cx, cy, s=0.20):
    ax.add_patch(Circle((cx, cy), s, fc="#F5F5F4", ec=INK, lw=1.0, zorder=6, clip_on=False))
    ax.add_patch(Circle((cx - 0.07, cy), 0.028, fc=INK, ec="none", zorder=7, clip_on=False))
    ax.add_patch(Circle((cx + 0.07, cy), 0.028, fc=INK, ec="none", zorder=7, clip_on=False))


def usb_c(ax, cx, cy, w=0.62, h=0.16):
    rounded(ax, cx - w / 2, cy - h / 2, w, h, r=h / 2, fc="#E7E5E4", ec=INK, lw=0.9, z=6)
    rounded(
        ax,
        cx - w / 2 + 0.05,
        cy - h / 2 + 0.035,
        w - 0.10,
        h - 0.07,
        r=(h - 0.07) / 2,
        fc="#292524",
        ec="none",
        lw=0,
        z=7,
    )


def electrolytic(ax, cx, cy, scale=1.0):
    """Vertical electrolytic, + at top, − at bottom. Returns (plus_xy, minus_xy)."""
    y1 = cy + 0.20 * scale
    y2 = cy - 0.08 * scale
    hw = 0.18 * scale
    ax.plot([cx - hw, cx + hw], [y1, y1], color=INK, lw=1.9, zorder=8, solid_capstyle="butt")
    ax.add_patch(
        Arc((cx, y2 + 0.10 * scale), 2 * hw + 0.03, 0.24 * scale, theta1=200, theta2=340, lw=1.9, color=INK, zorder=8)
    )
    plus = (cx, y1 + 0.28 * scale)
    minus = (cx, y2 - 0.18 * scale)
    ax.plot([cx, cx], [y1, plus[1]], color=C_5V, lw=1.7, zorder=7, solid_capstyle="butt")
    ax.plot([cx, cx], [y2, minus[1]], color=C_GND, lw=1.7, zorder=7, solid_capstyle="butt")
    text(ax, cx - 0.30 * scale, y1, "+", F_BLD(9.5), color=C_5V, ha="center", va="center", z=9)
    text(ax, cx - 0.30 * scale, y2 - 0.02, "−", F_BLD(9.5), color=C_GND, ha="center", va="center", z=9)
    return plus, minus


def ceramic(ax, cx, cy, scale=1.0, horizontal=False):
    """Two-plate ceramic capacitor, no polarity. Center at cx, cy. Vertical default."""
    if horizontal:
        ax.plot([cx - 0.07 * scale, cx - 0.07 * scale], [cy - 0.16 * scale, cy + 0.16 * scale], color=INK, lw=1.8, zorder=8)
        ax.plot([cx + 0.07 * scale, cx + 0.07 * scale], [cy - 0.16 * scale, cy + 0.16 * scale], color=INK, lw=1.8, zorder=8)
        left = (cx - 0.22 * scale, cy)
        right = (cx + 0.22 * scale, cy)
        ax.plot([left[0], cx - 0.07 * scale], [cy, cy], color=INK, lw=1.4, zorder=7)
        ax.plot([cx + 0.07 * scale, right[0]], [cy, cy], color=INK, lw=1.4, zorder=7)
        return left, right
    ax.plot([cx - 0.16 * scale, cx + 0.16 * scale], [cy + 0.07 * scale, cy + 0.07 * scale], color=INK, lw=1.8, zorder=8)
    ax.plot([cx - 0.16 * scale, cx + 0.16 * scale], [cy - 0.07 * scale, cy - 0.07 * scale], color=INK, lw=1.8, zorder=8)
    plus = (cx, cy + 0.22 * scale)  # just "top" lead, no polarity
    minus = (cx, cy - 0.22 * scale)
    ax.plot([cx, cx], [cy + 0.07 * scale, plus[1]], color=INK, lw=1.4, zorder=7)
    ax.plot([cx, cx], [cy - 0.07 * scale, minus[1]], color=INK, lw=1.4, zorder=7)
    return plus, minus


def draw_pinout(ax, x, y, w, h):
    rounded(ax, x, y, w, h, r=0.10, fc="#F4F1EA", ec="#A8A29E", lw=0.9, z=5)
    bw, bh = w - 0.22, h - 0.52
    bx, by = x + 0.11, y + 0.12
    rounded(ax, bx, by, bw, bh, r=0.08, fc="#18181B", ec="#0C0A09", lw=0.8, z=6)
    ax.add_patch(
        Rectangle((bx + bw * 0.25, by + 0.02), bw * 0.50, 0.07, fc="#292524", lw=0, zorder=6.2, clip_on=False)
    )
    usb_c(ax, bx + bw / 2, by + bh - 0.10)
    text(ax, bx + bw / 2, by + bh - 0.26, "USB-C", M_MED(5.3), color="#A8A29E", ha="center", va="center", z=8)

    used = {5, 6, 7, 10, "5V", "GND", "3V3"}
    left = [5, 6, 7, 8, 9, 10, 20, 21]
    right = ["5V", "GND", "3V3", 4, 3, 2, 1, 0]
    gap_top, gap_bot = 0.42, 0.15
    n = 8
    span = bh - gap_top - gap_bot
    for i, (lp, rp) in enumerate(zip(left, right)):
        py = by + bh - gap_top - (i + 0.5) * (span / n)
        lc = {5: C_CLK, 6: C_DT, 7: C_SW, 10: C_DIN}.get(lp, "#57534E")
        if lp not in used:
            lc = "#57534E"
        rc = {"5V": C_5V, "GND": "#E7E5E4", "3V3": C_3V3}.get(rp, "#57534E")
        if rp not in used:
            rc = "#57534E"
        ax.add_patch(Rectangle((bx - 0.015, py - 0.045), 0.09, 0.09, fc=lc, lw=0, zorder=7, clip_on=False))
        ax.add_patch(Rectangle((bx + bw - 0.07, py - 0.045), 0.09, 0.09, fc=rc, lw=0, zorder=7, clip_on=False))
        lcol = "#FAFAF9" if lp in used else "#78716C"
        rcol = "#FAFAF9" if rp in used else "#78716C"
        text(ax, bx + 0.14, py, str(lp), M_BLD(5.6), color=lcol, ha="left", va="center", z=8)
        text(ax, bx + bw - 0.14, py, str(rp), M_BLD(5.4), color=rcol, ha="right", va="center", z=8)

    text(
        ax,
        x + w / 2,
        y + h - 0.14,
        "Fysisk pinout  ·  USB-C uppåt",
        F_SEM(6.5),
        color=INK_SOFT,
        ha="center",
        va="center",
        z=8,
    )


def draw_led_ring(ax, cx, cy, r=0.72):
    ax.add_patch(Circle((cx, cy), r, fc="#1C1917", ec="#0C0A09", lw=1.0, zorder=6, clip_on=False))
    ax.add_patch(Circle((cx, cy), r - 0.13, fc="#292524", ec="#44403C", lw=0.6, zorder=6.2, clip_on=False))
    ax.add_patch(Circle((cx, cy), r * 0.38, fc="#F6F1E8", ec="#A8A29E", lw=0.8, zorder=7, clip_on=False))
    text(ax, cx, cy, "Ø15", M_BLD(6.2), color=INK_SOFT, ha="center", va="center", z=8)
    colors = ["#EF4444", "#F97316", "#EAB308", "#22C55E", "#14B8A6", "#3B82F6", "#8B5CF6", "#EC4899"]
    for i, col in enumerate(colors):
        ang = np.deg2rad(90 - i * 45)
        lx = cx + np.cos(ang) * (r - 0.22)
        ly = cy + np.sin(ang) * (r - 0.22)
        ax.add_patch(Circle((lx, ly), 0.10, fc=col, ec="#0C0A09", lw=0.4, zorder=8, clip_on=False))
        ax.add_patch(Circle((lx, ly), 0.035, fc="#FFF7ED", ec="none", lw=0, zorder=8.2, clip_on=False))


def draw_encoder_knob(ax, cx, cy, r=0.34):
    ax.add_patch(Circle((cx, cy), r, fc="#E7E5E4", ec=INK, lw=1.0, zorder=7, clip_on=False))
    ax.add_patch(Circle((cx, cy), r * 0.62, fc="#D6D3D1", ec="#A8A29E", lw=0.6, zorder=7.2, clip_on=False))
    ax.plot([cx, cx], [cy + 0.04, cy + r * 0.85], color=INK, lw=1.4, zorder=8, solid_capstyle="round")


def pad(ax, x, y, w, h, label, color, ha_text="left"):
    rounded(ax, x, y - h / 2, w, h, r=0.05, fc="#FAFAF9", ec=color, lw=1.05, z=5)
    tx = x + 0.10 if ha_text == "left" else x + w / 2
    text(ax, tx, y, label, M_BLD(7.1), color=color, ha=ha_text, va="center", z=8)


def draw():
    W, H = 18.0, 13.0
    fig = plt.figure(figsize=(W, H), dpi=170)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_axis_off()
    ax.set_aspect("equal")
    ax.set_facecolor(BG)

    # ---------- Header ----------
    text(ax, 0.42, 12.68, "Kopplingsschema", F_BLD(24), color=INK)
    text(ax, 0.44, 12.32, "Lysande penna  ·  RGB-version  ·  5 V", F_MED(11), color=INK_SOFT)

    ax.add_patch(Polygon([(8.72, 12.48), (8.72, 12.68), (8.56, 12.58)], fc="#1C1917", lw=0, zorder=3, closed=True, clip_on=False))
    ax.add_patch(Rectangle((8.72, 12.48), 0.90, 0.20, fc=YELLOW, ec="none", zorder=3, clip_on=False))
    ax.add_patch(Rectangle((9.62, 12.48), 0.18, 0.20, fc=RED_FERRULE, ec="none", zorder=3, clip_on=False))
    ax.add_patch(Rectangle((9.80, 12.50), 0.16, 0.16, fc="#F8FAFC", ec="none", zorder=3, clip_on=False))

    legend = [
        (C_5V, "5 V"),
        (C_3V3, "3,3 V"),
        (C_GND, "GND"),
        (C_DIN, "Data (DIN)"),
        (C_CLK, "CLK"),
        (C_DT, "DT"),
        (C_SW, "SW"),
    ]
    lx = 10.85
    for col, lab in legend:
        ax.plot([lx, lx + 0.28], [12.58, 12.58], color=col, lw=3.2, solid_capstyle="round", zorder=8, clip_on=False)
        text(ax, lx + 0.34, 12.58, lab, F_MED(7.5), color=INK, va="center")
        lx += 0.34 + len(lab) * 7.5 * 0.0080 + 0.30

    # ---------- External power ----------
    ey, eh = 11.00, 1.18
    ext = [
        (0.42, 2.15, "Vägguttag", "230 V AC"),
        (3.05, 3.15, "LEYF nätadapter", "5 V  2 A  ·  kontakt 5,5 × 2,1 mm"),
        (6.68, 3.40, "InLine DC-förlängning", "1 m  ·  5,5 × 2,1 mm  ·  till pennan"),
    ]
    for x, w, title, sub in ext:
        rounded(ax, x, ey, w, eh, r=0.12, fc=PAPER, ec="#A8A29E", lw=1.05, z=3)
        text(ax, x + 0.18, ey + eh - 0.36, title, F_SEM(10), va="center")
        text(ax, x + 0.18, ey + 0.36, sub, F_REG(7.5), color=INK_SOFT, va="center")
    euro_plug(ax, 2.22, ey + eh / 2 + 0.02, s=0.19)
    arrow_line(ax, 2.57, ey + eh / 2, 3.05, ey + eh / 2)
    arrow_line(ax, 6.20, ey + eh / 2, 6.68, ey + eh / 2)
    arrow_line(ax, 10.08, ey + eh / 2, 10.62, ey + eh / 2)

    tip_x, tip_y = 10.70, ey + 0.16
    ax.add_patch(Rectangle((tip_x + 1.05, tip_y + 0.18), 0.55, 0.70, fc=YELLOW, ec="#A16207", lw=0.6, zorder=4, clip_on=False))
    ax.add_patch(
        Polygon(
            [(tip_x + 0.02, tip_y + 0.53), (tip_x + 1.05, tip_y + 0.18), (tip_x + 1.05, tip_y + 0.88)],
            fc="#1C1917",
            ec="#0C0A09",
            lw=0.5,
            zorder=4,
            closed=True,
            clip_on=False,
        )
    )
    ax.plot([tip_x - 0.08, tip_x + 0.02], [tip_y + 0.53, tip_y + 0.53], color=C_5V, lw=2.4, zorder=5, solid_capstyle="round")
    text(ax, tip_x + 1.85, ey + eh / 2, "In genom stiftet", F_SEM(8.2), color=INK, ha="left", va="center")

    # ---------- Interior ----------
    ix, iy, iw, ih = 0.40, 4.22, 17.20, 6.62
    rounded(ax, ix, iy, iw, ih, r=0.14, fc=INNER, ec=INNER_EDGE, lw=1.35, z=1)
    ax.add_patch(
        FancyBboxPatch(
            (ix, iy + ih - 0.40),
            iw,
            0.40,
            boxstyle="round,pad=0,rounding_size=0.14",
            facecolor="#EFE7D8",
            edgecolor="none",
            zorder=2,
            clip_on=False,
        )
    )
    ax.add_patch(Rectangle((ix, iy + ih - 0.20), iw, 0.20, fc="#EFE7D8", ec="none", zorder=2.1, clip_on=False))
    text(ax, ix + 0.22, iy + ih - 0.20, "Inuti pennan", F_SEM(10.5), va="center", z=8)
    text(
        ax,
        ix + iw - 0.22,
        iy + ih - 0.20,
        "Kabeln kommer in genom stiftet  ·  elektroniken sitter mot suddet",
        F_REG(7.5),
        color=INK_SOFT,
        ha="right",
        va="center",
        z=8,
    )

    # Power rails just under the interior header, above component boxes
    Y5 = 10.28
    YG = 10.08
    RAIL_L = 0.70
    RAIL_R = 17.28

    # ---------- Solder / cable entry ----------
    sx, sy, sw, sh = 0.58, 7.58, 2.78, 2.28
    rounded(ax, sx, sy, sw, sh, r=0.10, fc=PAPER, ec="#A8A29E", lw=1.0, z=3)
    # Pads at the top so risers go straight up to the rails, not through the text.
    pad_cy = sy + sh - 0.32
    pad(ax, sx + 0.16, pad_cy, 1.10, 0.32, "5 V", C_5V, ha_text="center")
    pad(ax, sx + 1.40, pad_cy, 1.10, 0.32, "GND", C_GND, ha_text="center")
    text(ax, sx + 0.16, sy + sh - 0.74, "Kabelgenomföring", F_SEM(8.8), va="center")
    text(ax, sx + 0.16, sy + sh - 0.98, "I spetsen", F_REG(7.2), color=INK_SOFT, va="center")
    text(ax, sx + 0.16, sy + 0.68, "Kabeln löds direkt", F_MED(7.7), va="center")
    text(ax, sx + 0.16, sy + 0.44, "på 5 V och GND.", F_MED(7.7), va="center")

    rounded(ax, sx, sy - 1.22, sw, 1.08, r=0.10, fc="#F8FAFC", ec="#CBD5E1", lw=0.9, z=3, ls="--")
    text(ax, sx + 0.16, sy - 0.32, "Alternativ", F_SEM(7.8), color="#334155", va="center")
    text(ax, sx + 0.16, sy - 0.56, "DC-jack 5,5 × 2,1 mm", F_MED(7.3), color="#334155", va="center")
    text(ax, sx + 0.16, sy - 0.78, "inuti pennan, i stället", F_REG(7.1), color="#64748B", va="center")
    text(ax, sx + 0.16, sy - 0.98, "för att löda kabeln.", F_REG(7.1), color="#64748B", va="center")

    # ---------- ESP32 ----------
    ex, ey2, ew, eh2 = 3.54, 5.72, 5.88, 4.14
    rounded(ax, ex, ey2, ew, eh2, r=0.12, fc=PAPER, ec="#A8A29E", lw=1.1, z=3)
    ax.add_patch(Rectangle((ex, ey2 + eh2 - 0.08), ew, 0.08, fc="#18181B", lw=0, zorder=4, clip_on=False))
    text(ax, ex + 0.18, ey2 + eh2 - 0.28, "ESP32-C3 Super Mini", F_SEM(11), va="center")
    text(ax, ex + 0.18, ey2 + eh2 - 0.52, "Matas via stiften 5V och GND", F_REG(7.3), color=INK_SOFT, va="center")

    draw_pinout(ax, ex + 0.14, ey2 + 0.64, 2.20, 2.78)

    rounded(ax, ex + 0.14, ey2 + 0.12, ew - 0.28, 0.42, r=0.07, fc="#FEF3C7", ec="#D97706", lw=0.9, z=4)
    text(
        ax,
        ex + ew / 2,
        ey2 + 0.33,
        "Anslut inte USB samtidigt som extern 5 V.",
        F_SEM(6.9),
        color="#92400E",
        ha="center",
        va="center",
        z=8,
    )

    terms = [
        ("5V", C_5V, "5v"),
        ("GND", C_GND, "gnd"),
        ("GPIO10", C_DIN, "din"),
        ("3V3", C_3V3, "3v3"),
        ("GPIO5", C_CLK, "clk"),
        ("GPIO6", C_DT, "dt"),
        ("GPIO7", C_SW, "sw"),
    ]
    term_left = ex + 2.48
    term_right = ex + ew - 0.14
    t0 = ey2 + eh2 - 0.90
    tstep = 0.42
    term_y = {}
    for i, (name, col, key) in enumerate(terms):
        ty = t0 - i * tstep
        term_y[key] = ty
        rounded(ax, term_left, ty - 0.155, term_right - term_left, 0.31, r=0.05, fc="#FAFAF9", ec=col, lw=1.05, z=5)
        text(ax, term_left + 0.10, ty, name, M_BLD(7.3), color=col, va="center", z=8)

    ESP_OUT = term_right + 0.16  # first junction / bus x just outside the box
    for key, col in [("5v", C_5V), ("gnd", C_GND), ("din", C_DIN), ("3v3", C_3V3), ("clk", C_CLK), ("dt", C_DT), ("sw", C_SW)]:
        wire(ax, [(term_right, term_y[key]), (ESP_OUT, term_y[key])], col)
        halo_dot(ax, ESP_OUT, term_y[key], col)

    # 100 nF ceramic at the ESP 5V pin, just outside the box across 5V/GND.
    cap_esp_x = ESP_OUT + 0.22
    ctop, cbot = ceramic(ax, cap_esp_x, (term_y["5v"] + term_y["gnd"]) / 2, scale=1.05)
    wire(ax, [ctop, (cap_esp_x, term_y["5v"]), (ESP_OUT, term_y["5v"])], C_5V, lw=1.4, z=6)
    wire(ax, [cbot, (cap_esp_x, term_y["gnd"]), (ESP_OUT, term_y["gnd"])], C_GND, lw=1.4, z=6)
    text(
        ax,
        cap_esp_x + 0.22,
        (term_y["5v"] + term_y["gnd"]) / 2 + 0.09,
        "100 nF",
        F_BLD(6.3),
        color=INK,
        ha="left",
        va="center",
    )
    text(
        ax,
        cap_esp_x + 0.22,
        (term_y["5v"] + term_y["gnd"]) / 2 - 0.09,
        "vid 5V",
        F_REG(5.8),
        color=INK_SOFT,
        ha="left",
        va="center",
    )

    # ---------- LED ring + decoupling ----------
    rx, ry, rw, rh = 10.55, 7.55, 6.85, 2.51
    rounded(ax, rx, ry, rw, rh, r=0.12, fc=PAPER, ec="#A8A29E", lw=1.1, z=3)
    text(ax, rx + 0.16, ry + rh - 0.24, "CUQI WS2812B-ring, 8 LED", F_SEM(10), va="center")
    text(ax, rx + 0.16, ry + rh - 0.48, "Ytterdiameter 30 mm  ·  avkoppling vid ringen", F_REG(7.2), color=INK_SOFT, va="center")

    ring_cx, ring_cy = rx + rw - 1.02, ry + rh / 2 - 0.06
    draw_led_ring(ax, ring_cx, ring_cy, r=0.78)
    text(ax, ring_cx, ry + 0.16, "Hål för encoderaxeln", F_REG(6.3), color=INK_SOFT, ha="center")

    # Ring pads
    rpad_x = rx + 0.16
    rpad_w = 1.28
    ring_pads = [("5V", C_5V, "r5v"), ("GND", C_GND, "rgnd"), ("DIN", C_DIN, "rdin"), ("DOUT", "#78716C", "rdout")]
    rp0 = ry + rh - 0.84
    ring_y = {}
    for i, (name, col, key) in enumerate(ring_pads):
        py = rp0 - i * 0.40
        ring_y[key] = py
        fc = "#FAFAF9" if name != "DOUT" else "#F5F5F4"
        rounded(ax, rpad_x, py - 0.15, rpad_w, 0.30, r=0.05, fc=fc, ec=col, lw=1.0, z=5)
        text(ax, rpad_x + 0.12, py, name, M_BLD(7.1), color=col, va="center")
    text(ax, rpad_x + rpad_w + 0.08, ring_y["rdout"], "används inte", F_ITA(6.5), color="#78716C", va="center")

    # Decoupling cluster between pads and ring drawing
    cap_cluster_x = rx + 3.05
    text(ax, cap_cluster_x, ry + rh - 0.72, "Avkoppling", F_SEM(7.0), ha="center", va="center")
    # two electrolytics side by side
    e1_plus, e1_minus = electrolytic(ax, cap_cluster_x - 0.38, ry + 1.15, scale=0.95)
    e2_plus, e2_minus = electrolytic(ax, cap_cluster_x + 0.22, ry + 1.15, scale=0.95)
    # ceramic to the right of them
    cer_top, cer_bot = ceramic(ax, cap_cluster_x + 0.82, ry + 1.15, scale=1.2)
    # tie plus together and minus together
    y_plus_bus = max(e1_plus[1], e2_plus[1], cer_top[1]) + 0.06
    y_minus_bus = min(e1_minus[1], e2_minus[1], cer_bot[1]) - 0.06
    wire(ax, [(e1_plus[0], e1_plus[1]), (e1_plus[0], y_plus_bus)], C_5V, lw=1.5)
    wire(ax, [(e2_plus[0], e2_plus[1]), (e2_plus[0], y_plus_bus)], C_5V, lw=1.5)
    wire(ax, [(cer_top[0], cer_top[1]), (cer_top[0], y_plus_bus)], C_5V, lw=1.5)
    wire(ax, [(e1_plus[0], y_plus_bus), (cer_top[0], y_plus_bus)], C_5V, lw=1.5)
    wire(ax, [(e1_minus[0], e1_minus[1]), (e1_minus[0], y_minus_bus)], C_GND, lw=1.5)
    wire(ax, [(e2_minus[0], e2_minus[1]), (e2_minus[0], y_minus_bus)], C_GND, lw=1.5)
    wire(ax, [(cer_bot[0], cer_bot[1]), (cer_bot[0], y_minus_bus)], C_GND, lw=1.5)
    wire(ax, [(e1_minus[0], y_minus_bus), (cer_bot[0], y_minus_bus)], C_GND, lw=1.5)
    halo_dot(ax, e1_plus[0], y_plus_bus, C_5V, r=0.04)
    halo_dot(ax, e2_plus[0], y_plus_bus, C_5V, r=0.04)
    halo_dot(ax, cer_top[0], y_plus_bus, C_5V, r=0.04)
    halo_dot(ax, e1_minus[0], y_minus_bus, C_GND, r=0.04)
    halo_dot(ax, e2_minus[0], y_minus_bus, C_GND, r=0.04)
    halo_dot(ax, cer_bot[0], y_minus_bus, C_GND, r=0.04)

    text(ax, cap_cluster_x + 0.22, ry + 0.42, "2 × 100 µF 35 V", F_BLD(6.3), color=INK, ha="center")
    text(ax, cap_cluster_x + 0.22, ry + 0.26, "parallellt  +  100 nF", F_MED(6.1), color=INK, ha="center")
    text(ax, cap_cluster_x + 0.82, ry + 0.72, "100 nF", F_BLD(5.7), color=INK_SOFT, ha="center")

    # ---------- Encoder ----------
    encx, ency, encw, ench = 10.55, 4.42, 6.85, 2.93
    rounded(ax, encx, ency, encw, ench, r=0.12, fc=PAPER, ec="#A8A29E", lw=1.1, z=3)
    text(ax, encx + 0.16, ency + ench - 0.24, "EC11-encodermodul", F_SEM(10), va="center")
    text(ax, encx + 0.16, ency + ench - 0.48, "typ KY-040  ·  B0DH2HB9HD", F_REG(7.2), color=INK_SOFT, va="center")

    draw_encoder_knob(ax, encx + encw - 1.05, ency + ench / 2 + 0.08, r=0.38)
    text(ax, encx + encw - 1.05, ency + 0.42, "Sitter i suddet", F_REG(6.4), color=INK_SOFT, ha="center")
    text(ax, encx + encw - 1.05, ency + 0.24, "Vrid = färg", F_REG(6.3), color=INK_SOFT, ha="center")
    text(ax, encx + encw - 1.05, ency + 0.10, "Tryck = av/på", F_REG(6.3), color=INK_SOFT, ha="center")

    epad_x = encx + 0.16
    epad_w = 0.70
    enc_pads = [
        ("+", "3,3 V  (inte 5 V)", C_3V3, "eplus"),
        ("GND", "", C_GND, "egnd"),
        ("CLK", "Kvadratur A", C_CLK, "eclk"),
        ("DT", "Kvadratur B", C_DT, "edt"),
        ("SW", "Tryckknapp  ·  INPUT_PULLUP", C_SW, "esw"),
    ]
    ep0 = ency + ench - 0.82
    enc_y = {}
    for i, (name, desc, col, key) in enumerate(enc_pads):
        py = ep0 - i * 0.38
        enc_y[key] = py
        rounded(ax, epad_x, py - 0.14, epad_w, 0.28, r=0.05, fc="#FAFAF9", ec=col, lw=1.0, z=5)
        text(ax, epad_x + epad_w / 2, py, name, M_BLD(7.0), color=col, ha="center", va="center")
        text(ax, epad_x + epad_w + 0.10, py, desc, F_REG(6.6), color=INK_SOFT, va="center")

    # ---------- Current callout under ESP ----------
    rounded(ax, ex, iy + 0.14, ew, 1.12, r=0.10, fc="#FFF7ED", ec="#FDBA74", lw=0.9, z=3)
    text(ax, ex + 0.16, iy + 1.04, "Strömförbrukning", F_SEM(8.2), color="#9A3412", va="center")
    text(ax, ex + 0.16, iy + 0.78, "Ca 0,6 A max vid helvitt ljus", F_MED(7.4), color=INK, va="center")
    text(ax, ex + 0.16, iy + 0.56, "(8 LED + ESP32). LEYF-adaptern", F_REG(7.2), color=INK_SOFT, va="center")
    text(ax, ex + 0.16, iy + 0.36, "ger 2 A, så marginalen är god.", F_REG(7.2), color=INK_SOFT, va="center")

    # =========================================================
    # Wires — power rails along the top, drops down to devices
    # =========================================================

    # Risers from solder pads up to the rails (inside / at right of solder box)
    s5x = sx + 0.16 + 0.55  # center of 5V pad
    sgx = sx + 1.40 + 0.55  # center of GND pad
    pad_top = (sy + sh - 0.32) + 0.16
    wire(ax, [(s5x, pad_top), (s5x, Y5), (RAIL_L, Y5)], C_5V, lw=2.2)
    wire(ax, [(sgx, pad_top), (sgx, YG)], C_GND, lw=2.2)
    # 5V and GND rails across
    wire(ax, [(RAIL_L, Y5), (RAIL_R, Y5)], C_5V, lw=2.3)
    wire(ax, [(s5x, YG) if False else (RAIL_L, YG), (RAIL_R, YG)], C_GND, lw=2.3)
    # GND also needs left end; connect from sgx
    wire(ax, [(RAIL_L, YG), (sgx, YG)], C_GND, lw=2.2)
    halo_dot(ax, s5x, Y5, C_5V)
    halo_dot(ax, sgx, YG, C_GND)

    # Drops from rails to ESP 5V / GND (vertical at ESP_OUT)
    wire(ax, [(ESP_OUT, Y5), (ESP_OUT, term_y["5v"])], C_5V, lw=2.2)
    wire(ax, [(ESP_OUT, YG), (ESP_OUT, term_y["gnd"])], C_GND, lw=2.2)
    halo_dot(ax, ESP_OUT, Y5, C_5V)
    halo_dot(ax, ESP_OUT, YG, C_GND)

    # Drops to ring decoupling / pads
    # Use a vertical at the left of the ring box (rx), then into pads and cap cluster
    drop_r = rx - 0.14  # 10.41, in the channel between ESP bus and ring box
    # 5V: rail down to ring 5V pad y, then into pad left edge; also to cap plus bus
    wire(ax, [(drop_r, Y5), (drop_r, ring_y["r5v"]), (rpad_x, ring_y["r5v"])], C_5V, lw=2.2)
    halo_dot(ax, drop_r, Y5, C_5V)
    halo_dot(ax, rpad_x, ring_y["r5v"], C_5V)
    # from this 5V run, feed the cap plus bus (y_plus_bus is inside the ring box)
    # Horizontal from a point on the 5V pad row to the plus bus, or drop from pad
    # Connect rpad right? Pads are on the left; cap cluster is to the right of pads.
    # From (rpad_x + rpad_w, ring_y["r5v"]) right and up/down to (mid of plus bus)
    wire(
        ax,
        [(rpad_x + rpad_w, ring_y["r5v"]), (e1_plus[0], ring_y["r5v"]), (e1_plus[0], y_plus_bus)],
        C_5V,
        lw=1.7,
    )
    halo_dot(ax, e1_plus[0], ring_y["r5v"], C_5V)
    halo_dot(ax, e1_plus[0], y_plus_bus, C_5V)

    # GND: rail down to ring GND, into pad, and to cap minus bus; also continue down to encoder
    wire(ax, [(drop_r, YG), (drop_r, ring_y["rgnd"]), (rpad_x, ring_y["rgnd"])], C_GND, lw=2.2)
    halo_dot(ax, drop_r, YG, C_GND)
    halo_dot(ax, rpad_x, ring_y["rgnd"], C_GND)
    wire(
        ax,
        [(rpad_x + rpad_w, ring_y["rgnd"]), (e1_minus[0], ring_y["rgnd"]), (e1_minus[0], y_minus_bus)],
        C_GND,
        lw=1.7,
    )
    halo_dot(ax, e1_minus[0], ring_y["rgnd"], C_GND)

    # Encoder GND: continue vertical drop_r down to encoder GND, then right into pad
    # Must not collide with DIN / 3V3 / CLK / DT / SW horizontals that also use the channel.
    # Those horizontals go from ESP_OUT to epad_x (10.71). If drop_r is 10.41, they cross drop_r!
    # Signal wires should end at epad_x but will cross drop_r (10.41) if they run horizontally
    # at their y, because encoder y's are below the ring box, and drop_r going down to enc GND
    # will cross 3V3, CLK, DT, SW.
    #
    # Fix: run encoder GND down the FAR RIGHT, or along the inside-right of the encoder box,
    # or run it along the bottom.
    #
    # Best: from ring GND pad / drop, go RIGHT under the ring (or along GND rail already),
    # down the right margin (x = 17.20) to encoder GND y, left to the pad.
    # Right margin: boxes go to rx+rw = 17.40, interior to 17.60. Only 0.20" — a wire can
    # run at 17.48, just outside the rounded boxes? Might clip the border.
    #
    # Alternative: drop GND at x = 17.10 INSIDE the right side of both boxes (to the right
    # of the ring drawing and encoder knob). Ring drawing is at rx+rw-1.02 = 16.38, r=0.78
    # so it extends to 17.16. Tight.
    #
    # Alternative 2: from drop_r at ring GND y, we do NOT continue drop_r down. Instead
    # from encoder GND pad, go LEFT to ESP_OUT (horizontal at enc GND y) then... ESP GND
    # is much higher. A dedicated horizontal from ESP_OUT at term_y[gnd] can't reach
    # encoder without a vertical that crosses signals if placed in the channel.
    #
    # Alternative 3: run all signal wires (3V3, CLK, DT, SW) and encoder GND from ESP_OUT
    # horizontally, then vertical stubs only at x just left of epad_x (x = epad_x - 0.10 = 10.61).
    # The DIN wire goes to the ring (higher), not down. The drop_r vertical for 5V/GND to the
    # RING only goes down to ring GND y (about 8.3), NOT further down into the encoder zone.
    # Encoder GND comes from ESP_OUT: go down from term_y[gnd] along ESP_OUT (the bus),
    # then right at enc_y[egnd]. ESP_OUT vertical from YG down through all the terminal
    # heights already exists for 5V and GND drops (ESP_OUT from Y5 to term_y 5v, and
    # ESP_OUT from YG to term_y gnd). Extending ESP_OUT down to enc_y[egnd] would
    # cross DIN, 3V3, CLK, DT, SW at ESP_OUT — those already have dots at ESP_OUT.
    # A vertical GND bus at ESP_OUT crossing signal exits is a bit ugly (4 crossings
    # with dots) but electrically OK if we don't put junction dots at the crossings.
    # It's visually messy.
    #
    # Alternative 4 (cleanest visually): run a GND trace along the LEFT/BOTTOM interior
    # and up into the encoder from below. Interior bottom iy=4.22, encoder box at 4.42.
    # 0.20" gap under the encoder. A wire at y=4.32 from ESP area to encoder, then up
    # into GND pad — very tight.
    #
    # Alternative 5: move drop for encoder GND to x = encx + encw - 0.20 = 17.20,
    # to the right of the knob (knob at 16.35, r=0.38, extends to 16.73). Room at 17.15-17.35
    # inside the box. From GND rail (which goes to RAIL_R=17.28) drop at 17.28 down
    # through the right side of ring box (watch the ring at 17.16) and encoder box to
    # enc GND, then left. Ring extends to 16.38+0.78=17.16. Drop at 17.32 might overlap
    # the ring slightly or the box edge.
    #
    # I'll drop at x=17.22, shrink ring slightly if needed after visual check.
    # For now: from (RAIL_R, YG) down to (RAIL_R, enc_y[egnd]) then left to epad_x.
    # The horizontal at enc GND y, from 17.22 to 10.71, stays inside the encoder box
    # along its GND row — that's intended, a trace to the pad. Good.
    # Must keep this horizontal from crossing the knob: knob cy = ency+ench/2+0.08=6.00,
    # enc GND y = ep0 - 0.38. ep0 = ency+ench-0.82 = 6.53, egnd = 6.15.
    # Knob cy=6.00, r=0.38, so y from 5.62 to 6.38 — OVERLAPS enc GND y=6.15!
    # Need to route the far-right drop only, and the horizontal to the pad should stay
    # left of the knob, which it does if we only go from pad to a drop that's to the
    # RIGHT of the knob — the horizontal would go THROUGH the knob.
    #
    # So route: rail drop at 17.22 down to below the knob, then left under the knob,
    # then up to the GND pad? Complicated.
    #
    # Simplest clean path: encoder GND pad connects LEFTWARD out of the encoder box
    # at enc_y[egnd], to x = drop_r (10.41), but then we need a vertical in the channel.
    # If I route 3V3, CLK, DT, SW with a dogleg that stays to the LEFT of drop_r
    # until they're at their target y, then go right — no, they need to go right to
    # the encoder, so they must cross any vertical in the channel.
    #
    # UNLESS the vertical is only at the far right, and signal wires enter pads from
    # the left and stop at epad_x, never going far right.
    #
    # For encoder GND: come from the RING GND by going right across the BOTTOM of the
    # ring box (y just above ry=7.55, e.g. 7.62) from the cap minus / ring GND, to x=17.22,
    # then DOWN in the right margin of the encoder box, dogleg LEFT below the knob
    # at a y that misses the knob, then to the GND pad.
    #
    # Knob is on the right. GND pad is on the left. Horizontal from pad to the right
    # only needs to go a short way if the vertical is immediately to the right of the
    # pads, at x ≈ 12.0, in the description-text area (not through the knob).
    #
    # Vertical at x=12.55 (after pad+description, before knob). Knob at 16.35.
    # From where does this vertical get GND?
    # From the cap minus bus or ring GND, going down from the ring box into the encoder
    # box at x=12.55. The ring box bottom is 7.55, encoder top is 7.35? ency+ench=7.35,
    # WAIT: ency=4.42, ench=2.93, top=7.35, ring ry=7.55. There's a 0.20" GAB between them.
    # A vertical in the gap-crossing at x=12.55 works: from y_minus_bus or ring_y[rgnd]
    # down through the gap to enc_y[egnd], then left to the pad.
    # Does this vertical hit anything in the ring box? At x=12.55: pads end at 0.16+1.28=11.99,
    # cap cluster around 13.60 (rx+3.05=13.60). 12.55 is between pads and caps — might
    # cross the "Avkoppling" label or cap wires?
    # cap_cluster_x = 13.60, e1 at 13.22. The plus/minus buses span e1 to ceramic (14.42).
    # 12.55 is left of e1 (13.22). The hookup from ring pads to cap is at e1_plus[0]=13.22.
    # 12.55 might be in empty space between pad right (11.99) and e1 (13.22). Good.
    #
    # Vertical at x=12.40 from ring GND down to enc GND, then left to pad (epad_x=10.71).
    # The leftward wire at enc_y[egnd] is inside the encoder box along the GND row,
    # passing behind/through the "+" pad row? No, it's at GND y, only through the GND
    # row which is correct. But it goes from 12.40 to 10.71, and 10.71 is the pad left
    # edge — the wire arrives from the right into the pad? Pads are usually entered
    # from the left in my layout (wires come from ESP on the left).
    #
    # If GND comes from above (from the ring), entering the pad from the RIGHT is OK
    # (short stub on the right of the GND pad). The pad is only 0.70 wide; a stub
    # from the right of the pad (epad_x+epad_w=11.41) to x=12.40, and vertical 12.40.
    #
    # This vertical at 12.40 from ring_y[rgnd] down: in the ring box, from ~8.3 down to
    # 7.55 (box bottom) — is there content? DOUT is the lowest pad. ring pads start
    # rp0 = ry+rh-0.84 = 9.22, 4 pads * 0.40 → lowest DOUT at 8.02. Gap 7.55-8.02.
    # Vertical at 12.40 doesn't hit pads (pads at x 10.71-11.99). Good.

    GND_DROP = 12.40
    wire(ax, [(GND_DROP, ring_y["rgnd"]), (GND_DROP, enc_y["egnd"]), (epad_x + epad_w, enc_y["egnd"])], C_GND, lw=2.0)
    halo_dot(ax, GND_DROP, ring_y["rgnd"], C_GND)
    halo_dot(ax, GND_DROP, enc_y["egnd"], C_GND)
    halo_dot(ax, epad_x + epad_w, enc_y["egnd"], C_GND)

    # ---------- Signal wires ----------
    # DIN: ESP GPIO4 → 330 Ω in the channel → ring DIN
    # Place resistor centered in the channel at y=term_y[din] / ring_y[rdin]
    # These two y's may differ. Dogleg: horizontal from ESP_OUT at term_y[din],
    # through resistor, then to drop or to ring DIN y, into pad.

    res_cx = (ESP_OUT + rx) / 2  # mid channel
    res_w, res_h = 0.78, 0.30
    # If din y and ring din y differ, put resistor on a horizontal at term_y[din],
    # then dogleg to ring DIN.
    res_y = term_y["din"]
    # gap in the wire for the resistor body
    res_l = res_cx - res_w / 2
    res_r = res_cx + res_w / 2
    wire(ax, [(ESP_OUT, term_y["din"]), (res_l, res_y)], C_DIN, lw=2.15)
    rounded(ax, res_l, res_y - res_h / 2, res_w, res_h, r=0.05, fc="#ECFDF3", ec=C_DIN, lw=1.35, z=8)
    text(ax, res_cx, res_y, "330 Ω", F_BLD(7.3), color=C_DIN, ha="center", va="center", z=9)
    # after resistor, to ring DIN
    wire(ax, [(res_r, res_y), (drop_r, res_y), (drop_r, ring_y["rdin"]), (rpad_x, ring_y["rdin"])], C_DIN, lw=2.15)
    halo_dot(ax, rpad_x, ring_y["rdin"], C_DIN)
    text(ax, res_cx, res_y - 0.26, "har du redan", F_ITA(6.2), color=INK_SOFT, ha="center")

    # 3V3, CLK, DT, SW: horizontal from ESP_OUT at their terminal y, dogleg to
    # encoder pad y, enter from the left (epad_x).
    # Keep x of the vertical dogleg at ESP_OUT + a little, or at a shared "sig bus"
    # just left of the encoder box: x = rx - 0.14 = drop_r. These WILL be horizontal
    # at encoder y's from drop_r to epad_x. The GND vertical at GND_DROP=12.40 is
    # to the RIGHT of the pads, so signal wires entering from the left at epad_x
    # (10.71) do not cross GND_DROP. Perfect.
    #
    # Vertical doglegs: if term y != enc y, go from ESP_OUT along term y to drop_r,
    # then down/up to enc y, then into the pad. drop_r vertical in the channel
    # will have 3V3, CLK, DT, SW all using drop_r at different y — that's a shared
    # vertical x, but different colors! Can't share one vertical for four colors.
    # Each needs its own x, or each doglegs independently at different x, or
    # we align terminal y with encoder y so wires are straight horizontals.
    #
    # BEST: choose term_y and enc_y so GPIO5/6/7/3V3 line up with encoder CLK/DT/SW/+.
    # Encoder pads: + , GND, CLK, DT, SW  (5 pads)
    # ESP: 5V, GND, GPIO4, 3V3, GPIO5, GPIO6, GPIO7
    #
    # We want:
    #   3V3  ↔ encoder +
    #   GPIO5 ↔ CLK
    #   GPIO6 ↔ DT
    #   GPIO7 ↔ SW
    # Encoder GND is handled separately.
    #
    # If I put encoder pads in order: +, CLK, DT, SW (GND still second but its
    # wire comes from the right), the signal wires can be straight if the y's match.
    #
    # Current ESP y (t0 = ey2+eh2-0.90 = 8.96, step 0.42):
    #   5V 8.96, GND 8.54, GPIO4 8.12, 3V3 7.70, GPIO5 7.28, GPIO6 6.86, GPIO7 6.44
    #
    # Encoder (ep0 = 6.53, step 0.38):
    #   + 6.53, GND 6.15, CLK 5.77, DT 5.39, SW 5.01
    #
    # These don't line up, and 3V3 at 7.70 is in the RING box zone (ry=7.55-10.06)!
    # A horizontal 3V3 at 7.70 would go through the ring box.
    # GPIO5 at 7.28 is just below the ring box (7.55) — in the 0.20" gap. Tight.
    # GPIO6/7 at 6.86/6.44 are in the encoder box (4.42-7.35).
    #
    # So I must dogleg the encoder signals DOWN in the channel (x between ESP_OUT
    # and rx), then right into the encoder. The channel is ESP_OUT≈9.44 to rx=10.55
    # (1.11"). Four verticals need packing: 3V3, CLK, DT, SW at x = 9.55, 9.75, 9.95, 10.15
    # then right at their encoder y into the pads. The 330Ω and DIN also live here.
    # DIN is at ~8.12, going to the ring, so it occupies the upper channel.
    # Encoder signals occupy the lower channel. Good separation if 3V3 doglegs down
    # before entering the ring y-range... 3V3 starts at 7.70 which is already in the
    # ring box y. A horizontal from ESP_OUT at 7.70 going right would hit the ring
    # box (starts x=10.55, y=7.55-10.06). So 3V3 must dogleg DOWN immediately,
    # still in the ESP-adjacent channel, to the encoder + y (6.53), then right.
    #
    # At y=6.53, a horizontal from ~9.50 to 10.71 stays below the ring (7.55) and
    # enters the encoder box (top 7.35) — 6.53 is inside the encoder box. The wire
    # enters from the left. Good.
    #
    # Route each encoder signal:
    #   (ESP_OUT, term_y) → (vx, term_y) → (vx, enc_y) → (epad_x, enc_y)
    # with unique vx for each, packed in the channel, all vx < rx (10.55).
    # ESP_OUT is about 3.54+5.88-0.14+0.16 = 9.44
    # Channel 9.44-10.55. Resistor is at mid 9.98 at y=din (~8.12). Verticals
    # below y=7.4 won't hit the resistor.
    # 3V3 term y is 7.70 — horizontal stub from 9.44 to vx, then down.
    # Keep vx close to ESP_OUT so the short horizontal at 7.70 doesn't reach the ring.
    # All four can share nearly the same pattern with vx = 9.58, 9.72, 9.86, 10.00.

    vxs = {
        "3v3": 9.58,
        "clk": 9.74,
        "dt": 9.90,
        "sw": 10.06,
    }
    pairs = [
        ("3v3", "eplus", C_3V3),
        ("clk", "eclk", C_CLK),
        ("dt", "edt", C_DT),
        ("sw", "esw", C_SW),
    ]
    for src, dst, col in pairs:
        vx = vxs[src]
        wire(ax, [(ESP_OUT, term_y[src]), (vx, term_y[src]), (vx, enc_y[dst]), (epad_x, enc_y[dst])], col, lw=2.05)
        halo_dot(ax, vx, term_y[src], col, r=0.045)
        halo_dot(ax, vx, enc_y[dst], col, r=0.045)
        halo_dot(ax, epad_x, enc_y[dst], col)

    # ---------- Bottom: pin table + notes ----------
    tx, ty, tw, th = 0.40, 0.28, 10.35, 3.78
    rounded(ax, tx, ty, tw, th, r=0.12, fc=PAPER, ec="#A8A29E", lw=1.0, z=2)
    text(ax, tx + 0.20, ty + th - 0.28, "Pinntabell", F_SEM(12), va="center")

    cols_x = [tx + 0.20, tx + 2.35, tx + 4.55, tx + 7.15]
    headers = ["Funktion", "ESP32-C3", "Ansluts till", "Anmärkning"]
    # header band
    ax.add_patch(Rectangle((tx + 0.12, ty + th - 0.72), tw - 0.24, 0.28, fc="#EFE7D8", ec="none", zorder=3, clip_on=False))
    for cx, h in zip(cols_x, headers):
        text(ax, cx, ty + th - 0.58, h, F_SEM(7.4), color=INK, va="center")

    rows = [
        ("5 V-matning", "5V", "Adapter + ring 5V", "100 nF vid 5V-stiftet"),
        ("Jord", "GND", "Alla enheter", "Gemensam jord"),
        ("Encoder-matning", "3V3", "Encoder +", "Inte 5 V — 3,3 V-logik"),
        ("LED-data", "GPIO10", "Ring DIN via 330 Ω", "Motståndet har du redan"),
        ("Encoder CLK", "GPIO5", "Encoder CLK", "Kvadratur A"),
        ("Encoder DT", "GPIO6", "Encoder DT", "Kvadratur B"),
        ("Encoder knapp", "GPIO7", "Encoder SW", "INPUT_PULLUP i koden"),
        ("Avkoppling, ring", "—", "2 × 100 µF 35 V + 100 nF", "Parallellt över 5 V/GND"),
    ]
    row_h = 0.32
    row0 = ty + th - 0.90
    for i, row in enumerate(rows):
        py = row0 - i * row_h
        if i % 2 == 0:
            ax.add_patch(Rectangle((tx + 0.12, py - 0.14), tw - 0.24, row_h, fc="#F5F0E6", ec="none", zorder=3, clip_on=False))
        fonts = (F_MED(7.2), M_BLD(7.0), F_REG(7.0), F_REG(7.0))
        colors = (INK, INK, INK, INK_SOFT)
        for cx, val, font, col in zip(cols_x, row, fonts, colors):
            text(ax, cx, py, val, font, color=col, va="center")

    # Notes
    nx, ny, nw, nh = 10.90, 0.28, 6.70, 3.78
    rounded(ax, nx, ny, nw, nh, r=0.12, fc=PAPER, ec="#A8A29E", lw=1.0, z=2)
    text(ax, nx + 0.20, ny + nh - 0.28, "Att tänka på", F_SEM(12), va="center")

    notes = [
        [
            "ESP32-C3-pinnarna tål inte 5 V. Mata encodern från 3V3,",
            "så att pull-up-motstånden ger 3,3 V-logik.",
        ],
        [
            "Anslut inte USB-C samtidigt som den externa 5 V-matningen.",
            "5V-stiftet sitter på samma skena som USB.",
        ],
        [
            "Undvik GPIO2, GPIO8 och GPIO9 (strapping) samt GPIO18/19",
            "(USB). GPIO8 har den inbyggda lysdioden, GPIO9 är BOOT.",
        ],
        [
            "Vid ringen: 2 × 100 µF 35 V i parallell + 100 nF keramisk",
            "över 5 V/GND. Ytterligare 100 nF vid ESP32:ans 5V-stift.",
            "Elektrolyt: + mot 5 V, − mot GND.",
        ],
        [
            "SW saknar oftast pull-up på kortet — använd INPUT_PULLUP",
            "i koden. CLK och DT har oftast 10 kΩ på modulen.",
        ],
        [
            "DIN går till GPIO10 (samma val som i CAD-filen).",
            "DOUT lämnas oansluten. Kontrollera silkscreen på din",
            "Super Mini; kloner kan variera något.",
        ],
    ]
    y = ny + nh - 0.52
    for i, lines in enumerate(notes, 1):
        text(ax, nx + 0.18, y, f"{i}.", F_SEM(7.1), color="#B45309", va="top")
        for j, line in enumerate(lines):
            text(ax, nx + 0.40, y - j * 0.185, line, F_REG(7.0), color=INK, va="top")
        y -= 0.185 * len(lines) + 0.12

    # Footer
    text(
        ax,
        W / 2,
        0.12,
        "Lysande penna  ·  RGB  ·  kopplingsschema",
        F_REG(6.4),
        color="#A8A29E",
        ha="center",
        va="center",
    )

    fig.savefig(OUT, dpi=170, facecolor=BG, edgecolor="none", pad_inches=0)
    print(f"Wrote {OUT}")
    return fig


if __name__ == "__main__":
    ensure_fonts()
    draw()
