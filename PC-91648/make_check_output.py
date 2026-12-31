"""Check the preserved outputs and assemble the complete review transcript."""
from math import comb
from pathlib import Path
from rectangle_check import bounds


def rows(filename):
    result={}
    for line in Path(filename).read_text().splitlines():
        words=line.split()
        if words and words[0].isdigit() and len(words) >= 8 and words[7] in {"PASS","INCONCLUSIVE"}:
            result[int(words[0])] = words
    return result


def main():
    previous=rows("results/layers-pilot-layered.txt")
    previous.update(rows("results/layers-long-layered.txt"))
    layered=rows("results/layers-final-layered.txt")
    reference=rows("results/layers-ref-layered.txt")
    full=rows("results/certificate.txt")
    replay=rows("results/replay-certificate.txt")
    short_replay=rows("results/audit-layer-replay.txt")
    assert set(layered) == set(range(1,18))
    assert set(previous) == set(range(1,17))
    assert set(reference) == set(range(1,15)) == set(full) == set(replay)
    assert set(short_replay) == set(range(1,13))
    for n in range(1,18):
        r=layered[n]
        m=n+1
        assert int(r[1]) == comb(2*m,m)
        assert int(r[2]) == m*comb(2*m-1,m-1)
        assert int(r[3]) == 2**31 and int(r[4])>int(r[5]) and r[7]=="PASS"
        if n <= 16:
            assert r == previous[n]
        if n <= 14:
            assert r[:8] == reference[n][:8]
            assert full[n] == replay[n]
            assert int(full[n][3])==2**55 and int(full[n][4])>int(full[n][5])
        if n <= 12:
            assert r == short_replay[n]
    assert Path("results/baseline.txt").read_bytes() == Path("results/replay-baseline.txt").read_bytes()
    for n in range(1,8):
        assert Path(f"results/all-{n}.json").read_bytes() == Path(f"results/replay/all-{n}.json").read_bytes()
    assert Path("results/independent-bellman.txt").read_text().count("exact rationals lie in independent integer bounds: PASS") == 7
    assert Path("results/independent-paths.txt").read_text().count("path probabilities match") == 5
    assert Path("results/independent-two-column.txt").read_text().count("PASS") == 14
    assert "symbolic integer Jacobians with absolute determinant 1 511" in Path("results/replay-strip.txt").read_text()
    assert "full rectangles with all competing paths checked 312" in Path("results/replay-strip.txt").read_text()
    assert "511 out of 511" in Path("results/independent-strip.txt").read_text()
    assert "19683" in Path("results/independent-strip.txt").read_text()
    profile=Path("results/independent-layer-profile.txt").read_text().splitlines()
    for line in profile:
        fields=dict(item.split("=",1) for item in line.split())
        r=layered[int(fields["n"])]
        assert int(fields["peak_shapes"])==int(r[8]) and int(fields["peak_tags"])==int(r[9])
    embedded = bounds("results/rectangles17.txt")
    assert len(embedded) == 153
    for n, row in layered.items():
        lo, hi = map(int,row[4:6])
        assert embedded[n,n] == (lo,lo,hi,hi)
    for pair, entry in bounds("results/rectangle-pilot.txt").items():
        assert embedded[pair] == entry
    assert "orientation checks 58 PASS" in Path("results/rectangle-exact-full.txt").read_text()
    thin = Path("results/thin-full.txt").read_text().splitlines()
    assert thin[:65] == Path("results/thin-pilot.txt").read_text().splitlines()
    assert len(thin)==4097
    for length, line in enumerate(thin[1:],1):
        n, low, high, competitor, cut, result = line.split()
        assert int(n)==length and int(high)>=int(low)>int(competitor) and result=="PASS"
        assert int(cut)<=length//2
    assert "4096 cuts checked 4194304" in Path("results/thin-verify-full.txt").read_text()
    integral = Path("results/three-row-exact.txt").read_text().splitlines()
    audit = Path("results/three-row-audit.txt").read_text().splitlines()
    assert "1024 largest ratio (Fraction(18, 23), 2, 1)" in integral[0]
    assert "anchors 32" in integral[1] and "PASS" in integral[1]
    assert "PASS integral identity" in integral[-1]
    assert "1024 maximum (Fraction(18, 23), 2, 1)" in audit[64]
    assert audit[-1].startswith("PASS independent rational clock recurrence")
    for n in range(1, 65):
        reference_n = int(audit[n-1].split("P=")[0].split("=")[1])
        reference_np = float(audit[n-1].split("nP=")[1].split()[0])
        fields = integral[n+2].split()
        assert n == reference_n == int(fields[1]) and fields[4] == "PASS"
        assert abs(reference_np - float(fields[3])) < 2e-15

    sections = [
        ("Original baseline", "results/baseline.txt"),
        ("Exact growth replay", "results/replay-growth.txt"),
        ("Original 2^55 certificate", "results/certificate.txt"),
        ("2^55 certificate replay and resource use", "results/replay-certificate.txt"),
        ("Layered 2^31 certificate, n=1..12", "results/layers-pilot-layered.txt"),
        ("Layered 2^31 certificate, n=13..16", "results/layers-long-layered.txt"),
        ("Coordinator's full layered 2^31 run, n=1..17", "results/layers-final-layered.txt"),
        ("Original algorithm at 2^31, n=1..14", "results/layers-ref-layered.txt"),
        ("Current layered-source replay, n=1..12", "results/audit-layer-replay.txt"),
        ("Independent fixed paths", "results/independent-paths.txt"),
        ("Independent exact Bellman bounds", "results/independent-bellman.txt"),
        ("Independent two-column probabilities", "results/independent-two-column.txt"),
        ("Strip check replay", "results/replay-strip.txt"),
        ("Independent strip check", "results/independent-strip.txt"),
        ("Independent bit-encoding audit", "results/independent-encoding.txt"),
        ("Independent memory profile", "results/independent-layer-profile.txt"),
        ("Translated roots of all rectangles through side 17", "results/rectangles17.txt"),
        ("Resource use of the rectangular run", "results/rectangles17.stderr"),
        ("Independent rational rectangle comparisons", "results/rectangle-exact-full.txt"),
        ("Three-row scalar certificate, scale 2^58", "results/thin-full.txt"),
        ("Resource use of the three-row calculation", "results/thin-full.stderr"),
        ("Independent scalar comparisons and exact forward paths", "results/thin-verify-full.txt"),
        ("Initial integral calculation with anchor 2048", "results/three-row-formula.txt"),
        ("Integral formula, small rational checks and uniform bounds", "results/three-row-exact.txt"),
        ("Independent exact three-clock recursion and strip audit", "results/three-row-audit.txt"),
    ]
    with Path("check_output.txt").open("w") as output:
        print("No checking program for this problem; all checks below are research checks.",file=output)
        print("The independent n=17 memory profile is a small counting calculation; the coordinator's separately recorded run is the n=17 certificate.",file=output)
        print("Full exact per-path probabilities for n=1..7 are in results/all-*.json.",file=output)
        for title, filename in sections:
            print(f"\n===== {title}: {filename} =====",file=output)
            print(Path(filename).read_text(),end="",file=output)
        print("\n===== Cross-file audit =====",file=output)
        print("PASS: all layered gaps positive through n=17; all ten columns agree with the previous run through n=16; same-scale implementations agree through n=14; replay and exact checks agree.",file=output)
        print("PASS: 153 rectangular cases up to exchange, all 17 embedded square comparisons and 4096 three-row lengths.", file=output)
        print("PASS: three-row formula and independent clock audit through 64, all 1024 finite cuts, and rational anchors for the uniform tail argument.", file=output)
    print("PASS: checked all stored outputs and wrote check_output.txt")


if __name__ == "__main__":
    main()
