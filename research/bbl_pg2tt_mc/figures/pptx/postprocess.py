"""Add log10 scaling to the x (B-field) axes of selected scatter charts in a pptxgenjs deck."""
import re, sys, zipfile, shutil

def fix(src, dst, logx, cross=None):   # logx: {chart: (min,max)}; cross: {chart: (axis_idx, value)}
    cross = cross or {}
    zin = zipfile.ZipFile(src)
    zout = zipfile.ZipFile(dst + ".tmp", "w", zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        if item.filename.endswith('/'):
            continue
        data = zin.read(item.filename)
        m = re.fullmatch(r"ppt/charts/chart(\d+)\.xml", item.filename)
        if m and int(m.group(1)) in logx:
            lo, hi = logx[int(m.group(1))]
            s = data.decode("utf-8")
            new = f'<c:scaling><c:logBase val="10"/><c:orientation val="minMax"/><c:max val="{hi}"/><c:min val="{lo}"/></c:scaling>'
            # first valAx in a scatter chart is the x axis (axPos b)
            s = re.sub(r"(<c:valAx>\s*<c:axId val=\"\d+\"/>\s*)<c:scaling>.*?</c:scaling>", lambda k: k.group(1) + new, s, count=1, flags=re.S)
            data = s.encode("utf-8")
        if m and int(m.group(1)) in cross:
            s = data.decode("utf-8")
            for ax, val in cross[int(m.group(1))]:
                parts = s.split("<c:valAx>")
                parts[ax + 1] = parts[ax + 1].replace('<c:crosses val="autoZero"/>', f'<c:crossesAt val="{val}"/>', 1)
                s = "<c:valAx>".join(parts)
            data = s.encode("utf-8")
        if item.filename == "ppt/charts/chart1.xml":   # dash the 2nd series (escape yield)
            s = data.decode("utf-8"); parts = s.split("<c:ser>")
            if '<a:prstDash val="solid"/>' in parts[2]:
                parts[2] = parts[2].replace('<a:prstDash val="solid"/>', '<a:prstDash val="dash"/>', 1)
            else:
                parts[2] = parts[2].replace("</a:ln>", '<a:prstDash val="dash"/></a:ln>', 1)
            data = "<c:ser>".join(parts).encode("utf-8")
        zout.writestr(item, data)
    zout.close(); zin.close()
    shutil.move(dst + ".tmp", dst)

if __name__ == "__main__":
    fix(sys.argv[1], sys.argv[1], {1: (0.1, 1000), 2: (0.1, 2000)}, {2: [(0, -2)], 4: [(1, 1)]})
