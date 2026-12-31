# Independent checks on graph thresholds and histogram assumptions

This 2026-12-30 arithmetic audit uses the retained 99-city aggregate and witness tables. It is an independent check of the specified conditional model, with decimal regression calculations at 80-digit precision and exact integer or rational calculations for edge counts and calibration factors. Strict slope signs are certified separately by the directed-interval outputs in `results/calibration_audit_terra_check.txt`, `results/monotone_interval.txt`, and `results/monotone_verify.txt`. The data and sampling limitations remain those in `notes/calibration_audit_terra.md`.

## Scope of the completion formulas

The two completion formulas in the README and issue apply to finite directed simple graphs with `1 <= U < N`, so there is at least one unsampled vertex. The earlier wording omitted that condition. If `U=N=2` and the sample graph is the two-vertex directed cycle, it already has `L=T=2`. Both formerly unqualified formulas give 4. The 99-city witnesses all satisfy `N>=2U`, and this boundary counterexample does not affect them. The general derivation with `M=N-U>=1` is in `notes/graph_independent_review.md`.

## Different quantifiers

For `R=59478035694/58322711287`, the first positive-slope witness selects a favorable compatible sample edge count in each city. Its predecessor and threshold slopes are approximately `-8.4502083e-9` and `+7.9964937e-9`, with the single total-edge change in Anápolis. A negative completion preserving those same sample counts and any fixed compatible sample topology has slope approximately `-0.07860067585`. At the same `R`, an unfavorable compatible sample-count vector has a maximum possible slope of approximately `-0.00410153452`. The first threshold therefore does not guarantee a positive completion for every compatible sample-count vector.

At the all-count factor `8945234229/8753540587`, the independent script checks all 138,816 individual integer counts across the 99 cities, including exact calibration inequalities and the fixed-topology completion capacity. Its least-favorable vector changes from approximately `-2.5281960e-9` to `+3.1105025e-9` at the threshold. The accompanying proof in `notes/calibration_audit_terra.md` uses the monotonicity of the citywise optimum to cover all Cartesian products of the count intervals. The enumeration is a check on that argument and does not enumerate every multi-city vector.

Closed nearest-hundredth rounding includes both endpoints. Under half-even rounding, the single differing endpoint is Cuiabá's upper sample count, which changes from 298428 to 298427. At the original closed-interval factor the largest slope is then approximately `-9.48e-8`. The half-even threshold is approximately `1.019809229230548`, as independently checked in the original threshold analysis. The workbook's actual tie rule is not established.

## A conditional histogram stress test

The pinned prior work on #14176 reports Rio Branco's histogram mean as 4.040 and states that histograms start at degree one. The histogram files, their match to this workbook graph, and the treatment of zeros have not been independently verified in the present work. [Prior proof](https://github.com/QingyunQian/OpenProblemHunter/blob/65d9dfbca62b392cc150742add6ae92f3f639fc3/problems/interdisciplinary/PC-006118-brazil-gdp-networks/proof.md)

Assume for this example that `U=41122` refers to the same sample vertices, that `z=700` of them have zero sample outdegree, and that the remaining 40422 positive-outdegree vertices have a mean rounding to 4.040. Also require their common total `L` to produce the workbook's reported mean 3.97 under closed nearest rounding. Exact integer arithmetic then gives `163285 <= L <= 163325`. The first threshold's favorable Rio Branco count 163459 is excluded. Keeping the other cities at their favorable endpoints and optimizing the Rio Branco total within this restricted interval gives maximum slope approximately `-9.89435817e-6` at the original factor.

The chosen `z` is an illustrative assumption, not an observed count. A cyclic sampled topology realizes this example with sample indegree and outdegree at most five. Its corresponding city completion passes the existing incident-degree-22 capacity check. The example does not reconstruct the other cities' histograms. Any actual added restrictions can reduce the aggregate feasible set. For a nonempty reduced set, the original lower bound remains valid, while the original positive witness and exact attainability require a fresh check.

## Monotone calibration

The independently recomputed continuous relaxation has its maximizing prefix at 86 and a crossing near `1.3110574262352562669951013518752604`. The retained positive integer witness uses `844659705/644246098` and has slope approximately `+9.74721593e-8`. A second completion with the same compatible sample counts and any fixed compatible sample topology has slope approximately `-0.03930341643`. Each completion uses its own common nonincreasing calibration function across cities. Their sample counts differ from the first, unrestricted threshold's favorable counts in seven cities. These two sets of counts cannot be substituted for one another without checking the construction.

The continuous crossing is a lower bound for the integer problem. The selected finite integer witness is an upper bound. The exact monotone integer threshold remains open. Both the unrestricted and monotone factors express assumptions on citywise correction ratios and do not measure actual calibration error.

## Reproduction, files and failed attempt

The audit was prepared independently in `research_agents/graph_threshold_refutation/`. The exact program was copied without modification to `src/graph_threshold_refutation.py`. From the task directory, using Python 3.10.12 and the listed single-thread environment, run

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B src/graph_threshold_refutation.py > results/graph_threshold_refutation.txt 2> results/graph_threshold_refutation.err
```

The parent replay completed in 0.62 seconds, returned zero, and was byte-identical to the independently saved stdout. Standard error was empty. The program uses no random numbers. The source audit's first attempt incorrectly asserted equality of the monotone and unrestricted favorable sample-count vectors and stopped at that assertion. Its original stdout, traceback, intermediate outputs, commands, and full inputs remain in the local agent directory. The corrected audit compares each selected count against its actual compatible interval and reports the seven differences.

| File | SHA-256 |
| --- | --- |
| `src/graph_threshold_refutation.py` | `b44956a32e9cab13165750f0433bff19b7d8d59615fcf9441941c95bea9e1f04` |
| `results/graph_threshold_refutation.txt` | `9866736f83561a9ddfb4d1d682d3cfc576001238088ada0b40c05ae04cb39c1f` |
| `results/graph_threshold_refutation.err` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `results/calibration_audit_terra_witness.csv` | `bfd75d0ea3a0284552194d4f27d6392430e4387f2a17bd284afd50839117b4f3` |
| `results/monotone_witness.csv` | `fb574c81f3d79d4e794d78f8dba52bd0e3ccb9e522a6ba2d91aeed23f73056e3` |

The individual count check concerns the numerical witness tables. Its decimal slope calculations do not replace the separately retained directed-interval certificates. The fixed-sample-topology proof and small-graph enumeration are in `notes/graph_independent_review.md`.
