#!/usr/bin/env python3
"""pscyr2: Academy из PSCyr с исправленными P, Р, p, р (в Academy они нарисованы как греческие Ρ, ρ).

Новые буквы собираются из букв того же начертания: прописная P/Р — мягкий знак Ь, отражённый по вертикали (курсив —
со сдвигом, возвращающим наклон); строчная p/р — d, повёрнутая на 180° с укороченным хвостом до глубины прежней p.
Ширины букв не меняются, поэтому TFM и VF PSCyr переиспользуются под новыми именами (fac -> fyc).

Готовый результат лежит в каталоге ``texmf`` репозитория; пересборка: ``python3 src/build_pscyr2.py --out texmf``
(без ``--out`` — прямо в ``$TEXMFHOME``). Исходные шрифты, TFM, VF, map и fd скрипт берёт из установленного PSCyr
(kpsewhich); нужны t1utils (t1disasm, t1asm), vftovp/vptovf и fontTools. Установка — ``install.sh``.
"""
from __future__ import annotations

import argparse
import math
import re
import shutil
import subprocess
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.t1Lib import T1Font

FONTS = {  # pfb PSCyr -> (новый pfb, новое PostScript-имя)
    "acade2.pfb": ("acad2r.pfb", "AcademyPSCyr2-Regular"),
    "acade3.pfb": ("acad2b.pfb", "AcademyPSCyr2-Bold"),
    "acade1.pfb": ("acad2i.pfb", "AcademyPSCyr2-Italic"),
}
# Жирная математическая версия (\boldmath, \mathversion{bold}, \bm) для опции [math]. pscyr[math] берёт формулы из
# Antiqua (faq) и задаёт жирной только letters (OML/faq/bx/it = Antiqua BoldItalic + cmmib10); operators объявлен через
# \DeclareSymbolFont и во всех версиях светлый (цифры, \mathrm, sin, прописные греческие). Здесь — только версия bold,
# обычная версия не меняется. Большие операторы — cmexb10 (AMS), семейство pscyrIIex, чтобы не трогать OMX/cmex;
# масштабируется с кеглем, как cmex у amsmath (у cmexb только 10 pt).
BOLD_MATH = (
    "\\ifpscyrII@math\n"
    "  \\SetSymbolFont{operators}{bold}{OT1}{faq}{bx}{n}\n"
    "  \\SetMathAlphabet{\\mathit}{bold}{OT1}{faq}{bx}{it}\n"
    "  \\DeclareFontFamily{OMX}{pscyrIIex}{}\n"
    "  \\DeclareFontShape{OMX}{pscyrIIex}{bx}{n}{<->cmexb10}{}\n"
    "  \\SetSymbolFont{largesymbols}{bold}{OMX}{pscyrIIex}{bx}{n}\n"
    "\\fi\n")
OLD, NEW = "fac", "fyc"  # префикс TFM/VF
FAMILY = "fac2"  # семейство NFSS


def kpse(name: str) -> Path:
    p = subprocess.run(["kpsewhich", name], capture_output=True, text=True).stdout.strip()
    if not p:
        raise SystemExit(f"не найден {name} (установлен ли PSCyr?)")
    return Path(p)


def record(gs, name):
    rp = RecordingPen()
    gs[name].draw(rp)
    bp = BoundsPen(gs)
    gs[name].draw(bp)
    return rp.value, bp.bounds


def transform(value, fn):
    out = []
    for op, pts in value:
        out.append((op, tuple(fn(*p) for p in pts)))
    return out


def bounds(value):
    xs = [p[0] for _, pts in value for p in pts]
    ys = [p[1] for _, pts in value for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def charstring(value, width: int, x_target: float) -> str:
    """Контур -> текст t1asm (hsbw, rmoveto, rlineto, rrcurveto, closepath); ink начинается с x_target."""
    x0 = bounds(value)[0]
    dx = x_target - x0
    pts = transform(value, lambda x, y: (round(x + dx), round(y)))
    sbx = min(p[0] for _, ps in pts for p in ps)
    lines = [f"\t{sbx} {width} hsbw"]
    cx, cy = sbx, 0
    for op, ps in pts:
        if op == "moveTo":
            (x, y), = ps
            lines.append(f"\t{x - cx} {y - cy} rmoveto")
            cx, cy = x, y
        elif op == "lineTo":
            (x, y), = ps
            lines.append(f"\t{x - cx} {y - cy} rlineto")
            cx, cy = x, y
        elif op == "curveTo":
            (x1, y1), (x2, y2), (x3, y3) = ps
            lines.append(f"\t{x1 - cx} {y1 - cy} {x2 - x1} {y2 - y1} {x3 - x2} {y3 - y2} rrcurveto")
            cx, cy = x3, y3
        elif op in ("closePath", "endPath"):
            lines.append("\tclosepath")
        else:
            raise ValueError(op)
    lines.append("\tendchar")
    return "\n".join(lines)


def new_glyphs(pfb: Path) -> dict[str, str]:
    f = T1Font(str(pfb))
    f.parse()
    gs = f.getGlyphSet()
    k = math.tan(math.radians(-float(f["FontInfo"]["ItalicAngle"])))  # наклон x на единицу y
    out = {}
    # прописная: Ь, отражённая относительно своей верхней (плоской) кромки, курсив — сдвиг возвращает наклон
    soft, (_, _, _, top) = record(gs, "afii10046")
    cap = transform(soft, lambda x, y: (x + 2 * k * ((top - y) - top / 2), top - y))
    _, (px0, _, px1, _) = record(gs, "P")
    w = gs["P"].width
    b = bounds(cap)
    s = charstring(cap, w, px0 + ((px1 - px0) - (b[2] - b[0])) / 2)
    out["P"] = out["afii10034"] = s
    # строчная: d, повёрнутая на 180°, верх — на высоте прежней p, хвост укорочен до её глубины (вдоль наклона)
    d, (_, dy0, _, dy1) = record(gs, "d")
    _, (qx0, qy0, qx1, qy1) = record(gs, "p")
    c = qy1 + dy0
    rot = transform(d, lambda x, y: (-x, c - y))
    depth = (c - dy1) - qy0  # насколько хвост глубже прежнего (< 0 — мельче)
    cut = -20.0  # ниже этой высоты — только хвост (чаша d после поворота от -8 и выше)
    rot = transform(rot, lambda x, y: (x + k * depth, y - depth) if y < cut else (x, y))
    b = bounds(rot)
    s = charstring(rot, gs["p"].width, qx0 + ((qx1 - qx0) - (b[2] - b[0])) / 2)
    out["p"] = s
    _, (rx0, _, rx1, _) = record(gs, "afii10082")
    out["afii10082"] = charstring(rot, gs["afii10082"].width, rx0 + ((rx1 - rx0) - (b[2] - b[0])) / 2)
    return out


def build_pfb(src: Path, dst: Path, psname: str, tmp: Path) -> None:
    txt = subprocess.run(["t1disasm", str(src)], capture_output=True, text=True, check=True).stdout
    glyphs = new_glyphs(src)
    for name, body in glyphs.items():
        pat = re.compile(r"^/" + re.escape(name) + r" \{\n.*?^\t\} (ND|\|-)\n", re.S | re.M)
        txt, n = pat.subn(lambda m: f"/{name} {{\n{body}\n\t}} {m.group(1)}\n", txt)
        if n != 1:
            raise SystemExit(f"{src.name}: глиф {name} найден {n} раз")
    old = re.search(r"/FontName /(\S+) def", txt).group(1)
    txt = txt.replace(old, psname)
    txt = re.sub(r"^.*/UniqueID.*\n", "", txt, flags=re.M)
    txt = txt.replace("/FamilyName (AcademyPSCyr)", "/FamilyName (AcademyPSCyr2)")
    asm = tmp / (dst.stem + ".txt")
    asm.write_text(txt, encoding="latin-1")
    subprocess.run(["t1asm", "-b", str(asm), str(dst)], check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    home = subprocess.run(["kpsewhich", "-var-value", "TEXMFHOME"], capture_output=True, text=True).stdout.strip()
    ap.add_argument("--out", type=Path, default=Path(home))
    a = ap.parse_args()
    root = a.out
    d_pfb = root / "fonts/type1/public/pscyr2"
    d_tfm = root / "fonts/tfm/public/pscyr2"
    d_vf = root / "fonts/vf/public/pscyr2"
    d_map = root / "fonts/map/dvips/pscyr2"
    d_tex = root / "tex/latex/pscyr2"
    for d in (d_pfb, d_tfm, d_vf, d_map, d_tex):
        d.mkdir(parents=True, exist_ok=True)
    tmp = root / "fonts/type1/public/pscyr2/.build"
    tmp.mkdir(exist_ok=True)
    for src, (dst, ps) in FONTS.items():
        build_pfb(kpse(src), d_pfb / dst, ps, tmp)
    shutil.rmtree(tmp)
    # TFM: копии; VF: ссылки на fac* -> fyc*
    tfm_dir = kpse("facr6a.tfm").parent
    for t in sorted(tfm_dir.glob(OLD + "*.tfm")):
        shutil.copy(t, d_tfm / t.name.replace(OLD, NEW, 1))
    vf_dir = kpse("facr8t.vf").parent
    for v in sorted(vf_dir.glob(OLD + "*.vf")):
        name = v.stem
        vpl = subprocess.run(["vftovp", str(v), str(tfm_dir / (name + ".tfm"))], capture_output=True, text=True,
                             check=True).stdout
        vpl = re.sub(r"\(FONTNAME " + OLD, "(FONTNAME " + NEW, vpl)
        p = d_vf / (name.replace(OLD, NEW, 1) + ".vpl")
        p.write_text(vpl, encoding="latin-1")
        subprocess.run(["vptovf", str(p), str(d_vf / p.with_suffix(".vf").name), str(d_vf / "tmp.tfm")],
                       check=True, capture_output=True)
        p.unlink()
        (d_vf / "tmp.tfm").unlink()
    # map
    maps = Path(kpse("pscyr.map")).read_text(encoding="latin-1").splitlines()
    out = []
    for line in maps:
        if not line.startswith(OLD):
            continue
        for src, (dst, ps) in FONTS.items():
            if "<" + src in line:
                old_ps = line.split()[1]
                line = line.replace(old_ps, ps, 1).replace("<" + src, "<" + dst)
        out.append(NEW + line[len(OLD):])
    (d_map / "pscyr2.map").write_text("% pscyr2: Academy PSCyr с исправленными P, Р, p, р\n" + "\n".join(sorted(set(out))) + "\n")
    # fd и sty
    fd_dir = kpse("t2afac.fd").parent
    for enc in ("t2a", "ot1", "t1"):
        fd = (fd_dir / f"{enc}fac.fd").read_text(encoding="latin-1")
        fd = re.sub(r"\{fac\}", "{" + FAMILY + "}", fd)
        fd = re.sub(r"<->\s*" + OLD, "<-> " + NEW, fd)
        fd = fd.replace("fac/", FAMILY + "/").replace(f"{enc}fac.fd", f"{enc}{FAMILY}.fd")
        (d_tex / f"{enc}{FAMILY}.fd").write_text(fd, encoding="latin-1")
    (d_tex / "pscyr2.sty").write_text(
        "% pscyr2: PSCyr с Academy, у которой P, Р, p, р нарисованы обычными (https://github.com/plphys/pscyr2)\n"
        "\\NeedsTeXFormat{LaTeX2e}\n\\ProvidesPackage{pscyr2}[2026/12/14 Academy with fixed P and p, bold math]\n"
        "\\newif\\ifpscyrII@math\n"
        "\\DeclareOption{math}{\\pscyrII@mathtrue\\PassOptionsToPackage{math}{pscyr}}\n"
        "\\DeclareOption*{\\PassOptionsToPackage{\\CurrentOption}{pscyr}}\n\\ProcessOptions\\relax\n"
        "\\RequirePackage{pscyr}\n\\renewcommand{\\rmdefault}{" + FAMILY + "}\n"
        "\\DeclareRobustCommand{\\acfamily}{\\fontfamily{" + FAMILY + "}\\selectfont}\n"
        + BOLD_MATH + "\\endinput\n")
    print("готово:", root)


if __name__ == "__main__":
    main()
