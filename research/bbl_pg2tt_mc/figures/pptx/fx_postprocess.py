"""Turn tagged shapes into shaded spheres / gradient regions / glowing bursts (stays native & editable)."""
import re, sys, zipfile, shutil

def mix(h, t, f):  # blend hex h toward hex t by fraction f
    a = [int(h[i:i + 2], 16) for i in (0, 2, 4)]; b = [int(t[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * f):02X}" for x, y in zip(a, b))

SOLID = re.compile(r"<a:solidFill>\s*<a:srgbClr val=\"[0-9A-Fa-f]{6}\"\s*/>\s*</a:solidFill>")

def sphere(c):
    return ('<a:gradFill rotWithShape="1"><a:gsLst>'
            f'<a:gs pos="0"><a:srgbClr val="{mix(c, "FFFFFF", 0.8)}"/></a:gs>'
            f'<a:gs pos="18000"><a:srgbClr val="{mix(c, "FFFFFF", 0.3)}"/></a:gs>'
            f'<a:gs pos="55000"><a:srgbClr val="{c}"/></a:gs>'
            f'<a:gs pos="100000"><a:srgbClr val="{mix(c, "000000", 0.45)}"/></a:gs>'
            '</a:gsLst><a:path path="circle"><a:fillToRect l="28000" t="22000" r="72000" b="78000"/></a:path></a:gradFill>')

def halo(c):
    return ('<a:gradFill rotWithShape="1"><a:gsLst>'
            f'<a:gs pos="0"><a:srgbClr val="{c}"><a:alpha val="85000"/></a:srgbClr></a:gs>'
            f'<a:gs pos="45000"><a:srgbClr val="{c}"><a:alpha val="45000"/></a:srgbClr></a:gs>'
            f'<a:gs pos="100000"><a:srgbClr val="{c}"><a:alpha val="0"/></a:srgbClr></a:gs>'
            '</a:gsLst><a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path></a:gradFill>')

def fx_tail(c):
    return ('<a:gradFill rotWithShape="1"><a:gsLst>'
            f'<a:gs pos="0"><a:srgbClr val="{c}"><a:alpha val="70000"/></a:srgbClr></a:gs>'
            f'<a:gs pos="100000"><a:srgbClr val="{c}"><a:alpha val="0"/></a:srgbClr></a:gs>'
            '</a:gsLst><a:lin ang="0" scaled="0"/></a:gradFill>')

def vgrad(top, bot):
    return ('<a:gradFill rotWithShape="1"><a:gsLst>'
            f'<a:gs pos="0"><a:srgbClr val="{top}"/></a:gs><a:gs pos="100000"><a:srgbClr val="{bot}"/></a:gs>'
            '</a:gsLst><a:lin ang="5400000" scaled="0"/></a:gradFill>')

def process_sp(sp):
    m = re.search(r'<p:cNvPr id="\d+" name="([^"]+)"', sp)
    if not m:
        return sp
    tag = m.group(1).split(":")
    sppr_end = sp.index("</p:spPr>")
    head, tail = sp[:sppr_end], sp[sppr_end:]
    if tag[0] == "sph":
        head = SOLID.sub(lambda _: sphere(tag[1]), head, count=1)
    elif tag[0] == "halo":
        head = SOLID.sub(lambda _: halo(tag[1]), head, count=1)
    elif tag[0] == "tail":
        head = SOLID.sub(lambda _: fx_tail(tag[1]), head, count=1)
    elif tag[0] == "bg":
        head = SOLID.sub(lambda _: vgrad(tag[1], tag[2]), head, count=1)
    elif tag[0] == "glow":
        g = (f'<a:effectLst><a:glow rad="25400"><a:srgbClr val="{tag[1]}"><a:alpha val="45000"/></a:srgbClr></a:glow></a:effectLst>')
        head = re.sub(r"<a:effectLst>.*?</a:effectLst>|<a:effectLst/>", "", head, flags=re.S) + g
    return head + tail

def run(path):
    zin = zipfile.ZipFile(path); tmp = path + ".tmp"
    zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        if it.filename.endswith("/"):
            continue
        data = zin.read(it.filename)
        if re.fullmatch(r"ppt/slides/slide\d+\.xml", it.filename):
            s = data.decode("utf-8")
            s = re.sub(r"<p:sp>.*?</p:sp>", lambda k: process_sp(k.group(0)), s, flags=re.S)
            data = s.encode("utf-8")
        zout.writestr(it, data)
    zout.close(); zin.close(); shutil.move(tmp, path)

if __name__ == "__main__":
    run(sys.argv[1])
