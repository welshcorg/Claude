"""Append redesigned Figure 1 and Figure 3 slides to a copy of the user's deck.

Original slides are left untouched. Run from figures/pptx/:
    python3 build_user_fancy.py uf/orig.pptx heterojunction_figures_fancy.pptx
Data for the native charts were read from the vector previews (EMF) of the
Origin graphs on the original Figure 3 slide (uf/trace_data.json, uf/mc_data.json).
"""
import copy, json, sys
import numpy as np
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import XyChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE, XL_TICK_MARK, XL_TICK_LABEL_POSITION
from pptx.oxml.ns import qn

SRC, DST = sys.argv[1], sys.argv[2]
UF = "uf/"
FONT = "Arial"
HOLE, HOLE_D = "4F86D2", "2F64B5"      # P(g2T-T) / holes
ELEC, ELEC_D = "DA5A57", "C0413D"      # BBL / electrons
INK, GREY = "1F2430", "7A7F8A"
PEAK_C, VALLEY_C = "6E7480", "D7263D"  # same as original MC plot (grey / red)

prs = Presentation(SRC)
SW = prs.slide_width / 914400


def blank_slide():
    lay = min(prs.slide_layouts, key=lambda l: len(l.placeholders))
    s = prs.slides.add_slide(lay)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    return s


def text(s, x, y, w, h, t, size=12, bold=False, color=INK, align="l", italic=False,
         anchor="t", font=FONT):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    lines = t if isinstance(t, list) else [t]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        runs = line if isinstance(line, list) else [(line, {})]
        for rt, fmt in runs:
            r = p.add_run()
            r.text = rt
            f = r.font
            f.name = font
            f.size = Pt(fmt.get("size", size))
            f.bold = fmt.get("bold", bold)
            f.italic = fmt.get("italic", italic)
            f.color.rgb = RGBColor.from_string(fmt.get("color", color))
            if fmt.get("sub"):
                r._r.get_or_add_rPr().set("baseline", "-25000")
            if fmt.get("sup"):
                r._r.get_or_add_rPr().set("baseline", "30000")
    return tb


def panel_label(s, x, y, l):
    text(s, x, y, 0.5, 0.45, l, size=22, bold=True, color="000000")


def _grad_xml(stops, ang):
    gs = "".join(
        f'<a:gs pos="{int(p*1000)}"><a:srgbClr val="{c}">{"" if a is None else f"<a:alpha val=\"{int(a*1000)}\"/>"}</a:srgbClr></a:gs>'
        for p, c, a in stops)
    return (f'<a:gradFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" rotWithShape="1">'
            f'<a:gsLst>{gs}</a:gsLst><a:lin ang="{int(ang*60000)}" scaled="0"/></a:gradFill>')


def set_fill(shape, stops=None, solid=None, alpha=None, ang=0):
    spPr = shape._element.spPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        for e in spPr.findall(qn(tag)):
            spPr.remove(e)
    if stops:
        el = etree.fromstring(_grad_xml(stops, ang))
    else:
        al = "" if alpha is None else f'<a:alpha val="{int(alpha*1000)}"/>'
        el = etree.fromstring(f'<a:solidFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                              f'<a:srgbClr val="{solid}">{al}</a:srgbClr></a:solidFill>')
    # fill must come right after geometry
    geom = spPr.find(qn("a:prstGeom"))
    if geom is None:
        geom = spPr.find(qn("a:custGeom"))
    geom.addnext(el)


def no_line(shape):
    shape.line.fill.background()


def line_of(shape, color, w=1.0, dash=None):
    shape.line.color.rgb = RGBColor.from_string(color)
    shape.line.width = Pt(w)
    if dash:
        ln = shape._element.spPr.find(qn("a:ln"))
        ln.append(etree.fromstring(f'<a:prstDash xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="{dash}"/>'))


def soft_shadow(shape, blur=6, dist=2, alpha=22):
    spPr = shape._element.spPr
    spPr.append(etree.fromstring(
        '<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<a:outerShdw blurRad="{int(blur*12700)}" dist="{int(dist*12700)}" dir="5400000" algn="t" rotWithShape="0">'
        f'<a:srgbClr val="000000"><a:alpha val="{alpha*1000}"/></a:srgbClr></a:outerShdw></a:effectLst>'))


def pill(s, x, y, w, h, label, stops, color="FFFFFF", size=12):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.5
    set_fill(sh, stops=stops, ang=0)
    no_line(sh)
    soft_shadow(sh, blur=5, dist=1.5, alpha=18)
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    runs = label if isinstance(label, list) else [(label, {})]
    for rt, fmt in runs:
        r = p.add_run()
        r.text = rt
        r.font.name = FONT
        r.font.size = Pt(fmt.get("size", size))
        r.font.bold = fmt.get("bold", True)
        r.font.color.rgb = RGBColor.from_string(color)
        if fmt.get("sub"):
            r._r.get_or_add_rPr().set("baseline", "-25000")
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return sh


def picture_crop(s, path, box, full, x, y, w):
    """Add the full image cropped to box=(l,t,r,b) px, so the original pixels are kept."""
    W, H = full
    l, t, r, b = box
    h = w * (b - t) / (r - l)
    pic = s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic.crop_left, pic.crop_top = l / W, t / H
    pic.crop_right, pic.crop_bottom = 1 - r / W, 1 - b / H
    return pic, h


def oval(s, cx, cy, d, color, fill_alpha=None, w=1.75):
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2), Inches(d), Inches(d))
    if fill_alpha is None:
        o.fill.background()
    else:
        set_fill(o, solid=color, alpha=fill_alpha)
    line_of(o, color, w)
    return o


def connector(s, x1, y1, x2, y2, color, w=1.0, dash=None, head=None):
    c = s.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    if dash:
        ln.append(etree.fromstring(f'<a:prstDash xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="{dash}"/>'))
    if head:
        ln.append(etree.fromstring(f'<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="{head}" w="med" len="med"/>'))
    return c


# =========================================================== Figure 1 (new)
FULL1 = (1684, 1816)
IMG1 = UF + "x/fig1.png"
BOX = dict(ab=(150, 0, 1684, 560), c=(150, 590, 910, 1140), d=(920, 560, 1560, 1160),
           e=(150, 1180, 800, 1816), f=(920, 1190, 1560, 1816))

s = blank_slide()
text(s, 1.88, 0.22, 6.0, 0.64, [[("Figure 1", {"bold": True}), ("  (redesigned — new page)", {"size": 16, "color": GREY})]],
     size=28, font="Times New Roman")

X0, WTOT = 6.0, 15.6
# ---- row 1: structures (a, b) + device (c)
H1 = 3.55
wab = H1 * (BOX["ab"][2] - BOX["ab"][0]) / (BOX["ab"][3] - BOX["ab"][1])
wc = H1 * (BOX["c"][2] - BOX["c"][0]) / (BOX["c"][3] - BOX["c"][1])
gap = WTOT - wab - wc
y1 = 1.15
pab, _ = picture_crop(s, IMG1, BOX["ab"], FULL1, X0, y1, wab)
pc, _ = picture_crop(s, IMG1, BOX["c"], FULL1, X0 + wab + gap, y1, wc)
k_ab = wab / (BOX["ab"][2] - BOX["ab"][0])          # in per px
panel_label(s, X0 - 0.15, y1 - 0.35, "a")
panel_label(s, X0 + k_ab * (870 - 150) - 0.1, y1 - 0.35, "b")
panel_label(s, X0 + wab + gap - 0.1, y1 - 0.35, "c")
# type pills under the polymer names (name centres measured on the image: BBL ~x=400, P(g2T-T) ~x=1170 in crop px)
yp = y1 + H1 + 0.08
pill(s, X0 + k_ab * 400 - 0.75, yp, 1.5, 0.36, "n-type", [(0, "E57873", None), (100, ELEC_D, None)], size=12)
pill(s, X0 + k_ab * 1020 - 0.75, yp, 1.5, 0.36, "p-type", [(0, HOLE_D, None), (100, "6E9CDC", None)], size=12)

# ---- row 2: transfer curves (d) BBL, (e) P(g2T-T), (f) heterojunction
w2, g2 = 4.9, (WTOT - 3 * 4.9) / 2
y2p = 5.55            # pill row
y2 = 6.15             # plots
heads = {
    "d": ([("BBL  ·  n-type", {})], [(0, "E57873", None), (100, ELEC_D, None)]),
    "e": ([("P(g2T-T)  ·  p-type", {})], [(0, HOLE_D, None), (100, "6E9CDC", None)]),
    "f": ([("P(g2T-T) | BBL heterojunction", {})], [(0, HOLE_D, None), (50, "6E5FA8", None), (100, ELEC_D, None)]),
}
pos = {}
for i, k in enumerate("def"):
    x = X0 + i * (w2 + g2)
    pic, h = picture_crop(s, IMG1, BOX[k], FULL1, x, y2, w2)
    pos[k] = (x, y2, w2 / (BOX[k][2] - BOX[k][0]))
    panel_label(s, x - 0.15, y2p - 0.05, k)
    lab, stops = heads[k]
    pill(s, x + 0.55, y2p, w2 - 0.75, 0.40, lab, stops, size=12)

# ---- overlay on (f): NDT window, peak and valley (pixel positions measured on the image)
fx, fy, k = pos["f"]
P = lambda px, py: (fx + k * px, fy + k * py)
PEAK = (343, 79)       # V_G ~ 0.07 V
VALLEY = (521, 456)    # V_G ~ 0.62 V
FRAME_T, FRAME_B = 41, 494
xa, ya = P(PEAK[0], FRAME_T + 2)
xb, yb = P(VALLEY[0], FRAME_B - 2)
band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(xa), Inches(ya), Inches(xb - xa), Inches(yb - ya))
set_fill(band, stops=[(0, HOLE, 22), (100, ELEC, 22)], ang=0)
no_line(band)
band.name = "NDT window"
# the source PNG has a transparent background, so the band goes behind the picture and the curves stay crisp
sp_tree = s.shapes._spTree
sp_tree.remove(band._element)
sp_tree.insert(2, band._element)
text(s, xa, ya + 0.04, xb - xa, 0.3, "NDT", size=13, bold=True, color="5B4C9A", align="c")
frame_r = fx + k * 613
for (px, py), col, lab, sub, (tx, ty) in [
        (PEAK, PEAK_C, "Peak", "MC = 2.4 %", (fx + k * 172, fy + k * 46)),
        (VALLEY, VALLEY_C, "Valley", "MC = 6.4 %", (frame_r + 0.12, fy + k * 330))]:
    cx, cy = P(px, py)
    oval(s, cx, cy, 0.30, col, fill_alpha=18, w=2.0)
    text(s, tx, ty, 1.3, 0.5, [[(lab, {"bold": True, "color": col, "size": 12})],
                               [(sub, {"color": col, "size": 11})]])
    if lab == "Valley":
        connector(s, tx - 0.02, ty + 0.45, cx + 0.12, cy - 0.12, col, 1.0)
text(s, fx + 0.15, y2 + k * 626 + 0.02, w2 - 0.3, 0.3,
     "circles: bias points of the MC measurements (Fig. 3), MC at 100 mT", size=11, italic=True, color=GREY, align="c")

# ---- draft caption
text(s, X0 - 0.6, 11.35, WTOT + 1.2, 1.6, [
    [("Figure 1. ", {"bold": True}),
     ("Chemical structures of (a) BBL (n-type) and (b) P(g2T-T) (p-type). (c) Schematic of the lateral "
      "BBL | P(g2T-T) heterojunction electrolyte-gated transistor (ionogel electrolyte, PEDOT:PSS gate). "
      "Transfer characteristics of (d) BBL (V", {}), ("D", {"sub": True}), (" = 0.6–1 V), (e) P(g2T-T) (V", {}),
     ("D", {"sub": True}), (" = −0.1 to −0.5 V) and (f) the heterojunction device (V", {}), ("D", {"sub": True}),
     (" = −0.1 to −0.3 V). The shaded window in (f) marks the negative differential transconductance (NDT) "
      "between the current peak and valley; circles mark the bias points used for the magnetoconductance "
      "measurements in Fig. 3. [DRAFT — please check panel (d) assignment.]", {})]],
    size=14, font="Times New Roman")

# =========================================================== Figure 3 (new)
tr = json.load(open(UF + "trace_data.json"))
mc = json.load(open(UF + "mc_data.json"))
s3 = blank_slide()
text(s3, 1.88, 0.22, 6.0, 0.64, [[("Figure 3", {"bold": True}), ("  (redesigned — new page)", {"size": 16, "color": GREY})]],
     size=28, font="Times New Roman")

# (a) mechanism (reuse the picture already in the deck)
ax, ay, aw = 5.6, 1.0, 10.2
from PIL import Image
mw, mh = Image.open(UF + "x/mech.png").size
s3.shapes.add_picture(UF + "x/mech.png", Inches(ax), Inches(ay), Inches(aw), Inches(aw * mh / mw))
panel_label(s3, ax - 0.35, ay - 0.35, "a")
a_bottom = ay + aw * mh / mw


# ---- redraw the two legend icons under (a) as native vector shapes (the raster ones look clipped)
A_NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'


def _mix(c, other, t):
    a = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(other[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def radial(shape, stops, rect=(50000, 50000, 50000, 50000)):
    spPr = shape._element.spPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        for e in spPr.findall(qn(tag)):
            spPr.remove(e)
    gs = "".join(f'<a:gs pos="{p}"><a:srgbClr val="{c}">' + ("" if al is None else f'<a:alpha val="{al}"/>')
                 + "</a:srgbClr></a:gs>" for p, c, al in stops)
    l, t, r, b = rect
    el = etree.fromstring(f'<a:gradFill {A_NS} rotWithShape="1"><a:gsLst>{gs}</a:gsLst>'
                          f'<a:path path="circle"><a:fillToRect l="{l}" t="{t}" r="{r}" b="{b}"/></a:path></a:gradFill>')
    spPr.find(qn("a:prstGeom")).addnext(el)


def sphere(sl, cx, cy, d, base, label, fsize):
    o = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2), Inches(d), Inches(d))
    radial(o, [(0, _mix(base, "FFFFFF", 0.5), None), (30000, _mix(base, "FFFFFF", 0.15), None),
               (70000, base, None), (100000, _mix(base, "000000", 0.18), None)],
           rect=(30000, 25000, 70000, 75000))
    no_line(o)
    soft_shadow(o, blur=4, dist=1.5, alpha=25)
    tf = o.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT
    r.font.size = Pt(fsize)
    r.font.bold = True
    r.font.color.rgb = RGBColor.from_string("FFFFFF")
    return o


def halo(sl, cx, cy, w, h, color):
    o = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h))
    radial(o, [(0, color, 85000), (55000, color, 55000), (100000, color, 0)])
    no_line(o)
    return o


kpx = aw / mw                                 # inches per image pixel
PXY = lambda px, py: (ax + kpx * px, ay + kpx * py)
for (x0, x1) in [(58, 197), (498, 634)]:      # cover the raster icons (white page background)
    X0_, Y0_ = PXY(x0, 708)
    X1_, Y1_ = PXY(x1, mh)
    cov = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X0_), Inches(Y0_), Inches(X1_ - X0_), Inches(Y1_ - Y0_))
    set_fill(cov, solid="FFFFFF")
    no_line(cov)
    cov.name = "cover raster legend icon"
# polaron recombination  p + n -> 0
hx, hy = PXY(128, 742)
halo(s3, hx, hy, kpx * 132, kpx * 54, "F4B55A")
sphere(s3, *PXY(114, 742), kpx * 31, "4F86D2", "+", 10)
sphere(s3, *PXY(144, 742), kpx * 31, "DA5A57", "−", 10)
# bipolaron recombination (sink)  b + n -> p
hx, hy = PXY(566, 742)
halo(s3, hx, hy, kpx * 132, kpx * 54, "4FC1BC")
sphere(s3, *PXY(549, 742), kpx * 41, "2E3E86", "2+", 10)
sphere(s3, *PXY(586, 742), kpx * 31, "DA5A57", "−", 10)


def style_axis(axis, title, lo, hi, major, fmt="General", size=12, ttl_size=13, crosses=None):
    axis.minimum_scale, axis.maximum_scale, axis.major_unit = lo, hi, major
    axis.has_major_gridlines = False
    axis.has_minor_gridlines = False
    axis.major_tick_mark = XL_TICK_MARK.OUTSIDE
    axis.minor_tick_mark = XL_TICK_MARK.NONE
    axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    axis.tick_labels.font.size = Pt(size)
    axis.tick_labels.font.name = FONT
    axis.tick_labels.font.color.rgb = RGBColor.from_string(INK)
    axis.tick_labels.number_format = fmt
    axis.tick_labels.number_format_is_linked = False
    axis.format.line.color.rgb = RGBColor.from_string(INK)
    axis.format.line.width = Pt(1.25)
    axis.has_title = True
    tf = axis.axis_title.text_frame
    tf.text = ""
    p = tf.paragraphs[0]
    for rt, f in title:
        r = p.add_run()
        r.text = rt
        r.font.size = Pt(ttl_size)
        r.font.name = FONT
        r.font.bold = False
        r.font.color.rgb = RGBColor.from_string(INK)
        if f.get("sub"):
            r._r.get_or_add_rPr().set("baseline", "-25000")
        if f.get("sup"):
            r._r.get_or_add_rPr().set("baseline", "30000")
        if f.get("italic"):
            r.font.italic = True


def manual_plot(chart, x, y, w, h):
    pa = chart._chartSpace.find(".//" + qn("c:plotArea"))
    lay = pa.find(qn("c:layout"))
    if lay is None:
        lay = etree.SubElement(pa, qn("c:layout"))
        pa.remove(lay)
        pa.insert(0, lay)
    for ch in list(lay):
        lay.remove(ch)
    ml = etree.SubElement(lay, qn("c:manualLayout"))
    for tag, val in [("layoutTarget", "inner"), ("xMode", "edge"), ("yMode", "edge"),
                     ("x", x), ("y", y), ("w", w), ("h", h)]:
        etree.SubElement(ml, qn("c:" + tag)).set("val", str(val))


def transparent_chart(chart):
    cs = chart._chartSpace
    for tag in ("c:chart",):
        pass
    sp = cs.find(qn("c:spPr"))
    if sp is None:
        sp = etree.SubElement(cs, qn("c:spPr"))
    sp.append(etree.fromstring('<a:noFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
    sp.append(etree.fromstring('<a:ln xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/></a:ln>'))
    # chartSpace spPr must precede txPr / externalData etc.
    cs.remove(sp)
    ch = cs.find(qn("c:chart"))
    ch.addnext(sp)
    pa = cs.find(".//" + qn("c:plotArea"))
    psp = pa.find(qn("c:spPr"))
    if psp is None:
        psp = etree.SubElement(pa, qn("c:spPr"))
    psp.append(etree.fromstring('<a:noFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))


def series_line(ser, color, w=1.5, smooth=False, marker=None, msize=7, line=True, dash=None):
    ser.smooth = smooth
    if line:
        ser.format.line.color.rgb = RGBColor.from_string(color)
        ser.format.line.width = Pt(w)
        if dash:
            ln = ser.format.line._get_or_add_ln()
            ln.append(etree.fromstring(f'<a:prstDash xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="{dash}"/>'))
    else:
        ser.format.line.fill.background()
    if marker is None:
        ser.marker.style = XL_MARKER_STYLE.NONE
    else:
        ser.marker.style = marker
        ser.marker.size = msize
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(color)
        ser.marker.format.line.color.rgb = RGBColor.from_string("FFFFFF")
        ser.marker.format.line.width = Pt(0.75)


# (b) MC vs B with fits
bx, by, bw, bh = 16.35, 0.95, 5.6, 5.0
panel_label(s3, bx - 0.15, ay - 0.35, "b")
cd = XyChartData()
fitB = np.linspace(0, 100, 101)
names = []
for key, col, mk in [("valley", VALLEY_C, XL_MARKER_STYLE.SQUARE), ("peak", PEAK_C, XL_MARKER_STYLE.CIRCLE)]:
    (A, B0), _ = mc[key]["nonLor B^2/(B+B0)^2"]
    sr = cd.add_series(f"{key} fit")
    for b in fitB:
        sr.add_data_point(float(b), float(A * b * b / (b + B0) ** 2))
    sr = cd.add_series(key.capitalize())
    for b, m in zip(mc[key]["B"], mc[key]["MC"]):
        sr.add_data_point(b, m)
gf = s3.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(bx), Inches(by), Inches(bw), Inches(bh), cd)
ch = gf.chart
ch.has_legend = False
ch.font.name = FONT
cols = [VALLEY_C, VALLEY_C, PEAK_C, PEAK_C]
for i, ser in enumerate(ch.plots[0].series):
    if i % 2 == 0:
        series_line(ser, cols[i], w=1.75, smooth=True)
    else:
        series_line(ser, cols[i], line=False, marker=XL_MARKER_STYLE.SQUARE if i == 1 else XL_MARKER_STYLE.CIRCLE, msize=8)
style_axis(ch.category_axis, [("B (mT)", {})], 0, 100, 20)
style_axis(ch.value_axis, [("MC (%)", {})], 0, 8, 2)
PX, PY, PW, PH = 0.17, 0.05, 0.78, 0.78
manual_plot(ch, PX, PY, PW, PH)
transparent_chart(ch)
# labels inside plot (data coords -> slide)
d2s = lambda b, m: (bx + bw * (PX + PW * b / 100), by + bh * (PY + PH * (1 - m / 8)))
(Av, B0v), (eAv, eB0v) = mc["valley"]["nonLor B^2/(B+B0)^2"]
(Ap, B0p), (eAp, eB0p) = mc["peak"]["nonLor B^2/(B+B0)^2"]
x_, y_ = d2s(62, 7.75)
text(s3, x_, y_, 2.2, 0.35, [[("■ ", {"color": VALLEY_C}), ("Valley", {"bold": True, "color": VALLEY_C})]], size=12)
text(s3, x_, y_ + 0.27, 2.2, 0.3, [[(f"B", {"italic": True, "color": VALLEY_C}), ("0", {"sub": True, "color": VALLEY_C}),
                                    (f" = {B0v:.1f} ± {eB0v:.1f} mT", {"color": VALLEY_C})]], size=10)
x_, y_ = d2s(62, 3.55)
text(s3, x_, y_, 2.2, 0.35, [[("● ", {"color": PEAK_C}), ("Peak", {"bold": True, "color": PEAK_C})]], size=12)
text(s3, x_, y_ + 0.27, 2.2, 0.3, [[(f"B", {"italic": True, "color": PEAK_C}), ("0", {"sub": True, "color": PEAK_C}),
                                    (f" = {B0p:.1f} ± {eB0p:.1f} mT", {"color": PEAK_C})]], size=10)
x_, y_ = d2s(30, 0.95)
text(s3, x_, y_ - 0.05, 3.6, 0.35, [[("MC = MC", {"size": 11}), ("∞", {"sub": True, "size": 11}),
                                     (" B", {"italic": True, "size": 11}), ("2", {"sup": True, "size": 11}),
                                     ("/(|", {"size": 11}), ("B", {"italic": True, "size": 11}), ("| + ", {"size": 11}),
                                     ("B", {"italic": True, "size": 11}), ("0", {"sub": True, "size": 11}),
                                     (")", {"size": 11}), ("2", {"sup": True, "size": 11})]], color=GREY, size=11)

# (c) time traces with B(t) protocol strip
ty0 = max(a_bottom, by + bh) + 0.65
tw, th, tg = 7.6, 4.15, 0.75
tx0 = 5.6
ON = [(89.1, 119.1), (149.1, 179.1), (209.1, 239.1), (269.2, 299.2)]
TPX, TPY, TPW, TPH = 0.14, 0.17, 0.83, 0.62
for j, (key, col, lab, unit, lo, hi, maj, ndp, dI) in enumerate([
        ("valley", VALLEY_C, "Valley", "×10⁻⁶ A", 1.46, 1.64, 0.04, "0.00", 6.55),
        ("peak", PEAK_C, "Peak", "×10⁻⁵ A", 7.95, 8.30, 0.1, "0.0", 2.57)]):
    x = tx0 + j * (tw + tg)
    panel_label(s3, x - 0.15, ty0 - 0.35, "cd"[j])
    t = np.array(tr[key]["t"]); I = np.array(tr[key]["I"])
    m = t <= 325
    # shaded B-on windows behind the chart
    for (t1, t2) in ON:
        X1 = x + tw * (TPX + TPW * t1 / 325)
        X2 = x + tw * (TPX + TPW * t2 / 325)
        r = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X1), Inches(ty0 + th * TPY), Inches(X2 - X1), Inches(th * TPH))
        set_fill(r, stops=[(0, "8FA9D6", 30), (100, "8FA9D6", 8)], ang=90)
        no_line(r)
        # protocol strip (square wave) above
    # B(t) square wave as a freeform line
    ys_hi, ys_lo = ty0 + th * TPY - 0.42, ty0 + th * TPY - 0.12
    T2X = lambda tt: x + tw * (TPX + TPW * tt / 325)
    pts = [(T2X(0), ys_lo)]
    for (t1, t2) in ON:
        pts += [(T2X(t1), ys_lo), (T2X(t1), ys_hi), (T2X(t2), ys_hi), (T2X(t2), ys_lo)]
    pts.append((T2X(325), ys_lo))
    fb = s3.shapes.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
    fb.add_line_segments([(Inches(a), Inches(b)) for a, b in pts[1:]], close=False)
    wave = fb.convert_to_shape()
    wave.fill.background()
    line_of(wave, "3B5BA5", 1.75)
    text(s3, x + 0.05, ys_hi - 0.02, tw * TPX - 0.1, 0.4,
         [[("B", {"italic": True}), (" = 100 mT", {})], [("0", {})]], size=9, color="3B5BA5", align="r")
    # chart
    cd = XyChartData()
    sr = cd.add_series(lab)
    for a_, b_ in zip(t[m], I[m]):
        sr.add_data_point(float(a_), float(b_))
    gfr = s3.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(x), Inches(ty0), Inches(tw), Inches(th), cd)
    c2 = gfr.chart
    c2.has_legend = False
    series_line(c2.plots[0].series[0], col, w=1.25)
    style_axis(c2.category_axis, [("Time (s)", {})], 0, 325, 50, size=11)
    style_axis(c2.value_axis, [("I", {"italic": True}), ("D", {"sub": True}), (f" ({unit})", {})], lo, hi, maj, fmt=ndp, size=11)
    manual_plot(c2, TPX, TPY, TPW, TPH)
    transparent_chart(c2)
    # header + ΔI/I annotation
    pill(s3, x + tw * TPX, ty0 - 0.30, 1.45, 0.34, lab, [(0, col, None), (100, col, None)], size=11)
    text(s3, x + tw * (TPX + TPW) - 2.6, ty0 - 0.30, 2.6, 0.34,
         [[("Δ", {}), ("I", {"italic": True}), ("/", {}), ("I", {"italic": True}), ("0", {"sub": True}),
           (f" = {dI:.2f} %  (100 mT)", {})]], size=11, bold=True, color=col, align="r", anchor="m")

text(s3, tx0 - 0.4, ty0 + th + 0.05, 2 * tw + tg + 0.8, 0.9, [
    [("Figure 3. ", {"bold": True}),
     ("(a) Proposed bipolaron mechanism at the P(g2T-T) | BBL junction. (b) Magnetoconductance versus field at the "
      "valley and peak bias points; lines are fits to MC", {}), ("∞", {"sub": True}),
     (" B²/(|B| + B", {}), ("0", {"sub": True}), (")². (c, d) Drain current under 30 s on/off cycles of B = 100 mT "
      "(shaded) at the valley (c) and peak (d). [DRAFT]", {})]], size=14, font="Times New Roman")

prs.save(DST)
print("saved", DST, "slides:", len(prs.slides))
