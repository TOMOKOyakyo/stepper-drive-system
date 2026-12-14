# -*- coding: utf-8 -*-
"""cadscene.py —— 极简 CAD 场景：同一份几何，导出 DXF(R12) 与 PNG 预览
坐标单位 mm，y 向上（与 DXF 一致）；PNG 渲染时自动翻转。
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

FONT = r"C:\Windows\Fonts\simhei.ttf"


class Scene:
    # 嘉立创 EDA 配色：SHEET/SYM 红、WIRE 绿、NET 蓝、TEXT 黑
    LAYER_COLORS = {
        "FRAME": (0.63, 0.00, 0.00),
        "TITLE": (0.63, 0.00, 0.00),
        "SYM":   (0.63, 0.00, 0.00),
        "WIRE":  (0.00, 0.53, 0.00),
        "NET":   (0.00, 0.00, 0.75),
        "TEXT":  (0.00, 0.00, 0.00),
        "NOTE":  (0.00, 0.00, 0.00),
        "SHD":   (0.63, 0.00, 0.00),
        "FILL":  (0.63, 0.00, 0.00),
    }
    LAYER_ACI = {"FRAME": 1, "TITLE": 1, "SYM": 1, "WIRE": 3, "NET": 5,
                 "TEXT": 7, "NOTE": 7, "SHD": 1, "FILL": 1}

    def __init__(self, w=420.0, h=297.0):
        self.w, self.h = float(w), float(h)
        self.ents = []           # (kind, layer, data...)

    # ---------------- 图元 ----------------
    def line(self, x1, y1, x2, y2, layer="WIRE", width=0.25):
        self.ents.append(("L", layer, (x1, y1, x2, y2, width)))

    def dashed(self, x1, y1, x2, y2, layer="WIRE", width=0.25, on=3.0, off=1.5):
        L = math.hypot(x2 - x1, y2 - y1)
        if L <= 0:
            return
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        t = 0.0
        while t < L:
            a, b = t, min(t + on, L)
            self.line(x1 + ux * a, y1 + uy * a, x1 + ux * b, y1 + uy * b, layer, width)
            t += on + off

    def rect(self, x, y, w, h, layer="SYM", width=0.25, fill=None):
        for seg in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)),
                    ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))):
            self.line(seg[0][0], seg[0][1], seg[1][0], seg[1][1], layer, width)
        if fill is not None:
            self.solid([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], layer)

    def circle(self, cx, cy, r, layer="SYM", width=0.25):
        self.ents.append(("C", layer, (cx, cy, r, width)))

    def poly(self, pts, layer="SYM", width=0.25, closed=True):
        n = len(pts)
        for i in range(n if closed else n - 1):
            a, b = pts[i], pts[(i + 1) % n]
            self.line(a[0], a[1], b[0], b[1], layer, width)

    def solid(self, pts, layer="FILL"):
        self.ents.append(("S", layer, pts))

    def arrow(self, x1, y1, x2, y2, layer="WIRE", width=0.25, head=2.2):
        self.line(x1, y1, x2, y2, layer, width)
        ang = math.atan2(y2 - y1, x2 - x1)
        for s in (+1, -1):
            a = ang + s * math.radians(155)
            self.line(x2, y2, x2 + head * math.cos(a), y2 + head * math.sin(a), layer, width)

    def text(self, x, y, s, h=3.0, layer="TEXT", align="left"):
        if not s:
            return
        self.ents.append(("T", layer, (x, y, s, h, align)))

    def lines(self, x, y, items, size=3.0, lh=1.7, layer="TEXT", align="left"):
        """多行文字（y 为第一行基线，向下排）"""
        step = size * lh
        for i, s_ in enumerate(items):
            self.text(x, y - i * step, s_, size, layer, align)

    # ---------------- DXF ----------------
    def to_dxf(self, path):
        """按 AutoCAD 实测可打开的极简 R12 结构输出（与 MCP-CAD 一致）"""
        L = []

        def tag(code, val):
            L.append(str(code))
            L.append(str(val))

        tag(0, "SECTION"); tag(2, "HEADER")
        tag(9, "$ACADVER"); tag(1, "AC1009")
        tag(9, "$INSUNITS"); tag(70, 4)
        tag(0, "ENDSEC")

        tag(0, "SECTION"); tag(2, "TABLES")
        layers = ["0", "FRAME", "WIRE", "SYM", "TEXT", "TITLE", "SHD", "NOTE", "FILL", "NET"]
        tag(0, "TABLE"); tag(2, "LAYER"); tag(70, len(layers))
        for name in layers:
            tag(0, "LAYER"); tag(2, name); tag(70, 0)
            tag(62, self.LAYER_ACI.get(name, 7)); tag(6, "CONTINUOUS")
        tag(0, "ENDTAB")

        # 文字样式：CN 用黑体（Windows 自带 simhei.ttf），否则中文显示成 ?
        tag(0, "TABLE"); tag(2, "STYLE"); tag(70, 2)
        tag(0, "STYLE"); tag(2, "STANDARD"); tag(70, 0); tag(40, 0.0)
        tag(41, 1.0); tag(50, 0.0); tag(71, 0); tag(42, 2.5); tag(3, "txt")
        tag(0, "STYLE"); tag(2, "CN"); tag(70, 0); tag(40, 0.0)
        tag(41, 1.0); tag(50, 0.0); tag(71, 0); tag(42, 3.5); tag(3, "simhei.ttf")
        tag(0, "ENDTAB")
        tag(0, "ENDSEC")

        tag(0, "SECTION"); tag(2, "ENTITIES")
        for e in self.ents:
            kind, layer = e[0], e[1]
            if kind == "L":
                x1, y1, x2, y2, w = e[2]
                tag(0, "LINE"); tag(8, layer)
                tag(10, "%.4f" % x1); tag(20, "%.4f" % y1); tag(30, 0.0)
                tag(11, "%.4f" % x2); tag(21, "%.4f" % y2); tag(31, 0.0)
            elif kind == "C":
                cx, cy, r, w = e[2]
                tag(0, "CIRCLE"); tag(8, layer)
                tag(10, "%.4f" % cx); tag(20, "%.4f" % cy); tag(30, 0.0)
                tag(40, "%.4f" % r)
            elif kind == "S":
                pts = e[2]
                for i in range(1, len(pts) - 1):
                    p0, p1, p2 = pts[0], pts[i], pts[i + 1]
                    tag(0, "SOLID"); tag(8, layer)
                    tag(10, "%.4f" % p0[0]); tag(20, "%.4f" % p0[1]); tag(30, 0.0)
                    tag(11, "%.4f" % p1[0]); tag(21, "%.4f" % p1[1]); tag(31, 0.0)
                    tag(12, "%.4f" % p2[0]); tag(22, "%.4f" % p2[1]); tag(32, 0.0)
                    tag(13, "%.4f" % p2[0]); tag(23, "%.4f" % p2[1]); tag(33, 0.0)
            elif kind == "T":
                x, y, s, h, align = e[2]
                tag(0, "TEXT"); tag(8, layer)
                tag(10, "%.4f" % x); tag(20, "%.4f" % y); tag(30, 0.0)
                tag(40, "%.4f" % h)
                tag(1, s.replace("\n", " "))
                tag(7, "CN")
                tag(50, 0.0)
                if align == "center":
                    tag(72, 1); tag(11, "%.4f" % x); tag(21, "%.4f" % y); tag(31, 0.0)
                elif align == "right":
                    tag(72, 2); tag(11, "%.4f" % x); tag(21, "%.4f" % y); tag(31, 0.0)
        tag(0, "ENDSEC")
        tag(0, "EOF")

        os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
        data = ("\r\n".join(L) + "\r\n").encode("gbk", errors="replace")
        with open(path, "wb") as f:
            f.write(data)

    # ---------------- PNG ----------------
    def to_png(self, path, dpi=200):
        k = dpi / 25.4
        img = Image.new("RGB", (int(self.w * k), int(self.h * k)), (255, 255, 255))
        d = ImageDraw.Draw(img)
        cache = {}

        def fnt(mm):
            key = round(mm, 2)
            if key not in cache:
                cache[key] = ImageFont.truetype(FONT, max(6, int(mm * k)))
            return cache[key]

        def P(x, y):
            return (x * k, (self.h - y) * k)

        for e in self.ents:
            kind = e[0]
            rgb = self.LAYER_COLORS.get(e[1], (0, 0, 0))
            col = (int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255))
            if kind == "L":
                x1, y1, x2, y2, w = e[2]
                d.line([P(x1, y1), P(x2, y2)], fill=col, width=max(1, int(w * k)))
            elif kind == "C":
                cx, cy, r, w = e[2]
                d.ellipse([P(cx - r, cy + r), P(cx + r, cy - r)], outline=col,
                          width=max(1, int(w * k)))
            elif kind == "S":
                pts = [P(*p) for p in e[2]]
                d.polygon(pts, fill=col)
            elif kind == "T":
                x, y, s, h, align = e[2]
                f = fnt(h)
                wtxt = d.textlength(s, font=f) / k
                xx = x - (wtxt / 2 if align == "center" else (wtxt if align == "right" else 0))
                d.text(P(xx, y), s, font=f, fill=col, anchor="ls")
        os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
        img.save(path, "PNG", dpi=(dpi, dpi))
