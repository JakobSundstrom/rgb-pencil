#!/usr/bin/env python3
"""Kopplingsschema v4.1 för den lysande pennan (efter Rättarens granskning v4).

v4: S-M1 2x100 uF + 100 nF på 1N4001:s katod (ringsidan), S-M2 PTC 0,5 A/15 V (Littelfuse 1206L050/15),
S-M3 TVS SMAJ5.0A skena->GND efter PTC:n, EC11 direkt (plan B, interna pull-ups).


v3: ingen 74AHCT125. 1N4001 i serie i ringens +5 V (ca 4,3 V till ringen, VIH ca 3,0 V),
GPIO10 – 330 Ω – DIN direkt. 1N5819 kvar på ESP:ns 5V.


Ändringar mot v1: Schottky 1N5819/SS14 till ESP32:ns 5V (USB-C + extern 5 V samtidigt),
ringen matas direkt från adapterskenan, 74AHCT125 nivåomvandlare på DIN
(alternativ: 1N4001 i ringens +5 V), 2x100 uF + 100 nF i facket och 100 nF vid ringen.
Återanvänder stil och hjälpfunktioner från make_kopplingsschema.py.
"""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import make_kopplingsschema as K
from make_kopplingsschema import (rounded, text, wire, halo_dot, arrow_line, euro_plug, electrolytic, ceramic,
                                  draw_led_ring, draw_encoder_knob, pad, F_REG, F_MED, F_SEM, F_BLD, F_ITA,
                                  M_BLD, M_MED, BG, INK, INK_SOFT, PAPER, INNER, INNER_EDGE,
                                  C_5V, C_GND, C_3V3, C_DIN, C_CLK, C_DT, C_SW)

OUT = (Path(__file__).resolve().parents[1] / "kopplingsschema_v4_1.png")
C_5VESP = "#E11D48"


def bridge(ax, x, y, horizontal=False):
    """White halo so a crossing reads as 'no connection'."""
    if horizontal:
        ax.plot([x - 0.12, x + 0.12], [y, y], color=PAPER, lw=7, zorder=5.5, solid_capstyle="butt")
    else:
        ax.plot([x, x], [y - 0.12, y + 0.12], color=PAPER, lw=7, zorder=5.5, solid_capstyle="butt")


def diode_v(ax, x, ytop, ybot, color, label=None, label_dx=0.18, ym=None):
    """Vertical diode, anode at top, cathode (bar) at bottom."""
    ym = (ytop + ybot) / 2 if ym is None else ym
    h, w = 0.16, 0.15
    wire(ax, [(x, ytop), (x, ym + h)], color, lw=2.0)
    wire(ax, [(x, ym - h), (x, ybot)], color, lw=2.0)
    ax.add_patch(Polygon([(x - w, ym + h), (x + w, ym + h), (x, ym - h + 0.02)], closed=True, fc=INK, ec=INK, zorder=8))
    ax.plot([x - w, x + w], [ym - h, ym - h], color=INK, lw=2.0, zorder=8)
    if label:
        text(ax, x + label_dx, ym + 0.08, label[0], F_BLD(7.2), va="center")
        text(ax, x + label_dx, ym - 0.12, label[1], F_REG(6.4), color=INK_SOFT, va="center")


def resistor_h(ax, x0, x1, y, color, label):
    wire(ax, [(x0, y), (x0 + 0.12, y)], color, lw=2.0)
    wire(ax, [(x1 - 0.12, y), (x1, y)], color, lw=2.0)
    rounded(ax, x0 + 0.12, y - 0.11, x1 - x0 - 0.24, 0.22, r=0.03, fc="#FAFAF9", ec=color, lw=1.3, z=7)
    text(ax, (x0 + x1) / 2, y, label, F_BLD(6.8), color=color, ha="center", z=9)


def draw():
    W, H = 18.0, 13.2
    fig = plt.figure(figsize=(W, H), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    text(ax, 0.42, 12.78, "Kopplingsschema v4.1", F_BLD(24))
    text(ax, 0.44, 12.40, "Lysande penna  ·  RGB  ·  ENDAST 5 V  ·  efter Rättarens granskning v4  ·  inga elkondensatorer före dioderna", F_MED(11), color=INK_SOFT)
    leg = [("5 V (adapter)", C_5V), ("5 V efter diod", C_5VESP), ("3,3 V", C_3V3), ("GND", C_GND),
           ("Data (DIN)", C_DIN), ("CLK", C_CLK), ("DT", C_DT), ("SW", C_SW)]
    lx = 8.2
    for lab, col in leg:
        ax.plot([lx, lx + 0.30], [12.70, 12.70], color=col, lw=2.6, solid_capstyle="round")
        text(ax, lx + 0.38, 12.70, lab, F_MED(7.6)); lx += 1.22

    # ---- external chain
    ey, eh = 10.55, 0.95
    ext = [(0.42, 2.6, "Vägguttag", "230 V AC"),
           (3.55, 4.1, "LEYF nätadapter 5 V 2 A", "5,5 × 2,1 mm  ·  mitten = +  ·  dekal ENDAST 5 V"),
           (8.20, 4.0, "InLine DC-förlängning 1 m", "Välj 1 m  ·  klipp, honkontakten utanför spetsen"),
           (12.75, 4.85, "Genom spetsen (Ø3,85, R1,2-rundning)", "Buntband som stopp vid z ca 420  ·  epoxi i utvidgningen")]
    for x, w, t, s in ext:
        rounded(ax, x, ey, w, eh, r=0.10, fc=PAPER, ec=INK, lw=1.0)
        text(ax, x + 0.16, ey + eh - 0.32, t, F_SEM(9.8)); text(ax, x + 0.16, ey + 0.28, s, F_REG(7.2), color=INK_SOFT)
    euro_plug(ax, 2.6, ey + eh / 2)
    for (x0, w0, *_), (x1, *_r) in zip(ext[:-1], ext[1:]):
        arrow_line(ax, x0 + w0 + 0.04, ey + eh / 2, x1 - 0.04, ey + eh / 2)

    # ---- inner panel
    ix, iy, iw, ih = 0.42, 4.45, 17.16, 5.85
    rounded(ax, ix, iy, iw, ih, r=0.14, fc=INNER, ec=INNER_EDGE, lw=1.0, z=1)
    text(ax, ix + 0.20, iy + ih - 0.22, "Inuti pennan  ·  elektronikfacket i toppen av kropp B + hylsan", F_SEM(10.2))

    YG, Y5 = 9.62, 9.25          # GND rail above, 5V rail below
    RL, RR = 0.95, 17.05
    wire(ax, [(RL, YG), (RR, YG)], C_GND, lw=2.4)
    wire(ax, [(RL, Y5), (RR, Y5)], C_5V, lw=2.4)
    text(ax, RR + 0.08, YG, "GND", M_BLD(6.6), color=C_GND); text(ax, RR + 0.08, Y5, "5 V", M_BLD(6.6), color=C_5V)

    # DC in (from the cable)
    dx, dy, dw, dh = 0.70, 7.55, 2.25, 1.05
    rounded(ax, dx, dy, dw, dh, r=0.08, fc=PAPER, ec=INK, lw=1.0, z=3)
    text(ax, dx + 0.12, dy + dh - 0.22, "DC-kabeln in", F_SEM(8.4)); text(ax, dx + 0.12, dy + 0.18, "lödas direkt", F_REG(6.8), color=INK_SOFT)
    pad(ax, dx + 0.14, dy + 0.52, 0.70, 0.26, "+5V", C_5V); pad(ax, dx + 1.20, dy + 0.52, 0.80, 0.26, "GND", C_GND)
    arrow_line(ax, 15.2, ey - 0.02, 15.2, ey - 0.02)  # no-op anchor
    # safety: PTC 0.5 A (hold) in DC+ right after the cable
    xp = dx + 0.49
    wire(ax, [(xp, dy + 0.65), (xp, 8.78)], C_5V); wire(ax, [(xp, 9.08), (xp, Y5)], C_5V); halo_dot(ax, xp, Y5, C_5V)
    rounded(ax, xp - 0.09, 8.78, 0.18, 0.30, r=0.02, fc="#FDE68A", ec=INK, lw=1.0, z=8)
    ax.plot([xp - 0.16, xp + 0.16], [8.80, 9.06], color=INK, lw=0.9, zorder=9)
    text(ax, xp + 0.20, 8.99, "PTC 0,5 A / 72 V", F_BLD(6.6))
    text(ax, xp + 0.20, 8.82, "Littelfuse RXEF050, i hylsans ficka", F_REG(5.8), color=INK_SOFT)
    wire(ax, [(dx + 1.60, dy + 0.65), (dx + 1.60, YG)], C_GND); bridge(ax, dx + 1.60, Y5); halo_dot(ax, dx + 1.60, YG, C_GND)

    # v4 (S-M3): TVS from the rail (after the PTC) to GND
    cx0 = 3.25
    rounded(ax, cx0, 6.05, 1.75, 2.55, r=0.08, fc=PAPER, ec=INK, lw=0.9, z=3)
    text(ax, cx0 + 0.12, 8.40, "Överspänning", F_SEM(8.0)); text(ax, cx0 + 0.12, 8.18, "efter PTC:n", F_REG(6.6), color=INK_SOFT)
    xt = cx0 + 0.85
    # vertical TVS: anode (top) to GND, cathode (bar, bottom) to the 5 V rail
    ax.add_patch(Polygon([(xt - 0.15, 7.42 + 0.16), (xt + 0.15, 7.42 + 0.16), (xt, 7.42 - 0.14)], closed=True, fc=INK, ec=INK, zorder=8))
    ax.plot([xt - 0.15, xt + 0.15], [7.42 - 0.16, 7.42 - 0.16], color=INK, lw=2.0, zorder=8)
    ax.plot([xt - 0.15, xt - 0.21], [7.42 - 0.16, 7.42 - 0.10], color=INK, lw=2.0, zorder=8)
    ax.plot([xt + 0.15, xt + 0.21], [7.42 - 0.16, 7.42 - 0.22], color=INK, lw=2.0, zorder=8)
    # anode wire up to GND rail (bridging the 5 V rail), cathode wire to the 5 V rail via a dog-leg
    wire(ax, [(xt, 7.58), (xt, 8.0), (cx0 + 1.45, 8.0), (cx0 + 1.45, YG)], C_GND, lw=1.6)
    bridge(ax, cx0 + 1.45, Y5); halo_dot(ax, cx0 + 1.45, YG, C_GND)
    wire(ax, [(xt, 7.26), (xt, 6.85), (cx0 + 0.25, 6.85), (cx0 + 0.25, Y5)], C_5V, lw=1.6); halo_dot(ax, cx0 + 0.25, Y5, C_5V)
    text(ax, xt + 0.25, 7.50, "TVS", F_BLD(7.0)); text(ax, xt + 0.25, 7.30, "1N5908", F_BLD(6.4))
    text(ax, cx0 + 0.12, 6.50, "katod (band) = +5 V", F_REG(5.8), color=INK_SOFT)
    text(ax, cx0 + 0.12, 6.30, "katod lödd på PTC-benet max 5 mm", F_REG(5.8), color="#9A3412")
    # ESP32-C3 SuperMini
    ex, eyy, ew, ehh = 5.55, 5.00, 2.75, 3.55
    rounded(ax, ex, eyy, ew, ehh, r=0.10, fc=PAPER, ec=INK, lw=1.2, z=3)
    ax.add_patch(Rectangle((ex, eyy + ehh - 0.06), ew, 0.06, fc=INK, lw=0, zorder=4))
    text(ax, ex + 0.14, 7.25, "ESP32-C3", F_SEM(9.6))
    text(ax, ex + 0.14, 7.02, "SuperMini", F_SEM(9.6))
    text(ax, ex + 0.14, 6.78, "22,5 × 18 mm", F_REG(6.4), color=INK_SOFT)
    text(ax, ex + 0.14, 6.58, "USB-C uppåt", F_REG(6.4), color=INK_SOFT)
    pad(ax, ex + 0.14, eyy + ehh - 0.30, 0.70, 0.26, "5V", C_5VESP)
    pad(ax, ex + 1.00, eyy + ehh - 0.30, 0.80, 0.26, "GND", C_GND)
    x5 = ex + 0.49; xg = ex + 1.40
    diode_v(ax, x5, Y5, eyy + ehh - 0.17, C_5VESP, ("1N5819", "katod ned"), label_dx=0.20, ym=8.90)
    halo_dot(ax, x5, Y5, C_5V)
    wire(ax, [(xg, eyy + ehh - 0.17), (xg, YG)], C_GND); bridge(ax, xg, Y5); halo_dot(ax, xg, YG, C_GND)
    pins = [("GPIO10", 7.80, C_DIN), ("GPIO5", 6.40, C_CLK), ("GPIO6", 6.00, C_DT),
            ("GPIO7", 5.60, C_SW), ("GND", 5.20, C_GND)]
    for name, y, col in pins:
        pad(ax, ex + ew - 1.05, y, 0.95, 0.26, name, col)
    text(ax, ex + 0.14, 5.90, "USB-C och extern 5 V", F_MED(6.6), color="#9A3412")
    text(ax, ex + 0.14, 5.70, "samtidigt är OK tack", F_REG(6.4), color="#9A3412")
    text(ax, ex + 0.14, 5.50, "vare Schottkydioden.", F_REG(6.4), color="#9A3412")

    # v3: direct data line, 330 Ω close to the ring
    wire(ax, [(ex + ew - 0.10, 7.80), (10.40, 7.80)], C_DIN)
    resistor_h(ax, 10.40, 11.60, 7.80, C_DIN, "330 Ω")
    wire(ax, [(11.60, 7.80), (12.95, 7.80)], C_DIN)
    text(ax, 11.00, 7.55, "3,3 V-data direkt", F_REG(6.0), color=INK_SOFT, ha="center")

    # LED ring
    rx, ry, rw, rh = 13.25, 7.25, 3.85, 1.55
    rounded(ax, rx, ry, rw, rh, r=0.10, fc=PAPER, ec=INK, lw=1.1, z=3)
    text(ax, rx + 0.14, ry + rh - 0.22, "WS2812-ring", F_SEM(8.8))
    text(ax, rx + 0.14, ry + rh - 0.42, "CUQI 8 LED", F_REG(6.4), color=INK_SOFT)
    text(ax, rx + 0.95, 7.45, "+5V via 1N4001 (ca 3,8–4,1 V)", F_REG(5.8), color=INK_SOFT)
    pad(ax, rx + 0.14, 7.80, 0.70, 0.26, "DIN", C_DIN)
    wire(ax, [(12.95, 7.80), (rx + 0.14, 7.80)], C_DIN)
    
    draw_led_ring(ax, rx + rw - 0.55, ry + rh / 2 - 0.05, r=0.50)
    x5r, xgr = rx + 1.75, rx + 2.45
    pad(ax, x5r - 0.30, ry + rh - 0.55, 0.60, 0.22, "+5V", C_5V, ha_text="center")
    pad(ax, xgr - 0.30, ry + rh - 0.55, 0.60, 0.22, "GND", C_GND, ha_text="center")
    diode_v(ax, x5r, Y5, ry + rh - 0.44, C_5VESP, ("1N4001", "katod mot ring"), label_dx=-1.32, ym=9.00)
    halo_dot(ax, x5r, Y5, C_5V)
    wire(ax, [(xgr, ry + rh - 0.44), (xgr, YG)], C_GND); bridge(ax, xgr, Y5); halo_dot(ax, xgr, YG, C_GND)
    cl, cr = ceramic(ax, (x5r + xgr) / 2, 8.62, 0.75, horizontal=True)
    wire(ax, [(x5r, 8.62), cl], INK, lw=1.2); wire(ax, [cr, (xgr, 8.62)], INK, lw=1.2)
    text(ax, xgr + 0.12, 8.62, "100 nF vid ringen", F_REG(5.6), color=INK_SOFT)
    # v4 (S-M1): 2 x 100 uF + 100 nF on the 1N4001 cathode (ring side) — never ahead of a diode
    bx0, by0 = 10.05, 8.12
    rounded(ax, bx0, by0, 2.75, 0.98, r=0.06, fc=PAPER, ec=INK, lw=0.9, z=3)
    q1, n1 = electrolytic(ax, bx0 + 0.35, by0 + 0.50, 0.55)
    q2, n2 = electrolytic(ax, bx0 + 0.80, by0 + 0.50, 0.55)
    qc, nc = ceramic(ax, bx0 + 1.20, by0 + 0.50, 0.50)
    text(ax, bx0 + 1.42, by0 + 0.72, "2×100 µF 35 V", F_BLD(6.0)); text(ax, bx0 + 1.42, by0 + 0.52, "+ 100 nF", F_BLD(6.0))
    text(ax, bx0 + 1.42, by0 + 0.30, "på 1N4001:s katod", F_REG(5.6), color="#9A3412")
    ytp = by0 + 0.88
    wire(ax, [q1, (q1[0], ytp), (qc[0], ytp), qc], C_5VESP, lw=1.4); wire(ax, [q2, (q2[0], ytp)], C_5VESP, lw=1.4)
    ybt = by0 + 0.10
    wire(ax, [n1, (n1[0], ybt), (nc[0], ybt), nc], C_GND, lw=1.4); wire(ax, [n2, (n2[0], ybt)], C_GND, lw=1.4)
    # + to the ring side of the 1N4001 (cathode node), GND up to the GND rail
    wire(ax, [(qc[0], ytp), (12.95, ytp), (12.95, 8.75), (x5r, 8.75)], C_5VESP, lw=1.4); halo_dot(ax, x5r, 8.75, C_5VESP)
    wire(ax, [(bx0 + 0.12, ybt), (bx0 + 0.12, ybt + 0.0)], C_GND, lw=1.4)
    wire(ax, [(n1[0], ybt), (bx0 + 0.12, ybt), (bx0 + 0.12, YG)], C_GND, lw=1.4)
    bridge(ax, bx0 + 0.12, Y5); halo_dot(ax, bx0 + 0.12, YG, C_GND)

    # Encoder (v4 plan B: bare EC11, internal pull-ups)
    nx, ny, nw, nh = 13.25, 4.85, 3.85, 2.20
    rounded(ax, nx, ny, nw, nh, r=0.10, fc=PAPER, ec=INK, lw=1.1, z=3)
    text(ax, nx + 2.05, ny + nh - 0.22, "EC11 i hylsan", F_SEM(8.6))
    text(ax, nx + 2.05, ny + nh - 0.42, "loss från KY-040-kortet", F_REG(6.2), color=INK_SOFT)
    text(ax, nx + 2.05, ny + nh - 0.60, "pull-up i ESP (+10 kΩ rek.)", F_REG(6.2), color=INK_SOFT)
    epads = [("A", 6.40, C_CLK, "kvadratur A"), ("B", 6.00, C_DT, "kvadratur B"),
             ("SW", 5.60, C_SW, "tryck = av/på"), ("C/SW2", 5.20, C_GND, "mittben + knappben")]
    for name, y, col, desc in epads:
        pad(ax, nx + 0.14, y, 0.70, 0.26, name, col)
        text(ax, nx + 0.94, y, desc, F_REG(6.0), color=INK_SOFT)
        wire(ax, [(ex + ew - 0.10, y), (nx + 0.14, y)], col)
    draw_encoder_knob(ax, nx + nw - 0.65, ny + 0.75, r=0.36)
    text(ax, nx + nw - 0.65, ny + 0.22, "vrid = färg", F_REG(6.0), color=INK_SOFT, ha="center")

    # level note
    bx = 9.15
    rounded(ax, bx, 4.62, 3.85, 0.48, r=0.06, fc="#F1F5F9", ec="#94A3B8", lw=0.9, z=2, ls="--")
    text(ax, bx + 0.12, 4.97, "Varför 1N4001: ringen får ca 3,8–4,1 V (PTC + 1N4001 + kabel)", F_SEM(6.2), color="#334155")
    text(ax, bx + 0.12, 4.75, "VIH = 0,7 × 4,3 ca 3,0 V < 3,3 V. Fel polaritet: båda dioderna spärrar.", F_REG(6.0), color="#475569")

    # ---- bottom: pin table + notes
    tx, ty, tw, th = 0.42, 0.40, 8.55, 3.80
    rounded(ax, tx, ty, tw, th, r=0.12, fc=PAPER, ec=INNER_EDGE, lw=1.0)
    text(ax, tx + 0.22, ty + th - 0.28, "Pinntabell", F_SEM(11))
    rows = [("Funktion", "ESP32-C3", "Ansluts till", "Anmärkning"),
            ("5 V in", "5V (via 1N5819)", "DC+ – RXEF050 – skena", "TVS skena–GND"),
            ("Ringens matning", "–", "Skenan – 1N4001 – ring +5V", "ringen (katod) mot ringen"),
            ("Jord", "GND", "Alla", "gemensam jord"),
            ("LED-data", "GPIO10", "330 Ω – DIN", "3,3 V-nivå räcker"),
            ("Encoder A / B", "GPIO5 / GPIO6", "EC11 A / B (C till GND)", "INPUT_PULLUP, avbrott"),
            ("Knapp", "GPIO7", "EC11 SW (andra benet GND)", "INPUT_PULLUP"),
            ("Avkoppling", "–", "2×100 µF + 100 nF på 1N4001-katod", "+100 nF vid ringen"),
            ("Överspänning", "–", "1N5908 skena–GND", "band mot +5 V")]
    cols = [tx + 0.22, tx + 1.75, tx + 3.25, tx + 6.55]
    for i, r in enumerate(rows):
        y = ty + th - 0.66 - i * 0.33
        if i == 0:
            ax.add_patch(Rectangle((tx + 0.12, y - 0.15), tw - 0.24, 0.30, fc="#EFE8DA", lw=0, zorder=2))
        for c, s in zip(cols, r):
            text(ax, c, y, s, (F_SEM(7.0) if i == 0 else (M_BLD(6.6) if c == cols[1] else F_REG(6.8))))

    nx2, nw2 = 9.20, 8.38
    rounded(ax, nx2, ty, nw2, th, r=0.12, fc=PAPER, ec=INNER_EDGE, lw=1.0)
    text(ax, nx2 + 0.22, ty + th - 0.28, "Att tänka på (firmware och bygge)", F_SEM(11))
    notes = [
        "Firmware: firmware/penna_rgb (Arduino + FastLED). Gräns 200 mA sätts före",
        "   första show(), radio av, watchdog, temp.gräns 70/80 °C, timer 3 h, NVS efter 5 s vila.",
        "Firmwaregränsen är komfort, inte skydd. Skyddet är RXEF050 + 1N5908 i hårdvaran.",
        "ENDAST 5 V-adapter. 12 V: 1N5908 klampar 6,0–7,6 V, värmer PTC:n som löser ut (prov C9.5).",
        "Inga elko före dioderna. Fel polaritet: TVS leder framåt, PTC:n löser ut max 6 s.",
        "PTC liggande + TVS stående ihop i hylsans ficka (z 452,5–456), kapton. Inget i PLA-spetsen.",
        "Krymp över hela 1N4001. Rek.: 10 kΩ A/B/SW till 3V3, 100 kΩ DIN–GND. 30 AWG silikon OK.",
        "Mät adapterns polaritet (mitten +) innan lödning. Undvik GPIO2/8/9 (strapping).",
        "Schottkydioden gör att USB-C (programmering) och adaptern kan sitta i samtidigt.",
        "Trä ringens trådar genom hylsans kanal INNAN de löds. Padsen mot ±Y (kanalerna), inte mot skruvarna.",
    ]
    for i, s in enumerate(notes):
        text(ax, nx2 + 0.25, ty + th - 0.62 - i * 0.30, s, F_REG(6.9))

    fig.savefig(OUT, dpi=150, facecolor=BG)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    K.ensure_fonts()
    draw()
