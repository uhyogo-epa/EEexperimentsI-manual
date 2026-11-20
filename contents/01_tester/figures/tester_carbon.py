"""図「いろいろな炭素材料」の6つの構造図を原子座標から描く。

出力：tester_carbon_<name>.pdf（6ファイル，文字なし。名前は LaTeX 側で付ける）
実行：python3 tester_carbon.py（このファイルのあるフォルダに出力）
"""
import itertools
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
D = 1.42  # 炭素-炭素結合長 (Å)
RNG = np.random.default_rng(3)


# ------------------------------------------------------------
# 構造
# ------------------------------------------------------------
def honeycomb(radius, z=0.0, shift=(0.0, 0.0)):
    """半径 radius 以内のハニカム格子（グラフェン1層）"""
    a1 = np.array([1.5 * D, np.sqrt(3) / 2 * D])
    a2 = np.array([1.5 * D, -np.sqrt(3) / 2 * D])
    basis = [np.array([0.0, 0.0]), np.array([D, 0.0])]
    pts = []
    n = int(radius / D) + 3
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for b in basis:
                p = i * a1 + j * a2 + b + np.array(shift)
                if np.hypot(*p) <= radius:
                    pts.append([p[0], p[1], z])
    return np.array(pts)


def bonds_by_distance(p, dmax):
    d = np.linalg.norm(p[:, None, :] - p[None, :, :], axis=-1)
    i, j = np.where(np.triu((d > 0.1) & (d < dmax)))
    return list(zip(i, j))


def graphene():
    p = honeycomb(6.2)
    return p, bonds_by_distance(p, 1.1 * D), []


def graphite():
    layers = []
    c = 3.35
    for k in range(3):
        shift = (0.0, 0.0) if k % 2 == 0 else (D, 0.0)  # AB 積層
        layers.append(honeycomb(5.0, z=(k - 1) * c, shift=shift))
    p = np.vstack(layers)
    b = bonds_by_distance(p, 1.1 * D)
    # 層の間をつなぐ点線（真上に原子がある組）
    dashed = []
    for i, j in itertools.combinations(range(len(p)), 2):
        dxy = np.hypot(*(p[i, :2] - p[j, :2]))
        if dxy < 0.05 and abs(abs(p[i, 2] - p[j, 2]) - c) < 0.05 and np.hypot(*p[i, :2]) > 3.5:
            dashed.append((i, j))
    return p, b, dashed


def diamond():
    a = 3.567
    fcc = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]])
    base = np.vstack([fcc, fcc + 0.25])
    pts = []
    for s in itertools.product(range(-1, 2), repeat=3):
        for q in base:
            r = (q + s)
            if np.all(r >= -1e-6) and np.all(r <= 1 + 1e-6):
                pts.append(r * a)
    p = np.unique(np.round(np.array(pts), 4), axis=0) - a / 2
    b = bonds_by_distance(p, 1.6)
    # 立方体の辺（点線）
    corners = np.array(list(itertools.product([0, 1], repeat=3))) * a - a / 2
    edges = [(corners[i], corners[j]) for i, j in itertools.combinations(range(8), 2)
             if np.isclose(np.linalg.norm(corners[i] - corners[j]), a)]
    return p, b, edges


def c60():
    phi = (1 + 5 ** 0.5) / 2
    gens = [(0, 1, 3 * phi), (1, 2 + phi, 2 * phi), (phi, 2, 2 * phi + 1)]
    pts = set()
    for g in gens:
        for perm in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:  # 偶置換
            v = [g[k] for k in perm]
            for signs in itertools.product([1, -1], repeat=3):
                pts.add(tuple(np.round(np.array(v) * signs, 6)))
    p = np.array(sorted(pts)) * (D / 2)
    return p, bonds_by_distance(p, 1.1 * D), []


def nanotube(n=8, m=8, length=13.0):
    """(n,m) カーボンナノチューブ（グラフェンを丸める）"""
    a = np.sqrt(3) * D
    a1 = a * np.array([1.0, 0.0])
    a2 = a * np.array([0.5, np.sqrt(3) / 2])
    ch = n * a1 + m * a2
    L = np.linalg.norm(ch)
    R = L / (2 * np.pi)
    eh = ch / L
    et = np.array([-eh[1], eh[0]])
    basis = [np.zeros(2), (a1 + a2) / 3]
    pts = []
    N = 40
    for i in range(-N, N):
        for j in range(-N, N):
            for b in basis:
                r = i * a1 + j * a2 + b
                u, t = r @ eh, r @ et
                if -1e-6 <= u < L - 1e-6 and 0 <= t <= length:
                    th = 2 * np.pi * u / L
                    pts.append([t - length / 2, R * np.cos(th), R * np.sin(th)])
    p = np.array(pts)
    return p, bonds_by_distance(p, 1.1 * D), []


def amorphous():
    """ダイヤモンド格子を大きく乱して近い原子どうしを結んだ，不規則なネットワークの模式図"""
    a = 3.567
    fcc = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]])
    base = np.vstack([fcc, fcc + 0.25])
    n = 3
    pts = np.array([(q + s) * a for s in itertools.product(range(n), repeat=3) for q in base])
    pts = pts - pts.mean(axis=0)
    pts = pts[np.linalg.norm(pts, axis=1) < 6.5]
    pts = pts + RNG.normal(scale=0.35, size=pts.shape)
    keep = RNG.random(len(pts)) > 0.12
    pts = pts[keep]
    d = np.linalg.norm(pts[:, None] - pts[None], axis=-1)
    b = set()
    for i in range(len(pts)):
        order = np.argsort(d[i])[1:5]
        for j in order[: RNG.integers(2, 5)]:
            if d[i, j] < 2.4:
                b.add((min(i, j), max(i, j)))
    return pts, sorted(b), []


# ------------------------------------------------------------
# 描画（正射影，奥から順に塗る）
# ------------------------------------------------------------
def rot(elev, azim):
    e, a = np.radians(elev), np.radians(azim)
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return rx @ rz


def draw(name, p, bonds, extra, elev, azim, atom_r=0.32):
    Rm = rot(elev, azim)
    q = p @ Rm.T  # x: 横, y: 奥行き, z: 縦
    X, Y, Z = q[:, 0], q[:, 1], q[:, 2]
    ymin, ymax = Y.min(), Y.max()

    def shade(y):  # 奥ほど薄く
        t = (y - ymin) / (ymax - ymin + 1e-9)
        return 0.15 + 0.5 * t

    fig, ax = plt.subplots(figsize=(2.2, 2.2))
    items = []
    for i, j in bonds:
        y = (Y[i] + Y[j]) / 2
        items.append((y + 0.01, "bond", i, j))
    for i in range(len(p)):
        items.append((Y[i], "atom", i, None))
    items.sort(key=lambda t: -t[0])  # 奥（y 大）から

    lw = 1.3
    for y, typ, i, j in items:
        g = shade(y)
        if typ == "bond":
            ax.plot([X[i], X[j]], [Z[i], Z[j]], color=str(g), lw=lw, solid_capstyle="round", zorder=1)
        else:
            ax.add_patch(plt.Circle((X[i], Z[i]), atom_r, facecolor=str(min(g + 0.3, 0.9)),
                                    edgecolor=str(g * 0.7), lw=0.5, zorder=1))
    for e in extra:
        if isinstance(e[0], (int, np.integer)):
            s, t = q[e[0]], q[e[1]]
        else:
            s, t = e[0] @ Rm.T, e[1] @ Rm.T
        ax.plot([s[0], t[0]], [s[2], t[2]], color="0.45", lw=0.6, ls=(0, (2, 2)), zorder=0)

    ax.set_aspect("equal")
    ax.axis("off")
    ax.margins(0.03)
    fig.savefig(OUT / f"tester_carbon_{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


if __name__ == "__main__":
    draw("graphite", *graphite(), elev=22, azim=15, atom_r=0.30)
    draw("diamond", *diamond(), elev=12, azim=22, atom_r=0.27)
    draw("c60", *c60(), elev=20, azim=30, atom_r=0.30)
    draw("nanotube", *nanotube(n=6, m=6, length=22.0), elev=25, azim=35, atom_r=0.30)
    draw("graphene", *graphene(), elev=35, azim=10, atom_r=0.28)
    draw("amorphous", *amorphous(), elev=20, azim=30, atom_r=0.22)
