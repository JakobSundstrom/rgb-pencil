#!/usr/bin/env python3
"""Konceptskiss: lysande blyertspenna för 3D-utskrift."""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
from matplotlib.patches import (
    FancyBboxPatch,
    Polygon,
    Circle,
    FancyArrowPatch,
    Rectangle,
    Arc,
    Wedge,
)
from matplotlib.lines import Line2D
import numpy as np

OUT = (Path(__file__).resolve().parent / "sketch.png")

# --- Mått (mm) ---
L_TOTAL = 500
L_SPETS = 60
L_KROPP_A = 195
L_KROPP_B = 195
L_HYLSA = 20
L_KAPA = 30
# 60+195+195+20+30 = 500
L_SNAP = 15  # överlapp i snäppfästet (utöver monterad längd)

AF = 30.0  # tvärs över plattor
R_CORNER = AF / np.sqrt(3)  # centrum till hörn = 17.3205
AC = 2 * R_CORNER  # tvärs över hörn ≈ 34.64
SIDE = AF / np.sqrt(3)  # sidlängd = 17.3205
MID_H = SIDE  # vertikal sidasyta i sidovy
SLANT_H = (AF - MID_H) / 2  # ≈ 6.340

CH_D = 9.0  # kabelkanal genom kroppen, lätt att trä
WALL = (AF - CH_D) / 2  # 10.5
TIP_OUTER = 14.0  # ytterdiameter vid kabelutgång
TIP_INNER = 5.2  # grepp om kabel Ø ca 5 mm — mät kabeln, justera
CABLE_OD = 5.0  # 12 V tvåledare, typisk ytterdiameter (kabel ej vald än)
FERRULE_D = 32.0
CAP_D = 32.0

# Snäppfäste, dimensionerat för Ø9-kanal
PIN_R = 8.5   # tapp Ø17
SOCK_R = 9.7  # holk Ø19,4
GRIP_LEN = 12.0   # tät Ø5,2-zon i spetsen
FLARE_LEN = 10.0  # övergång till Ø9 (dragavlastning)

# x-koordinater, spets pekar åt vänster
X0 = 0
X_TIP = L_SPETS  # 60
X_JOIN = X_TIP + L_KROPP_A  # 255

# Vågig skarv: skärning kon ∩ hexagonprisma (hyperbler per platta)
TAN_A = (AF / 2 - TIP_OUTER / 2) / L_SPETS  # samma kon som spetsens ytterform
SCALLOP_AMP = (R_CORNER - AF / 2) / TAN_A  # ≈ 17,4 mm
X_FLAT = X_TIP  # 60 mm: mitt på plattorna (gul flik når hit, mot spetsen)
X_CUSP = X_TIP + SCALLOP_AMP  # ≈ 77,4 mm: skarv vid hexkanterna (svart går in i kroppen)
X_HYLSA = X_JOIN + L_KROPP_B  # 450
X_CAP = X_HYLSA + L_HYLSA  # 470
X_END = X_CAP + L_KAPA  # 500

# --- Färger ---
BG = "#F4F0E8"
CARD = "#FFFCF7"
INK = "#1B1B1B"
MUTED = "#5C584F"
RULE = "#C9C2B4"
DIM = "#2F4F6D"
DIM_LINE = "#3D5A73"
YELLOW = "#E8C200"
YELLOW_MID = "#F3D34A"
YELLOW_DK = "#C9A400"
YELLOW_LT = "#FFE56B"
YELLOW_WALL = "#E6C338"
BLACK = "#1F1F1F"
BLACK_HI = "#3E3E3E"
BLACK_LO = "#141414"
RED = "#C51F24"
RED_MID = "#E04548"
RED_LT = "#F07A76"
RED_GLOW = "#FFD27A"
CHANNEL = "#EEF3F6"
CHANNEL_EDGE = "#9AA8B3"
CABLE = "#242424"
CABLE_HI = "#4A4A4A"
HATCH_EDGE = "#6A6348"
LED_BODY = "#E8E4D8"
LED_LENS = "#F5E48A"
PAPER_LINE = "#E3DCD0"

HALO = [pe.withStroke(linewidth=3.2, foreground="white")]
HALO_S = [pe.withStroke(linewidth=2.4, foreground="white")]


def hex_vertices(cx, cy, af, rotation_deg=0.0):
    """Hörn för platt-topp-hexagon (af = mått över plattor)."""
    r = af / np.sqrt(3)  # till hörn
    rot = np.deg2rad(rotation_deg)
    # platt topp: första hörn vid 30°
    angs = np.deg2rad(30 + 60 * np.arange(6)) + rot
    return np.column_stack([cx + r * np.cos(angs), cy + r * np.sin(angs)])


def dim_horizontal(ax, x0, x1, y, text, fontsize=8.5, color=DIM, tick=3.2, lw=0.8):
    if x1 < x0:
        x0, x1 = x1, x0
    ax.plot([x0, x1], [y, y], color=color, lw=lw, clip_on=False, zorder=20)
    for x in (x0, x1):
        ax.plot([x, x], [y - tick, y + tick], color=color, lw=lw, clip_on=False, zorder=20)
    # små pilar
    ah = 3.6
    av = 1.5
    for xa, xb in ((x0, x0 + ah), (x1, x1 - ah)):
        ax.fill(
            [xa, xb, xb],
            [y, y + av, y - av],
            color=color,
            zorder=21,
            clip_on=False,
        )
    ax.text(
        (x0 + x1) / 2,
        y + 1.8,
        text,
        ha="center",
        va="bottom",
        fontsize=fontsize,
        color=color,
        fontweight="700",
        zorder=22,
        clip_on=False,
        path_effects=HALO_S,
    )


def dim_vertical(ax, x, y0, y1, text, fontsize=8, color=DIM, tick=3.2, lw=0.8, text_side="right"):
    if y1 < y0:
        y0, y1 = y1, y0
    ax.plot([x, x], [y0, y1], color=color, lw=lw, clip_on=False, zorder=20)
    for y in (y0, y1):
        ax.plot([x - tick, x + tick], [y, y], color=color, lw=lw, clip_on=False, zorder=20)
    ah = 1.5
    av = 3.6
    ax.fill([x, x + ah, x - ah], [y0, y0 + av, y0 + av], color=color, zorder=21, clip_on=False)
    ax.fill([x, x + ah, x - ah], [y1, y1 - av, y1 - av], color=color, zorder=21, clip_on=False)
    off = 3.5 if text_side == "right" else -3.5
    ha = "left" if text_side == "right" else "right"
    ax.text(
        x + off,
        (y0 + y1) / 2,
        text,
        ha=ha,
        va="center",
        fontsize=fontsize,
        color=color,
        fontweight="700",
        zorder=22,
        clip_on=False,
        path_effects=HALO_S,
        rotation=90 if False else 0,
    )


def leader(ax, x, y, tx, ty, text, fontsize=8, color=INK, ha="left", va="bottom"):
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(tx, ty),
        fontsize=fontsize,
        color=color,
        ha=ha,
        va=va,
        fontweight="regular",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7, shrinkA=0, shrinkB=1),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )


def section_header(ax, text):
    ax.text(
        0.0,
        1.02,
        text,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10.5,
        fontweight="700",
        color=INK,
        clip_on=False,
    )


def draw_shadow(ax, xs, ys, offset=2.4):
    ax.fill(xs, np.asarray(ys) - offset, color="#000000", alpha=0.07, zorder=0, lw=0, clip_on=False)


def body_facet_ys():
    """y-gränser för de tre synliga faserna i sidovy (platt topp/botten)."""
    top = AF / 2
    return top, top - SLANT_H, -(top - SLANT_H), -top  # 15, 8.66, -8.66, -15


def scallop_face_xs(y_a, y_b, n=48):
    """Hyperbelbåge på en synlig platta: spetsig vid kanterna (x=X_CUSP), båge mot spetsen i mitten (x=X_FLAT)."""
    t = np.linspace(-1.0, 1.0, n)
    y = (y_a + y_b) / 2.0 + t * (y_b - y_a) / 2.0
    phi = np.arctan(t * np.tan(np.pi / 6.0))
    r = (AF / 2.0) / np.cos(phi)
    x = X_CUSP - (R_CORNER - r) / TAN_A
    return x, y


def scallop_curve(n_per_face=48):
    y1, y2, y3, y4 = body_facet_ys()
    xs, ys = [], []
    for a, b in ((y1, y2), (y2, y3), (y3, y4)):
        x, y = scallop_face_xs(a, b, n_per_face)
        xs.append(x)
        ys.append(y)
    return np.concatenate(xs), np.concatenate(ys)


def draw_hex_body(ax, x0, x1, z=3, scalloped_left=False):
    y1, y2, y3, y4 = body_facet_ys()
    bands = ((y1, y2, YELLOW_DK), (y2, y3, YELLOW_MID), (y3, y4, YELLOW))
    for ya, yb, col in bands:
        if scalloped_left:
            sx, sy = scallop_face_xs(ya, yb)
            ax.fill(np.concatenate([sx, [x1, x1]]), np.concatenate([sy, [yb, ya]]), color=col, zorder=z, lw=0)
        else:
            ax.fill([x0, x1, x1, x0], [yb, yb, ya, ya], color=col, zorder=z, lw=0)
    x_left = X_CUSP if scalloped_left else x0
    for y in (y2, y3):
        ax.plot([x_left, x1], [y, y], color="#B89400", lw=0.55, zorder=z + 1, solid_capstyle="butt")
    ax.plot([x_left, x1], [y1, y1], color="#7A6500", lw=0.9, zorder=z + 2, solid_capstyle="butt")
    ax.plot([x_left, x1], [y4, y4], color="#7A6500", lw=0.9, zorder=z + 2, solid_capstyle="butt")
    if scalloped_left:
        sx, sy = scallop_curve()
        ax.plot(sx, sy, color="#5C4A00", lw=1.05, zorder=z + 3, solid_capstyle="butt")
    else:
        ax.plot([x0, x0], [y4, y1], color="#7A6500", lw=0.7, zorder=z + 2, solid_capstyle="butt")
    ax.plot([x1, x1], [y4, y1], color="#7A6500", lw=0.7, zorder=z + 2, solid_capstyle="butt")


def draw_tip(ax, z=4):
    y1, y2, y3, y4 = body_facet_ys()
    scale = TIP_OUTER / AF
    t1, t2, t3, t4 = y1 * scale, y2 * scale, y3 * scale, y4 * scale
    bands = ((t1, t2, y1, y2, BLACK_HI), (t2, t3, y2, y3, BLACK), (t3, t4, y3, y4, BLACK_LO))
    for t_a, t_b, y_a, y_b, col in bands:
        sx, sy = scallop_face_xs(y_a, y_b)
        ax.fill(np.concatenate([[0], sx, [0]]), np.concatenate([[t_a], sy, [t_b]]), color=col, zorder=z, lw=0)
    ax.plot([0, X_CUSP], [t2, y2], color="#555", lw=0.5, zorder=z + 1)
    ax.plot([0, X_CUSP], [t3, y3], color="#555", lw=0.5, zorder=z + 1)
    ax.plot([0, X_CUSP], [t1, y1], color="#000", lw=0.9, zorder=z + 2)
    ax.plot([0, X_CUSP], [t4, y4], color="#000", lw=0.9, zorder=z + 2)
    ax.plot([0, 0], [t4, t1], color="#000", lw=1.0, zorder=z + 2)
    sx, sy = scallop_curve()
    ax.plot(sx, sy, color="#000", lw=1.1, zorder=z + 4, solid_capstyle="butt")
    hole = TIP_INNER / 2
    ax.plot([0, 0], [-hole, hole], color="#AAA", lw=1.8, zorder=z + 3, solid_capstyle="butt")


def draw_cable_exit(ax, z=6, length=54):
    """12 V-tvåledare, i skala (Ø ca 5 mm), ut genom spetsen."""
    r = CABLE_OD / 2.0
    xs = np.linspace(0, -length, 120)
    ys = -0.0030 * xs ** 2
    ax.fill_between(xs, ys - r, ys + r, color=CABLE, zorder=z, linewidth=0, clip_on=False)
    ax.fill_between(xs, ys + r * 0.45, ys + r, color=CABLE_HI, zorder=z + 1, linewidth=0, clip_on=False)


def draw_ferrule(ax, z=5):
    h = FERRULE_D / 2
    rect = FancyBboxPatch(
        (X_HYLSA, -h),
        L_HYLSA,
        FERRULE_D,
        boxstyle="square,pad=0",
        facecolor=BLACK,
        edgecolor="#000",
        lw=0.8,
        zorder=z,
    )
    ax.add_patch(rect)
    # räfflor som på en hylsa
    for i, t in enumerate((0.28, 0.50, 0.72)):
        x = X_HYLSA + L_HYLSA * t
        ax.plot([x, x], [-h + 0.6, h - 0.6], color="#4A4A4A", lw=0.7, zorder=z + 1)
    # svag highlight
    ax.fill(
        [X_HYLSA, X_HYLSA + L_HYLSA, X_HYLSA + L_HYLSA, X_HYLSA],
        [h * 0.45, h * 0.45, h * 0.72, h * 0.72],
        color="white",
        alpha=0.10,
        zorder=z + 1,
        lw=0,
    )


def draw_cap(ax, z=5, glow=False):
    h = CAP_D / 2
    # lätt avrundad kåpa
    cap = FancyBboxPatch(
        (X_CAP, -h),
        L_KAPA,
        CAP_D,
        boxstyle="round,pad=0,rounding_size=3.5",
        facecolor=RED_MID if glow else RED,
        edgecolor="#8E1216",
        lw=0.9,
        zorder=z,
    )
    ax.add_patch(cap)
    # vänster kant mot hylsan ska vara rak — rita över rundningen
    ax.fill(
        [X_CAP, X_CAP + 3.5, X_CAP + 3.5, X_CAP],
        [-h, -h, h, h],
        color=RED_MID if glow else RED,
        zorder=z + 0.1,
        lw=0,
    )
    ax.plot([X_CAP, X_CAP], [-h, h], color="#8E1216", lw=0.9, zorder=z + 2)
    # genomskinlighetskänsla: inre ljusare oval + sken
    inner = FancyBboxPatch(
        (X_CAP + 6, -h + 5),
        L_KAPA - 10,
        CAP_D - 10,
        boxstyle="round,pad=0,rounding_size=2.2",
        facecolor=RED_LT,
        edgecolor="none",
        alpha=0.55,
        zorder=z + 1,
    )
    ax.add_patch(inner)
    if glow:
        ax.add_patch(
            Circle(
                (X_CAP + L_KAPA * 0.58, 0),
                7.5,
                facecolor=RED_GLOW,
                edgecolor="none",
                alpha=0.55,
                zorder=z + 2,
            )
        )
        ax.add_patch(
            Circle(
                (X_CAP + L_KAPA * 0.58, 0),
                3.2,
                facecolor="#FFF3B0",
                edgecolor="none",
                alpha=0.8,
                zorder=z + 3,
            )
        )
    # topp-highlight
    ax.fill(
        [X_CAP + 4, X_END - 4, X_END - 6, X_CAP + 4],
        [h * 0.35, h * 0.35, h * 0.70, h * 0.70],
        color="white",
        alpha=0.16,
        zorder=z + 2,
        lw=0,
    )


def draw_join_mark(ax, x, z=8):
    """Smal skarvlinje mellan kroppsdelar."""
    y1, _, _, y4 = body_facet_ys()
    ax.plot([x, x], [y4, y1], color="#8A7200", lw=1.1, zorder=z, linestyle=(0, (1.2, 0.8)))


# ---------------------------------------------------------------------------
# Sidovy
# ---------------------------------------------------------------------------
def paint_side(ax):
    section_header(ax, "1.  Sidovy")
    y1, y2, y3, y4 = body_facet_ys()

    # skugga under hela pennan + kabel
    shadow_y = y4 - 2.8
    ax.fill(
        [-8, X_END + 2, X_END + 2, -8],
        [shadow_y - 2.2, shadow_y - 2.2, shadow_y + 1.2, shadow_y + 1.2],
        color="#000",
        alpha=0.06,
        lw=0,
        zorder=0,
        clip_on=False,
    )

    draw_tip(ax)
    draw_hex_body(ax, X_TIP, X_JOIN, scalloped_left=True)
    draw_hex_body(ax, X_JOIN, X_HYLSA)
    draw_join_mark(ax, X_JOIN)
    draw_ferrule(ax)
    draw_cap(ax, glow=True)
    draw_cable_exit(ax)

    # centrumlinje, mycket svag
    ax.plot([-8, X_END + 4], [0, 0], color="#000", lw=0.3, ls=(0, (1.5, 2.2)), alpha=0.25, zorder=2)

    # --- mått under pennan ---
    ydim = -38
    # förlängare ner från delgränser
    for x in (0, X_TIP, X_JOIN, X_HYLSA, X_CAP, X_END):
        ax.plot([x, x], [y4 - 1 if 0 < x < X_END else -TIP_OUTER / 2 - 1, ydim + 3.2], color=DIM_LINE, lw=0.45, alpha=0.7, zorder=15, clip_on=False)

    dim_horizontal(ax, 0, X_TIP, ydim, "60 mm", fontsize=8)
    dim_horizontal(ax, X_TIP, X_JOIN, ydim, "Kropp A  ·  195 mm", fontsize=8)
    dim_horizontal(ax, X_JOIN, X_HYLSA, ydim, "Kropp B  ·  195 mm", fontsize=8)
    dim_horizontal(ax, X_HYLSA, X_CAP, ydim, "20 mm", fontsize=7.2)
    dim_horizontal(ax, X_CAP, X_END, ydim, "30 mm", fontsize=7.2)

    # totallängd ovanför
    ytop = 28
    for x in (0, X_END):
        ax.plot([x, x], [TIP_OUTER / 2 + 1 if x == 0 else CAP_D / 2 + 1, ytop - 3.2], color=DIM_LINE, lw=0.45, alpha=0.7, zorder=15, clip_on=False)
    dim_horizontal(ax, 0, X_END, ytop, "Total längd  500 mm", fontsize=10)

    # delnamn ovanför pennan, under totallängden — korta, utan att krocka med högeränden
    ax.text(X_TIP / 2, 18.0, "Spets  (svart)", ha="center", va="bottom", fontsize=8, color=INK, path_effects=HALO, zorder=25)
    ax.text((X_TIP + X_JOIN) / 2, 18.0, "Kropp A  (gul)", ha="center", va="bottom", fontsize=8, color=INK, path_effects=HALO, zorder=25)
    ax.text((X_JOIN + X_HYLSA) / 2, 18.0, "Kropp B  (gul)", ha="center", va="bottom", fontsize=8, color=INK, path_effects=HALO, zorder=25)

    # snäppfäste i luckan under pennan, förskjuten så skarvlindraget inte går genom texten
    ax.annotate(
        "Snäppfäste  (hex, ej vridbar)",
        xy=(X_JOIN, y4),
        xytext=(X_JOIN + 10, -20.5),
        fontsize=7.5,
        color=INK,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )

    # ledare till vänster och höger, utanför pennan
    ax.annotate(
        "12 V-kabel, tvåledare\nØ ca 5 mm  (ej vald än)",
        xy=(-16, -2),
        xytext=(-58, -23),
        fontsize=7.4,
        color=INK,
        ha="center",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Hål  Ø5,2 mm\ngrepp + dragavlastning\nMät kabeln, justera",
        xy=(0, TIP_OUTER / 2 - 0.5),
        xytext=(-58, 20),
        fontsize=7.3,
        color=INK,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Vågig skarv  (kon ∩ hex)",
        xy=(X_FLAT + 3, 6),
        xytext=(X_TIP + 22, -20.5),
        fontsize=7.4,
        color=INK,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Hylsa  (svart)\ntryckt band, metallkänsla",
        xy=(X_HYLSA + L_HYLSA / 2, FERRULE_D / 2),
        xytext=(X_END + 16, 20),
        fontsize=7.4,
        color=INK,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Lampkåpa  (röd)\n12 V LED\ngärna genomskinlig",
        xy=(X_CAP + L_KAPA * 0.6, 4),
        xytext=(X_END + 16, -8),
        fontsize=7.4,
        color=INK,
        ha="left",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )

    ax.set_xlim(-75, 620)
    ax.set_ylim(-50, 44)
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------------------
# Genomskärning
# ---------------------------------------------------------------------------
def wall_poly(xs_outer_top, ys_outer_top, xs_inner, ys_inner_top):
    """Bygg en sluten väggpolygon (övre eller generell)."""
    pass


def paint_cutaway(ax):
    section_header(ax, "2.  Genomskärning  ·  sektion genom två motstående plattor")

    yo = AF / 2
    yi = CH_D / 2
    tip_yo = TIP_OUTER / 2
    tip_yi = TIP_INNER / 2
    cab_r = CABLE_OD / 2.0

    def cone_outer(x):
        return tip_yo + x * TAN_A

    def fill_wall(x_left, x_right, y_out_l, y_out_r, y_in_l, y_in_r, face, edge, hatch=True, z=4):
        xs = [x_left, x_right, x_right, x_left]
        for ys in (
            [y_out_l, y_out_r, y_in_r, y_in_l],
            [-y_out_l, -y_out_r, -y_in_r, -y_in_l],
        ):
            ax.add_patch(
                Polygon(
                    np.column_stack([xs, ys]),
                    closed=True,
                    facecolor=face,
                    edgecolor=edge,
                    lw=0.55,
                    zorder=z,
                    hatch="///" if hatch else None,
                )
            )

    # Spets: ytter kon, inner Ø5,2 i greppzonen, sedan flaring till Ø9
    x_grip = GRIP_LEN
    x_flare = GRIP_LEN + FLARE_LEN  # 22
    fill_wall(0, x_grip, tip_yo, cone_outer(x_grip), tip_yi, tip_yi, "#3A3A3A", "#111", z=5)
    fill_wall(x_grip, x_flare, cone_outer(x_grip), cone_outer(x_flare), tip_yi, yi, "#3A3A3A", "#111", z=5)
    fill_wall(x_flare, X_FLAT, cone_outer(x_flare), yo, yi, yi, "#3A3A3A", "#111", z=5)

    # Kropp A från plattans mitt (X_FLAT) — i hörnsektion skulle skarven ligga vid X_CUSP
    fill_wall(X_FLAT, X_JOIN, yo, yo, yi, yi, YELLOW_WALL, "#8A7200", z=4)
    fill_wall(X_JOIN, X_HYLSA, yo, yo, yi, yi, YELLOW_WALL, "#8A7200", z=4)

    # Hals under hylsan + hylsa utanpå
    neck = 14.2
    fill_wall(X_HYLSA, X_CAP, neck, neck, yi, yi, YELLOW_WALL, "#8A7200", z=4)
    fill_wall(X_HYLSA, X_CAP, FERRULE_D / 2, FERRULE_D / 2, neck, neck, "#2A2A2A", "#111", hatch=False, z=6)

    # Lampkåpa, kammare för 12 V LED
    chamber_r = 10.0
    back_t = 3.0
    fill_wall(X_CAP, X_END - back_t, CAP_D / 2, CAP_D / 2, chamber_r, chamber_r, RED_LT, "#8E1216", hatch=False, z=5)
    ax.fill(
        [X_END - back_t, X_END, X_END, X_END - back_t],
        [CAP_D / 2, CAP_D / 2, -CAP_D / 2, -CAP_D / 2],
        color=RED_MID,
        edgecolor="#8E1216",
        lw=0.55,
        zorder=6,
    )

    # Kanalens tomrum
    ax.fill([0, x_grip, x_grip, 0], [tip_yi, tip_yi, -tip_yi, -tip_yi], color=CHANNEL, zorder=3, lw=0)
    ax.fill([x_grip, x_flare, x_flare, x_grip], [tip_yi, yi, -yi, -tip_yi], color=CHANNEL, zorder=3, lw=0)
    ax.fill([x_flare, X_CAP, X_CAP, x_flare], [yi, yi, -yi, -yi], color=CHANNEL, zorder=3, lw=0)
    ax.fill(
        [X_CAP, X_END - back_t, X_END - back_t, X_CAP],
        [chamber_r, chamber_r, -chamber_r, -chamber_r],
        color="#FFF6D8",
        zorder=3,
        lw=0,
    )

    # Kabel, i skala Ø5 mm, genom hela kanalen till LED
    led_x = X_END - back_t - 13
    ax.fill([-2, led_x, led_x, -2], [cab_r, cab_r, -cab_r, -cab_r], color=CABLE, zorder=7, lw=0, clip_on=False)
    ax.fill([-2, led_x, led_x, -2], [cab_r, cab_r, cab_r * 0.45, cab_r * 0.45], color=CABLE_HI, zorder=8, lw=0, clip_on=False)

    # 12 V LED-modul i kammaren
    led_d, led_body = 8.0, 7.0
    ax.add_patch(
        FancyBboxPatch(
            (led_x, -led_d / 2),
            led_body,
            led_d,
            boxstyle="round,pad=0,rounding_size=0.7",
            facecolor=LED_BODY,
            edgecolor="#555",
            lw=0.5,
            zorder=9,
        )
    )
    ax.add_patch(Circle((led_x + led_body + 2.4, 0), 3.2, facecolor=LED_LENS, edgecolor="#C9A400", lw=0.5, zorder=10))
    ax.add_patch(Circle((led_x + led_body + 2.4, 0), 1.6, facecolor="#FFF3B0", edgecolor="none", zorder=11))
    for ang, length in ((-18, 14), (0, 16), (18, 14)):
        rad = np.deg2rad(ang)
        x1 = led_x + led_body + 4.5
        ax.annotate(
            "",
            xy=(min(x1 + length * np.cos(rad), X_END - 1), length * np.sin(rad)),
            xytext=(x1, 0),
            arrowprops=dict(arrowstyle="->", color="#E8B020", lw=0.8, alpha=0.75),
            zorder=12,
        )

    # Snäppfäste i sektion (dimensionerat för Ø9-kanal)
    snap_len = L_SNAP
    sock_r, pin_r = SOCK_R, PIN_R
    ax.fill([X_JOIN, X_JOIN + snap_len, X_JOIN + snap_len, X_JOIN], [sock_r, sock_r, -sock_r, -sock_r], color=CHANNEL, zorder=6, lw=0)
    ax.fill(
        [X_JOIN - 1, X_JOIN + snap_len - 1.5, X_JOIN + snap_len - 1.5, X_JOIN - 1],
        [pin_r, pin_r, -pin_r, -pin_r],
        color=YELLOW_DK,
        edgecolor="#8A7200",
        lw=0.5,
        zorder=8,
    )
    ax.fill(
        [X_JOIN - 1, X_JOIN + snap_len - 1.5, X_JOIN + snap_len - 1.5, X_JOIN - 1],
        [yi, yi, -yi, -yi],
        color=CHANNEL,
        zorder=9,
        lw=0,
    )
    ax.fill(
        [X_JOIN - 1, X_JOIN + snap_len - 1.5, X_JOIN + snap_len - 1.5, X_JOIN - 1],
        [cab_r, cab_r, -cab_r, -cab_r],
        color=CABLE,
        zorder=10,
        lw=0,
    )
    bead_x = X_JOIN + snap_len * 0.62
    for sgn in (1, -1):
        ax.add_patch(Circle((bead_x, sgn * pin_r), 1.2, facecolor=YELLOW_DK, edgecolor="#8A7200", lw=0.4, zorder=11))
    ax.plot([X_JOIN, X_JOIN], [-yo, yo], color="#8A7200", lw=0.8, ls=(0, (1.4, 1.0)), zorder=12)

    # Ytterkontur (sektion genom plattor: skarv vid X_FLAT; streckad hint vid hörn X_CUSP)
    ax.plot([0, X_FLAT, X_HYLSA], [tip_yo, yo, yo], color=INK, lw=0.8, zorder=14, solid_capstyle="butt")
    ax.plot([X_HYLSA, X_HYLSA, X_CAP, X_END], [yo, FERRULE_D / 2, CAP_D / 2, CAP_D / 2], color=INK, lw=0.8, zorder=14)
    ax.plot([X_END, X_END], [CAP_D / 2, -CAP_D / 2], color=INK, lw=0.8, zorder=14)
    ax.plot([X_END, X_CAP, X_HYLSA, X_HYLSA], [-CAP_D / 2, -CAP_D / 2, -FERRULE_D / 2, -yo], color=INK, lw=0.8, zorder=14)
    ax.plot([X_HYLSA, X_FLAT, 0], [-yo, -yo, -tip_yo], color=INK, lw=0.8, zorder=14)
    ax.plot([0, 0], [tip_yo, -tip_yo], color=INK, lw=0.9, zorder=14)
    # streckad hint: i hörnen når den svarta spetsen längre in
    ax.plot([X_CUSP, X_CUSP], [yo, -yo], color=INK, lw=0.5, ls=(0, (1.6, 1.4)), alpha=0.45, zorder=13)

    ax.plot([-6, X_END + 6], [0, 0], color="#000", lw=0.3, ls=(0, (1.5, 2.2)), alpha=0.3, zorder=2)

    ax.annotate(
        "Kabelkanal  Ø9 mm\n(lätt att trä)",
        xy=(130, 0),
        xytext=(95, 27),
        fontsize=8,
        color=INK,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Vägg  10,5 mm",
        xy=(175, (yo + yi) / 2),
        xytext=(185, 27),
        fontsize=8,
        color=INK,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Dragavlastning\nØ5,2 → Ø9 mm",
        xy=(x_grip + 4, (tip_yi + yi) / 2 + 2),
        xytext=(28, 27),
        fontsize=7.4,
        color=INK,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Vågig skarv, här i\nplattans mitt  (hörn streckade)",
        xy=(X_FLAT, -yo),
        xytext=(X_FLAT + 36, -27),
        fontsize=7.3,
        color=INK,
        ha="left",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Snäppfäste  ·  15 mm överlapp\nhex-tapp + vulst, kanal går igenom",
        xy=(X_JOIN + 8, 9),
        xytext=(X_JOIN + 40, 26),
        fontsize=7.5,
        color=INK,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "12 V LED",
        xy=(led_x + 8, 0),
        xytext=(X_CAP - 55, -27),
        fontsize=7.5,
        color=INK,
        ha="center",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Ljuskammare i kåpan",
        xy=(X_CAP + 14, 6),
        xytext=(X_END + 16, 26),
        fontsize=7.5,
        color=INK,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Kabel  Ø ca 5 mm",
        xy=(40, 0),
        xytext=(40, -27),
        fontsize=7.5,
        color=INK,
        ha="center",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )

    ax.set_xlim(-30, 580)
    ax.set_ylim(-40, 40)
    ax.set_aspect("equal")
    ax.axis("off")


def paint_endview(ax):
    section_header(ax, "3.  Ändvy  ·  hexagon")
    cx, cy = 0, 2
    verts = hex_vertices(cx, cy, AF)
    # yttre hex, tre nyanser som fasor
    # rita hela sedan inre
    ax.add_patch(Polygon(verts, closed=True, facecolor=YELLOW_MID, edgecolor="#7A6500", lw=1.3, zorder=3))
    # faskanter inuti
    for i in range(6):
        ax.plot([cx, verts[i, 0]], [cy, verts[i, 1]], color="#C9A400", lw=0.5, zorder=4, alpha=0.7)

    # kanal
    ax.add_patch(Circle((cx, cy), CH_D / 2, facecolor=CHANNEL, edgecolor=CHANNEL_EDGE, lw=1.1, zorder=5))
    # svag kabel
    ax.add_patch(Circle((cx, cy), 1.8, facecolor=CABLE, edgecolor="none", zorder=6))

    # mått över plattor (vertikalt)
    ytop = cy + AF / 2
    ybot = cy - AF / 2
    dim_vertical(ax, cx + AC / 2 + 6, ybot, ytop, "30 mm", fontsize=8, text_side="right")
    # förlängare till plattorna
    ax.plot([cx + AF / 2 * 0, cx + AC / 2 + 6 - 3.2], [ytop, ytop], color=DIM_LINE, lw=0.45, alpha=0.8, zorder=15, clip_on=False)
    ax.plot([cx, cx + AC / 2 + 6 - 3.2], [ybot, ybot], color=DIM_LINE, lw=0.45, alpha=0.8, zorder=15, clip_on=False)

    # mått över hörn (snett eller horisontellt)
    # horisontellt över hörn är AC
    leftmost = verts[:, 0].min()
    rightmost = verts[:, 0].max()
    dim_horizontal(ax, leftmost, rightmost, cy - AF / 2 - 10, "34,6 mm över hörn", fontsize=7.5)

    # kanalmått
    ax.annotate(
        "Kanal  Ø9 mm",
        xy=(cx + 2.2, cy + 2.2),
        xytext=(cx + 22, cy + 22),
        fontsize=8,
        color=INK,
        ha="left",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        path_effects=HALO_S,
        clip_on=False,
    )
    ax.annotate(
        "Vägg  10,5 mm",
        xy=(cx + 9, cy - 6),
        xytext=(cx + 22, cy - 20),
        fontsize=8,
        color=INK,
        ha="left",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        path_effects=HALO_S,
        clip_on=False,
    )
    ax.text(
        cx,
        cy - AF / 2 - 18,
        "Tvärs över plattor  30 mm",
        ha="center",
        va="top",
        fontsize=8,
        color=MUTED,
        clip_on=False,
    )

    ax.set_xlim(-28, 48)
    ax.set_ylim(-42, 36)
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------------------
# Detalj snäppfäste
# ---------------------------------------------------------------------------
def paint_snap(ax):
    section_header(ax, "5.  Snäppfäste  ·  skarv kropp A–B")

    s = 2.0
    yo, yi = AF / 2, CH_D / 2
    pin_len, pin_r, sock_r = L_SNAP, PIN_R, SOCK_R
    gap = 14
    a_len, b_len = 40, 40
    bx = pin_len + gap  # 29

    def wall(x, w, y0, h):
        ax.add_patch(
            Rectangle(
                (x * s, y0 * s),
                w * s,
                h * s,
                facecolor=YELLOW_WALL,
                edgecolor="#8A7200",
                lw=0.55,
                hatch="///",
                zorder=3,
            )
        )

    # Kropp A
    wall(-a_len, a_len, yi, yo - yi)
    wall(-a_len, a_len, -yo, yo - yi)
    ax.plot(
        [-a_len * s, 0, 0, -a_len * s],
        [yo * s, yo * s, -yo * s, -yo * s],
        color=INK,
        lw=0.8,
        zorder=6,
    )

    # Han-tapp
    ax.add_patch(
        Rectangle(
            (0, -pin_r * s),
            pin_len * s,
            2 * pin_r * s,
            facecolor=YELLOW_DK,
            edgecolor="#8A7200",
            lw=0.55,
            zorder=4,
        )
    )
    ax.add_patch(Rectangle((0, -yi * s), pin_len * s, CH_D * s, facecolor=CHANNEL, edgecolor="none", zorder=5))
    bead_x = pin_len * 0.65
    for sgn in (1, -1):
        ax.add_patch(
            Circle(
                (bead_x * s, sgn * pin_r * s),
                1.15 * s,
                facecolor=YELLOW_DK,
                edgecolor="#8A7200",
                lw=0.5,
                zorder=6,
            )
        )

    # Kropp B
    wall(bx, b_len, yi, yo - yi)
    wall(bx, b_len, -yo, yo - yi)
    ax.add_patch(
        Rectangle(
            (bx * s, -sock_r * s),
            pin_len * s,
            2 * sock_r * s,
            facecolor=CHANNEL,
            edgecolor="none",
            zorder=5,
        )
    )
    # ränna för vulsten — urtag i sockelväggen
    gx, gw, gh = bx + pin_len * 0.65, 2.4, 1.5
    ax.add_patch(
        Rectangle(((gx - gw / 2) * s, sock_r * s), gw * s, gh * s, facecolor=CHANNEL, edgecolor="#8A7200", lw=0.4, zorder=6)
    )
    ax.add_patch(
        Rectangle(((gx - gw / 2) * s, -(sock_r + gh) * s), gw * s, gh * s, facecolor=CHANNEL, edgecolor="#8A7200", lw=0.4, zorder=6)
    )
    ax.plot(
        [bx * s, (bx + b_len) * s, (bx + b_len) * s, bx * s, bx * s],
        [yo * s, yo * s, -yo * s, -yo * s, yo * s],
        color=INK,
        lw=0.8,
        zorder=6,
    )
    ax.plot([bx * s, bx * s], [sock_r * s, yo * s], color=INK, lw=0.7, zorder=6)
    ax.plot([bx * s, bx * s], [-sock_r * s, -yo * s], color=INK, lw=0.7, zorder=6)

    # Kanal i A och i B efter sockeln
    ax.add_patch(Rectangle((-a_len * s, -yi * s), a_len * s, CH_D * s, facecolor=CHANNEL, edgecolor="none", zorder=4))
    ax.add_patch(
        Rectangle(((bx + pin_len) * s, -yi * s), (b_len - pin_len) * s, CH_D * s, facecolor=CHANNEL, edgecolor="none", zorder=4)
    )

    # Kabel, endast inom delarna (ingen överhängande stapel)
    cab_r = CABLE_OD / 2.0
    x0c, x1c = -a_len, bx + b_len
    ax.add_patch(Rectangle((x0c * s, -cab_r * s), (x1c - x0c) * s, 2 * cab_r * s, facecolor=CABLE, edgecolor="none", zorder=7))
    ax.add_patch(
        Rectangle((x0c * s, (cab_r - 0.45) * s), (x1c - x0c) * s, 0.45 * s, facecolor=CABLE_HI, edgecolor="none", zorder=8)
    )

    # Liten ändvy av hex-tappen, till vänster
    hx, hy, haf = (-a_len - 16) * s, 0.0, 12 * s
    hv = hex_vertices(hx, hy, haf)
    ax.add_patch(Polygon(hv, closed=True, facecolor=YELLOW_DK, edgecolor="#7A6500", lw=0.7, zorder=5, clip_on=False))
    ax.add_patch(Circle((hx, hy), 4 * s, facecolor=CHANNEL, edgecolor=CHANNEL_EDGE, lw=0.6, zorder=6, clip_on=False))
    ax.add_patch(Circle((hx, hy), 1.5 * s, facecolor=CABLE, edgecolor="none", zorder=7, clip_on=False))
    ax.text(hx, hy - 10 * s, "Hex-tapp\nändvy", ha="center", va="top", fontsize=6.8, color=MUTED, clip_on=False)

    # Etiketter
    ax.text((-a_len / 2) * s, (yo + 4.5) * s, "Kropp A  ·  han-tapp", ha="center", va="bottom", fontsize=8, color=INK, clip_on=False)
    ax.text((bx + b_len / 2) * s, (yo + 4.5) * s, "Kropp B  ·  hon-hylsa", ha="center", va="bottom", fontsize=8, color=INK, clip_on=False)

    ax.annotate(
        "Snäppvulst",
        xy=(bead_x * s, (pin_r + 1.15) * s),
        xytext=((pin_len + gap * 0.5) * s, (yo - 1) * s),
        fontsize=7.2,
        color=INK,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        clip_on=False,
        path_effects=HALO_S,
        zorder=20,
    )
    ax.annotate(
        "Ej vridbar\n(hex-profil)",
        xy=(-10 * s, 8 * s),
        xytext=((-a_len / 2) * s, (-yo - 6) * s),
        fontsize=7.2,
        color=INK,
        ha="center",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
"Kanal  Ø9 mm\ngår genom skarven",
        xy=((bx + 24) * s, 0),
        xytext=((bx + b_len / 2) * s, (-yo - 6) * s),
        fontsize=7.2,
        color=INK,
        ha="center",
        va="top",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.text(
        ((-a_len + bx + b_len) / 2) * s,
        (-yo - 16.5) * s,
        "Sprängvy  ·  överlapp 15 mm  ·  utskriven längd ca 210 mm per kropp",
        ha="center",
        va="top",
        fontsize=6.8,
        color=MUTED,
        clip_on=False,
    )

    ax.set_xlim((-a_len - 28) * s, (bx + b_len + 6) * s)
    ax.set_ylim((-yo - 22) * s, (yo + 11) * s)
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------------------
# Delning + färger
# ---------------------------------------------------------------------------
def paint_scallop_detail(ax):
    section_header(ax, "4.  Detalj  ·  vågig skarv")

    draw_tip(ax, z=4)
    draw_hex_body(ax, X_TIP, X_TIP + 55, scalloped_left=True, z=3)

    ax.annotate(
        "Mitt på plattan\ngul flik mot spetsen",
        xy=(X_FLAT, 0),
        xytext=(X_FLAT - 8, 22),
        fontsize=7.2,
        color=INK,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.annotate(
        "Vid hexkanten\nspetsig vik mot kroppen",
        xy=(X_CUSP, list(body_facet_ys())[1]),
        xytext=(X_CUSP + 14, 22),
        fontsize=7.2,
        color=INK,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7),
        zorder=25,
        clip_on=False,
        path_effects=HALO_S,
    )
    ax.text(
        (X_FLAT + X_CUSP) / 2,
        -19,
        "Kon ∩ hexagon  ·  hyperbelbågar\nVågdjup ca 17 mm\nKropp A bär vågkanten;\nspetsens bas är spegelvänd",
        ha="center",
        va="top",
        fontsize=6.8,
        color=MUTED,
        linespacing=1.35,
        clip_on=False,
    )

    ax.set_xlim(X_FLAT - 32, X_CUSP + 52)
    ax.set_ylim(-36, 32)
    ax.set_aspect("equal")
    ax.axis("off")


def paint_parts(ax):
    section_header(ax, "6.  Delning för utskrift  ·  fem delar")

    # Miniatyrer av de 5 delarna i en rad, inte i samma skala som pennan
    # utan proportionella men komprimerade, med namn under.

    items = [
        dict(key="spets", name="Spets", color_name="Svart", sub="60 mm  ·  vågig bas", face=BLACK),
        dict(key="a", name="Kropp A", color_name="Gul", sub="vågig front  ·  +15 mm", face=YELLOW_MID),
        dict(key="b", name="Kropp B", color_name="Gul", sub="195 + 15 mm holk", face=YELLOW_MID),
        dict(key="hylsa", name="Hylsa", color_name="Svart", sub="20 mm  ·  band", face=BLACK),
        dict(key="kapa", name="Lampkåpa", color_name="Röd", sub="30 mm  ·  12 V LED", face=RED_MID),
    ]

    # rita enkla ikoner i data-koordinater 0-100 x, 0-40 y
    positions = [6, 26, 46, 66, 84]
    widths = [12, 16, 16, 8, 11]

    def mini_scallop(y_lo, y_hi, x_cusp, amp):
        xs, ys = scallop_curve(n_per_face=14)
        y_out = y_hi + (AF / 2 - ys) / AF * (y_lo - y_hi)
        x_out = x_cusp - (X_CUSP - xs) / SCALLOP_AMP * amp
        return x_out, y_out

    def mini_tip(x, y, w, h):
        amp = 2.8
        sx, sy = mini_scallop(y, y + h, x + w, amp)
        y_top_l, y_bot_l = y + h * 0.72, y + h * 0.28
        ax.fill(np.concatenate([[x], sx, [x]]), np.concatenate([[y_top_l], sy, [y_bot_l]]), color=BLACK, zorder=3, lw=0)
        ax.plot(np.concatenate([[x], sx, [x], [x]]), np.concatenate([[y_top_l], sy, [y_bot_l], [y_top_l]]), color="#000", lw=0.6, zorder=4)
        ax.plot([x, x], [y_bot_l, y_top_l], color="#888", lw=1.2, zorder=5)

    def mini_body(x, y, w, h, male=False, female=False):
        if male:
            amp = 2.8
            sx, sy = mini_scallop(y, y + h, x + amp, amp)
            ax.fill(np.concatenate([sx, [x + w, x + w]]), np.concatenate([sy, [y, y + h]]), color=YELLOW_MID, zorder=3, lw=0)
            ax.plot(np.concatenate([sx, [x + w, x + w], [sx[0]]]), np.concatenate([sy, [y, y + h], [sy[0]]]), color="#7A6500", lw=0.6, zorder=4)
            ax.plot([sx[len(sx)//6], x + w], [y + h * 0.72, y + h * 0.72], color="#B89400", lw=0.4, zorder=4)
            ax.plot([sx[len(sx)//2], x + w], [y + h * 0.28, y + h * 0.28], color="#B89400", lw=0.4, zorder=4)
            ax.add_patch(Rectangle((x + w, y + h * 0.28), 3.2, h * 0.44, facecolor=YELLOW_DK, edgecolor="#7A6500", lw=0.5, zorder=4))
        else:
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", facecolor=YELLOW_MID, edgecolor="#7A6500", lw=0.6, zorder=3))
            ax.plot([x, x + w], [y + h * 0.72, y + h * 0.72], color="#B89400", lw=0.4, zorder=4)
            ax.plot([x, x + w], [y + h * 0.28, y + h * 0.28], color="#B89400", lw=0.4, zorder=4)
            if female:
                ax.fill([x, x + 2.4, x + 2.4, x], [y + h * 0.32, y + h * 0.32, y + h * 0.68, y + h * 0.68], color=CARD, edgecolor="#7A6500", lw=0.4, zorder=4)

    def mini_ferrule(x, y, w, h):
        ax.add_patch(Rectangle((x, y - 0.4), w, h + 0.8, facecolor=BLACK, edgecolor="#000", lw=0.6, zorder=3))
        ax.plot([x + w * 0.35, x + w * 0.35], [y, y + h], color="#555", lw=0.5, zorder=4)
        ax.plot([x + w * 0.65, x + w * 0.65], [y, y + h], color="#555", lw=0.5, zorder=4)

    def mini_cap(x, y, w, h):
        ax.add_patch(
            FancyBboxPatch((x, y - 0.4), w, h + 0.8, boxstyle="round,pad=0,rounding_size=1.3", facecolor=RED_MID, edgecolor="#8E1216", lw=0.6, zorder=3)
        )
        ax.fill([x, x + 1.2, x + 1.2, x], [y - 0.4, y - 0.4, y + h + 0.4, y + h + 0.4], color=RED_MID, zorder=4)
        ax.add_patch(Circle((x + w * 0.6, y + h / 2), 1.6, facecolor=RED_GLOW, edgecolor="none", alpha=0.8, zorder=5))

    y = 22
    h = 9
    drawers = [mini_tip, lambda x, y, w, h: mini_body(x, y, w, h, male=True), lambda x, y, w, h: mini_body(x, y, w, h, female=True), mini_ferrule, mini_cap]
    for x, w, item, draw in zip(positions, widths, items, drawers):
        draw(x, y, w, h)
        ax.text(x + w / 2, y - 2.2, item["name"], ha="center", va="top", fontsize=8.2, fontweight="700", color=INK)
        ax.text(x + w / 2, y - 5.0, item["color_name"], ha="center", va="top", fontsize=7.4, color=MUTED)
        ax.text(x + w / 2, y - 7.6, item["sub"], ha="center", va="top", fontsize=6.6, color=MUTED)

    # numrering
    for i, (x, w) in enumerate(zip(positions, widths), 1):
        ax.add_patch(Circle((x + w / 2, y + h + 2.2), 1.35, facecolor=INK, edgecolor="none", zorder=6, clip_on=False))
        ax.text(x + w / 2, y + h + 2.2, str(i), ha="center", va="center", fontsize=7, color="white", fontweight="700", zorder=7, clip_on=False)

    # skrivriktning / noter
    notes = (
        "Utskrift, Bambu Lab P2S  ·  0,4 mm munstycke  ·  texturerad PEI\n"
        "•  Kropp A och B skrivs stående (hex-ände mot plattan). Höjd ca 210 mm — under 256 mm bygghöjd.\n"
        "•  Spetsen skrivs med den vågiga basen mot plattan (texturen göms i skarven). Hylsa och kåpa stående.\n"
        "•  Vågig skarv: kropp A bär den gula vågkanten (flikar på plattornas mitt); spetsens bas är spegelvänd och passar mot den.\n"
        "•  Hylsan pressas över en hals på kropp B så bandet kan vara svart mot gul kropp.\n"
        "•  Lampkåpan i rött med 12 V LED — gärna genomskinlig/frostad PETG, eller tunna väggar i PLA.\n"
        "•  Spetshål Ø5,2 mm med dragavlastning (mät kabeln, justera). Kanal Ø9 mm så kabeln är lätt att trä."
    )
    ax.text(2, 10.8, notes, ha="left", va="top", fontsize=6.7, color=INK, linespacing=1.38, clip_on=False)

    ax.set_xlim(0, 100)
    ax.set_ylim(-2, 36)
    ax.axis("off")


def paint_title(ax):
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.text(
        0.0,
        0.62,
        "Lysande blyertspenna",
        fontsize=22,
        fontweight="700",
        color=INK,
        va="center",
        ha="left",
        fontfamily="DejaVu Sans",
        clip_on=False,
    )
    ax.text(
        0.0,
        0.14,
        "Konceptskiss  ·  3D-utskrivbar jättepenna  ·  endast gult, svart och rött filament",
        fontsize=10,
        color=MUTED,
        va="center",
        ha="left",
        clip_on=False,
    )
    # höger meta
    ax.text(
        1.0,
        0.62,
        "Bambu Lab P2S",
        fontsize=10,
        fontweight="700",
        color=INK,
        va="center",
        ha="right",
        clip_on=False,
    )
    ax.text(
        1.0,
        0.18,
        "0,4 mm munstycke  ·  texturerad PEI  ·  mått i millimeter",
        fontsize=8.5,
        color=MUTED,
        va="center",
        ha="right",
        clip_on=False,
    )
    ax.plot([0, 1], [0.0, 0.0], color=INK, lw=1.1, clip_on=False, transform=ax.transAxes)


def paint_footer(ax):
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.plot([0, 1], [1.0, 1.0], color=RULE, lw=0.8, clip_on=False, transform=ax.transAxes)
    ax.text(
        0.0,
        0.55,
        "Föreslagna mått  ·  500 mm total längd  ·  30 mm över plattor  ·  kanal Ø9 mm  ·  spetshål Ø5,2 mm (mät kabeln, justera)  ·  kropp delad i två sektioner (P2S 256 mm).",
        fontsize=7.4,
        color=MUTED,
        va="center",
        ha="left",
        clip_on=False,
    )
    ax.text(
        0.0,
        0.12,
        "12 V  ·  tvåledare Ø ca 5 mm  ·  12 V LED i kåpan  ·  dragavlastning i spetsen.    Öppet: exakt kabel/kontakt och uppmätt Ø?  typ av 12 V LED och strömkälla?  genomskinlig kåpa?",
        fontsize=7.6,
        color=INK,
        va="center",
        ha="left",
        clip_on=False,
        fontweight="regular",
    )


def add_card(fig, ax):
    """Ljus bakgrundspanel bakom varje sektion."""
    # handled via figure facecolor + axes facecolor
    ax.set_facecolor(CARD)


def main():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "axes.edgecolor": INK,
            "figure.facecolor": BG,
            "savefig.facecolor": BG,
            "savefig.edgecolor": BG,
            "axes.linewidth": 0,
        }
    )

    fig = plt.figure(figsize=(16, 20.6), dpi=100)
    gs = fig.add_gridspec(
        6,
        6,
        height_ratios=[0.72, 3.00, 3.10, 2.90, 3.55, 0.58],
        hspace=0.24,
        wspace=0.22,
        left=0.045,
        right=0.97,
        top=0.975,
        bottom=0.018,
    )

    ax_title = fig.add_subplot(gs[0, :])
    ax_side = fig.add_subplot(gs[1, :])
    ax_cut = fig.add_subplot(gs[2, :])
    ax_end = fig.add_subplot(gs[3, 0:2])
    ax_detail = fig.add_subplot(gs[3, 2:4])
    ax_snap = fig.add_subplot(gs[3, 4:6])
    ax_parts = fig.add_subplot(gs[4, :])
    ax_foot = fig.add_subplot(gs[5, :])

    for ax in (ax_title, ax_side, ax_cut, ax_end, ax_detail, ax_snap, ax_parts, ax_foot):
        add_card(fig, ax)

    paint_title(ax_title)
    paint_side(ax_side)
    paint_cutaway(ax_cut)
    paint_endview(ax_end)
    paint_scallop_detail(ax_detail)
    paint_snap(ax_snap)
    paint_parts(ax_parts)
    paint_footer(ax_foot)

    # tunn yttre ram
    fig.patches.extend(
        [
            mpatches.Rectangle(
                (0.012, 0.008),
                0.976,
                0.984,
                fill=False,
                edgecolor="#D4CDBF",
                lw=0.8,
                transform=fig.transFigure,
                zorder=0,
            )
        ]
    )

    fig.savefig(OUT, dpi=100, facecolor=fig.get_facecolor())
    # också en lite skarpare kopia om vi vill — huvudfilen ska vara ~1600 px bred
    print(f"Wrote {OUT}  size={OUT.stat().st_size}  px={fig.get_size_inches() * fig.dpi}")
    plt.close(fig)


if __name__ == "__main__":
    main()
