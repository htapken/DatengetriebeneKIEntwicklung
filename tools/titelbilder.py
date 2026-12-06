"""Erzeugt die elf Titelbilder (eigene Illustrationen, 1128 x 752 px) für die Titel- und Abschnittsfolien.
Aufruf: python tools/titelbilder.py vorlesung/bilder"""
import sys, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, FancyArrowPatch

NAVY, CY, OR, GR, LT, GN, RD = '#1F3864', '#00B0F0', '#E08A00', '#8A98A5', '#E6F5FD', '#2E9E6B', '#C0392B'
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
rng = np.random.default_rng(5)


def canvas():
    fig = plt.figure(figsize=(11.28, 7.52), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 112.8); ax.set_ylim(0, 75.2); ax.axis('off')
    ax.add_patch(Rectangle((0, 0), 112.8, 75.2, color='white'))
    ax.add_patch(Rectangle((0, 0), 112.8, 75.2, color=LT, alpha=.55))
    return fig, ax


def save(fig, nr):
    fig.savefig(os.path.join(OUT, f'titel_vl{nr:02d}.png'), dpi=100)
    plt.close(fig)


def box(ax, x, y, w, h, fc=NAVY, ec=None, r=1.2, **kw):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec or fc, lw=kw.pop('lw', 1.5), **kw))


def txt(ax, x, y, s, size=18, color='white', weight='bold', ha='center', va='center', **kw):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, **{'family': 'Liberation Sans', **kw})


def wave(ax, x0, x1, y0, amp, f, n=400, color=NAVY, lw=3, noise=0):
    x = np.linspace(x0, x1, n); y = y0 + amp * np.sin(2 * np.pi * f * (x - x0) / (x1 - x0)) + noise * rng.standard_normal(n)
    ax.plot(x, y, color=color, lw=lw, solid_capstyle='round'); return x, y


def t01():  # Messsignal, Abtastung, Metadaten
    fig, ax = canvas()
    x, y = wave(ax, 6, 106, 45, 14, 3, 600, GR, 2.5)
    xs = np.linspace(6, 106, 31); ys = 45 + 14 * np.sin(2 * np.pi * 3 * (xs - 6) / 100)
    ax.vlines(xs, 45, ys, color=CY, lw=2); ax.scatter(xs, ys, s=60, color=CY, zorder=5)
    ax.step(xs, 20 + (ys - 45) * .45, where='mid', color=NAVY, lw=3)
    for i, lab in enumerate(['Sensor', 'Wandler', 'Daten + Metadaten']):
        box(ax, 8 + i * 34, 4, 30, 9, NAVY if i < 2 else OR); txt(ax, 23 + i * 34, 8.5, lab, 20)
        if i < 2: ax.add_patch(FancyArrowPatch((38.5 + i * 34, 8.5), (41.5 + i * 34, 8.5), arrowstyle='-|>', mutation_scale=25, color=GR, lw=3))
    txt(ax, 56, 68, 'Abtastung · Auflösung · Zeitbasis', 24, NAVY); save(fig, 1)


def t02():  # relationales Modell
    fig, ax = canvas()
    tabs = [('antrieb', ['id', 'name', 'typ'], 8, 49), ('sensor', ['id', 'antrieb_id', 'art', 'fs_hz'], 42, 49), ('messwert', ['sensor_id', 'zeit', 'wert'], 76, 49)]
    for nm, cols, x, y in tabs:
        box(ax, x, y, 28, 9, NAVY); txt(ax, x + 14, y + 4.5, nm, 22)
        for i, c in enumerate(cols):
            box(ax, x, y - 7.5 * (i + 1), 28, 7.5, 'white', NAVY, r=.1, lw=1.5)
            txt(ax, x + 3, y - 7.5 * i - 3.8, ('🔑 ' if False else '') + c, 18, NAVY, 'normal', ha='left')
    for (a, b) in ((36, 42), (70, 76)):
        ax.add_patch(FancyArrowPatch((a, 45), (b, 45), arrowstyle='-|>', mutation_scale=28, color=OR, lw=3.5, connectionstyle='arc3,rad=0'))
    txt(ax, 56, 69, 'SELECT … JOIN … GROUP BY', 28, NAVY, family='monospace')
    for i in range(5):
        ax.add_patch(Rectangle((8 + i * 20, 5), 18, 7, fc='white', ec=CY, lw=2)); txt(ax, 17 + i * 20, 8.5, f'{rng.uniform(4, 6):.2f} A', 15, NAVY, 'normal')
    save(fig, 2)


def t03():  # Zeitreihen-Partitionen und Sharding
    fig, ax = canvas()
    for k in range(5):
        x = 6 + k * 20.5
        box(ax, x, 22, 18, 36, 'white', NAVY, r=1.5, lw=2.5)
        box(ax, x, 52, 18, 6, NAVY if k < 4 else OR, r=1.2); txt(ax, x + 9, 55, f'Chunk {k + 1}', 15)
        xx = np.linspace(x + 1.5, x + 16.5, 60); ax.plot(xx, 38 + 6 * np.sin((xx - x) * .9 + k) + rng.standard_normal(60) * .6, color=CY, lw=2)
    ax.annotate('', xy=(106, 15), xytext=(6, 15), arrowprops=dict(arrowstyle='-|>', color=GR, lw=3)); txt(ax, 56, 10.5, 'Zeit', 20, GR)
    for i, nm in enumerate(['Knoten A', 'Knoten B', 'Knoten C']):
        box(ax, 12 + i * 33, 62, 28, 8, NAVY if i != 1 else CY); txt(ax, 26 + i * 33, 66, nm, 18)
    save(fig, 3)


def t04():  # Integration: Zeitversatz, Ausreißer
    fig, ax = canvas()
    t = np.linspace(0, 1, 400)
    a = 52 + 6 * np.sin(2 * np.pi * 4 * t); b = 52 + 6 * np.sin(2 * np.pi * 4 * (t - .06)) + .5 * rng.standard_normal(400)
    ax.plot(6 + 46 * t, a + 8, color=NAVY, lw=3); ax.plot(6 + 46 * t, b - 6, color=OR, lw=3)
    ax.annotate('', xy=(30, 58), xytext=(30, 47), arrowprops=dict(arrowstyle='<|-|>', color=RD, lw=2.5)); txt(ax, 38, 52.5, 'Versatz', 16, RD)
    ax.add_patch(FancyArrowPatch((55, 52), (65, 52), arrowstyle='-|>', mutation_scale=40, color=GR, lw=4))
    x = 6 + 46 * t + 54
    c = 46 + 6 * np.sin(2 * np.pi * 4 * t) + .4 * rng.standard_normal(400); c[[90, 210, 300]] += [16, -15, 17]
    ax.plot(x, c + 6, color=CY, lw=2.5); ax.scatter(x[[90, 210, 300]], c[[90, 210, 300]] + 6, s=140, fc='none', ec=RD, lw=3)
    for i, lab in enumerate(['Einheiten', 'Zeitbasis', 'Fehlwerte', 'Validierung']):
        box(ax, 6 + i * 26, 6, 24, 8, NAVY); txt(ax, 18 + i * 26, 10, lab, 17)
    txt(ax, 56, 69, 'Zusammenführen · Bereinigen · Prüfen', 24, NAVY); save(fig, 4)


def t05():  # Lake / Warehouse / Ledger
    fig, ax = canvas()
    for i, (lab, col) in enumerate([('Bronze\nRohdaten', '#B87333'), ('Silber\nbereinigt', GR), ('Gold\nanalysebereit', '#D4AF37')]):
        x = 6 + i * 36
        box(ax, x, 26, 30, 28, col, r=3); txt(ax, x + 15, 40, lab, 22)
        for j in range(3):
            ax.add_patch(Rectangle((x + 4 + j * 8.5, 29), 7, 4 + j * 1.5, fc='white', alpha=.8))
        if i < 2: ax.add_patch(FancyArrowPatch((x + 31, 40), (x + 35, 40), arrowstyle='-|>', mutation_scale=30, color=NAVY, lw=4))
    for k in range(6):
        box(ax, 8 + k * 17, 6, 14, 10, NAVY if k % 2 == 0 else CY, r=1.5); txt(ax, 15 + k * 17, 11, f'#{k + 1}', 17)
        if k < 5: ax.plot([22 + k * 17, 25 + k * 17], [11, 11], color=OR, lw=4)
    txt(ax, 56, 66, 'Warehouse · Lake · Datenräume · Ledger', 24, NAVY); save(fig, 5)


def t06():  # Spektrogramm + Spektrum + PCA
    fig, ax = canvas()
    ia = fig.add_axes([.06, .38, .5, .48]); tt = np.linspace(0, 6, 300); ff = np.linspace(0, 12, 200)
    Z = np.exp(-((ff[:, None] - (2 + 1.4 * tt[None, :])) ** 2) / .5) + .5 * np.exp(-((ff[:, None] - (4 + 2.8 * tt[None, :]) % 12) ** 2) / .5) + .08 * rng.random((200, 300))
    ia.imshow(Z, origin='lower', aspect='auto', cmap='Blues', extent=[0, 6, 0, 12]); ia.set_xticks([]); ia.set_yticks([])
    ib = fig.add_axes([.62, .38, .32, .48]); ib.axis('off')
    for c, col, mx, my in ((0, NAVY, -1, 0), (1, CY, 1, 1), (2, OR, 0.5, -1.2)):
        ib.scatter(mx + .5 * rng.standard_normal(60), my + .5 * rng.standard_normal(60), s=40, color=col, alpha=.85)
    ic = fig.add_axes([.06, .08, .88, .2]); ic.axis('off'); f = np.linspace(0, 1, 500)
    ic.fill_between(f, 0, np.exp(-((f - .2) / .01) ** 2) + .6 * np.exp(-((f - .4) / .01) ** 2) + .3 * np.exp(-((f - .6) / .01) ** 2) + .05 * rng.random(500), color=NAVY, alpha=.85)
    txt(ax, 56, 70, 'Spektrum · Zeit-Frequenz · Merkmale · PCA', 24, NAVY); save(fig, 6)


def t07():  # Klassifikation
    fig, ax = canvas()
    ia = fig.add_axes([.06, .1, .52, .75]); ia.set_xticks([]); ia.set_yticks([])
    for c, col, m in ((0, NAVY, (-1, -.5)), (1, CY, (1, .8)), (2, OR, (1.2, -1.2))):
        p = np.array(m) + .55 * rng.standard_normal((70, 2)); ia.scatter(p[:, 0], p[:, 1], s=55, color=col, alpha=.9)
    gx, gy = np.meshgrid(np.linspace(-3, 3, 200), np.linspace(-3, 3, 200)); ia.contour(gx, gy, (gx - gy * .4 + .2) * (gy + .4 * gx - .2), levels=[0], colors=[GR], linewidths=3); ia.set_xlim(-3, 3); ia.set_ylim(-3, 3)
    cm = np.array([[46, 3, 1], [2, 44, 4], [1, 5, 44]]); ib = fig.add_axes([.64, .3, .3, .45]); ib.imshow(cm, cmap='Blues'); ib.set_xticks([]); ib.set_yticks([])
    for i in range(3):
        for j in range(3): ib.text(j, i, cm[i, j], ha='center', va='center', color='white' if cm[i, j] > 20 else NAVY, fontsize=22, fontweight='bold')
    txt(ax, 56, 70, 'Klassifikation · Evaluation · Leckage vermeiden', 24, NAVY); save(fig, 7)


def t08():  # Clustering, Anomalie
    fig, ax = canvas()
    ia = fig.add_axes([.05, .08, .9, .76]); ia.axis('off')
    for m, col in (((-1.5, 0), NAVY), ((1.2, 1), CY), ((1.5, -1.3), OR)):
        p = np.array(m) + .5 * rng.standard_normal((90, 2)); ia.scatter(p[:, 0], p[:, 1], s=60, color=col, alpha=.85)
        ia.add_patch(Circle(m, 1.2, fc='none', ec=col, lw=2.5, ls='--'))
    ia.scatter([-3, 3.2, 0, -2.6], [2, 2.2, -2.6, -2.4], s=240, marker='X', color=RD, zorder=6)
    ia.set_xlim(-4, 4); ia.set_ylim(-3.2, 3)
    txt(ax, 56, 70, 'Clustering · Anomalien · Assoziationen', 24, NAVY); save(fig, 8)


def t09():  # Foundation Models, Prognosefächer, Agentenschleife
    fig, ax = canvas()
    ia = fig.add_axes([.06, .3, .6, .55]); t = np.arange(120); y = np.sin(t / 7) + .3 * np.sin(t / 2.3) + .08 * rng.standard_normal(120)
    ia.plot(t[:80], y[:80], color=NAVY, lw=3)
    tf = t[79:]; mu = np.sin(tf / 7) + .3 * np.sin(tf / 2.3); w = np.linspace(.05, .7, len(tf))
    ia.fill_between(tf, mu - 1.6 * w, mu + 1.6 * w, color=CY, alpha=.25); ia.fill_between(tf, mu - w, mu + w, color=CY, alpha=.45); ia.plot(tf, mu, color=CY, lw=3); ia.axvline(79, color=GR, ls='--', lw=2)
    ia.axis('off')
    for i in range(10):
        box(ax, 7 + i * 3.6, 21, 3.2, 3.2, NAVY if i < 7 else CY, r=.4)
    txt(ax, 25, 17.5, 'Patches als Eingabe-Token', 15, NAVY, 'normal')
    cx, cy = 90, 40
    for k, lab in enumerate(['Planen', 'Handeln', 'Beobachten']):
        a = np.pi / 2 - k * 2 * np.pi / 3; px, py = cx + 11 * np.cos(a), cy + 11 * np.sin(a)
        box(ax, px - 8, py - 3.2, 16, 6.4, NAVY if k != 1 else OR, r=1.2); txt(ax, px, py, lab, 15)
    ax.add_patch(Circle((cx, cy), 14.5, fc='none', ec=GR, lw=3, ls=':'))
    txt(ax, 56, 70, 'Foundation Models · Agenten', 24, NAVY); save(fig, 9)


def t10():  # Edge: Chip + Netz + Bits
    fig, ax = canvas()
    box(ax, 40, 22, 32, 32, NAVY, r=2.5)
    for k in range(7):
        for s in (22 - 5, 54 + 0.1):
            pass
    for k in range(7):
        ax.add_patch(Rectangle((43 + k * 4, 17), 2, 5, color=GR)); ax.add_patch(Rectangle((43 + k * 4, 54), 2, 5, color=GR))
        ax.add_patch(Rectangle((35, 25 + k * 4), 5, 2, color=GR)); ax.add_patch(Rectangle((72, 25 + k * 4), 5, 2, color=GR))
    for L, n in enumerate([3, 4, 4, 2]):
        for i in range(n):
            yy = 38 + (i - (n - 1) / 2) * 5.5; xx = 47 + L * 6
            ax.add_patch(Circle((xx, yy), 1.3, color=CY, zorder=4))
            if L < 3:
                for j in range([3, 4, 4, 2][L + 1]):
                    ax.plot([xx, xx + 6], [yy, 38 + (j - ([3, 4, 4, 2][L + 1] - 1) / 2) * 5.5], color='white', lw=.8, alpha=.6)
    txt(ax, 56, 65, 'Edge-KI: klein, schnell, sparsam', 24, NAVY)
    for i, (lab, col) in enumerate([('float32', GR), ('int8', GN), ('4 Bit', OR)]):
        box(ax, 6 + i * 6.2, 40 - i * 7, 5.6 + 0, 4 + i * 3.5, col, r=.6)
    txt(ax, 14, 56, '32 → 8 → 4 Bit', 17, NAVY)
    for i, v in enumerate(['mW', 'ms', 'kB']):
        box(ax, 84, 45 - i * 11, 22, 8, 'white', CY, r=1.5, lw=3); txt(ax, 95, 49 - i * 11, v, 24, NAVY)
    save(fig, 10)


def t11():  # Risiko-Pyramide + Bericht
    fig, ax = canvas()
    layers = [('verboten', RD, 20), ('hohes Risiko', OR, 34), ('Transparenz', CY, 48), ('minimal', GN, 62)]
    for i, (lab, col, w) in enumerate(layers):
        y = 18 + (3 - i) * 11
        x0 = 30 + (62 - w) / 2 + 0
        ax.add_patch(Polygon([(x0, y), (x0 + w, y), (x0 + w - 3.4, y + 10.2), (x0 + 3.4, y + 10.2)], fc=col, ec='white', lw=3))
        txt(ax, x0 + w / 2, y + 5, lab, 17)
    box(ax, 6, 8, 100, 7, NAVY); txt(ax, 56, 11.5, 'Dokumentation · Governance · Verantwortung', 21)
    for i, v in enumerate(['AI Act', 'DSGVO', 'Data Act']):
        box(ax, 5, 56 - i * 11, 20, 8, 'white', NAVY, r=1.5, lw=2.5); txt(ax, 15, 60 - i * 11, v, 18, NAVY)
    for i, v in enumerate(['Bericht', 'Erläuterung', 'Abschluss']):
        box(ax, 88, 56 - i * 11, 20, 8, 'white', CY, r=1.5, lw=2.5); txt(ax, 98, 60 - i * 11, v, 17, NAVY)
    txt(ax, 56, 70, 'Anwendungen · Grenzen · Recht', 24, NAVY); save(fig, 11)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, t11): f()
    print('Titelbilder geschrieben nach', OUT)
