"""Independently read the displayed points in Poppler's rendered page coordinates."""
import csv
import math
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def numbers(path):
    return [float(v) for v in re.findall(r"-?(?:\d+\.)?\d+", path)]


def render(source, page, directory):
    out = Path(directory) / f"page-{page}.svg"
    subprocess.run(["pdftocairo", "-f", str(page), "-l", str(page), "-svg",
                    str(source), str(out)], check=True)
    nodes = ET.parse(out).iter()
    return [x.attrib for x in nodes if x.tag.endswith("path") and
            "style" in x.attrib and "d" in x.attrib]


def total_rates(paths):
    # Calibrate the first panel's ten y-ticks by a least-squares straight line.
    ticks = []
    lines = []
    for node in paths:
        if "transform" not in node:
            continue
        x, _, _, y, _, y0 = numbers(node["transform"])
        if abs(x-.07) > .0001 or y0 > 300:
            continue
        coords = numbers(node["d"])
        if len(coords) == 8 and abs(coords[0]-441) < .1 and abs(coords[2]-472.5) < .1:
            ticks.append(y0 + y * coords[1])
        if len(coords) in (10,12) and abs(coords[4]-3230) < .1 and abs(coords[6]-1835.5) < .1:
            lines.append([y0+y*a for a in coords[5::2]])
    assert len(ticks) == 10 and list(map(len,lines)) == [4,4,3,3]
    middle = sum(ticks)/10
    slope = sum((t-middle)*(20*j-90) for j,t in enumerate(ticks))/sum((t-middle)**2 for t in ticks)
    return [[110 + slope*(t-middle) for t in line] for line in lines]


def spectral_panels(paths):
    frames = []
    marks = {}
    for node in paths:
        xy = numbers(node["d"])
        if "transform" in node and len(xy) == 10 and "Z M" in node["d"]:
            a, _, _, b, left, base = numbers(node["transform"])
            if left > 200 or abs(a-.07) > .0001 or xy[4]-xy[0] < 2500:
                continue
            frame = left+a*xy[0], left+a*xy[4], base+b*xy[1], base+b*xy[3]
            if frame not in frames:
                frames.append(frame)
        elif "fill:rgb" in node["style"] and len(xy) == 10:
            rgb = numbers(node["style"].split("rgb(")[1].split(")")[0])
            if len(rgb) == 3 and min(rgb) == max(rgb) and 25 < rgb[0] < 85:
                x, y = (xy[0]+xy[4])/2, (xy[1]+xy[5])/2
                if x < 300 and math.isclose(abs(xy[2]-xy[0]),2.205,abs_tol=.01):
                    marks.setdefault(rgb[0],[]).append((x,y))
    assert len(frames) == 2
    for x0,x1,top,bottom in sorted(frames, key=lambda f:f[2]):
        rows = []
        for color in sorted(marks):
            obs = []
            for x,y in marks[color]:
                energy = (x-x0)*70/(x1-x0)
                if top-.1 <= y <= bottom+.1 and abs(energy%1-.5)<.02:
                    obs.append((int(energy), (bottom-y)/(bottom-top)))
            assert [i for i,_ in sorted(obs)] == list(range(70)), (color,len(obs))
            rows.append([value for _,value in sorted(obs)])
        yield rows


def verify(pdf):
    # Keep even transient rendered pages inside the topic workspace.  The
    # source article itself is a separately supplied, checksum-pinned input.
    with TemporaryDirectory(dir=ROOT / "results") as directory:
        rates = total_rates(render(pdf,11,directory))
        panels = [panel for page in (12,13) for panel in spectral_panels(render(pdf,page,directory))]
    assert list(map(len,panels)) == [4,4,3,3]
    data = {}
    with (ROOT/"data/akaho_rates.csv").open() as stream:
        for row in csv.DictReader(stream):
            key = row["mass_solar"], row["ordering"], int(row["mdot_milli_solar_per_s"])
            data.setdefault(key, []).append(row)
    total_errors, errors = [], []
    for index, height in enumerate((7.,2.,4.,1.5)):
        mass = "1.98" if index<2 else "1.41"
        order = "normal" if index%2 == 0 else "inverted"
        for j, observed in enumerate(panels[index]):
            rows = data[mass,order,(10,5,2,1)[j]]
            total_errors.append(abs(float(rows[0]["total_per_s"])-rates[index][j]))
            for i,(point,row) in enumerate(zip(observed,rows,strict=True)):
                assert int(row["bin_low_MeV"]) == i
                errors.append(abs(point*height-float(row["bin_per_s"]))/float(row["per_plot_unit"]))
    assert len(errors) == 980 and len(total_errors) == 14
    print("Page-space check",len(errors),"max units",max(errors),
          "total rates",len(total_errors),"max events/s",max(total_errors))
    assert max(errors) < .1 and max(total_errors) < .05
    print("PASS independent Poppler reconstruction of three pages")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
