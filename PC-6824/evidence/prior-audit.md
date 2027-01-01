# PC-6824 literature audit of two follow-up studies

Local inspection began at 2026-12-29 16:30:48 UTC. The final numerical cross-check ran at 2026-12-29 16:39:14 UTC. Page numbers count PDF pages from one, including supplements. The material reviewed consists of cached copies of the problem, three arXiv records and their PDFs. All numerical results attributed to a paper below are taken from its text, tables or figures. The calculations here check transcription and internal consistency only. No model was trained and no individual target energy was read.

**Finding.** Li et al. report the OQMD source-size reversal. Zhao and Li investigate target support and element priors on MP. Xiao and Tadano intervene on source coverage at fixed sample count in two frozen representations. The two follow-ups leave the change in signed H residuals with H-free sample size in end-to-end OQMD ALIGNN unresolved. This conclusion concerns the two identified papers and the available PDF material. The problem lists Li et al. as the source and Xiao and Tadano as progress. [Problem statement and sources](https://openrsi.foundation/openrsi-physics/commons/p/PC-006824/)

## Reference point in Li et al.

*Probing out-of-distribution generalization in machine learning for materials*, v1, 10 June 2024. The two later papers cite the journal article as *Communications Materials* 6, 9 (2025). The date and figure numbers here refer to the preprint. [Li et al.](https://arxiv.org/abs/2406.06489v1)

- **Dataset and naming.** PDF pp. 9–11, Methods IV.A, Data availability, ref. 38, identify the previous *Exploiting redundancy* archive, Zenodo record 8200972, and state OQMD v1.6, published in November 2023, with entries above 5 eV/atom removed. The supplement nevertheless labels the example plots “OQMD21” on PDF p. 30, Fig. S20. Xiao and Tadano also use OQMD21. The name alone cannot establish the exact dump, ordering, IDs or preprocessing. The p. 10 preprint Code availability text contains a placeholder. [Li et al., PDF](https://arxiv.org/pdf/2406.06489v1)
- **Comparison population.** PDF p. 2, Table I, reports OQMD ALIGNN MAE 0.020 eV/atom and R² 0.998 for a random 8:2 split of the entire data. PDF p. 7 describes random size subsamples from 80% of the element-free data, reserving 20% as ID and all element-bearing structures as OOD, illustrated with F. A representative dashed ID line appears in Fig. 5d–e. Neither the full-data random-split table nor the dashed curve supplies a table of H-specific ID values and split IDs. The text gives no numerical training seeds or nesting guarantee.
- **Observed effect.** PDF p. 7 Fig. 4c presents the OQMD H representation projection. PDF p. 8 Fig. 5e–f reports an approximately fivefold H MAE increase over about 10⁴ to 10⁶ source examples and a broader, positively shifted prediction-minus-reference distribution at 1%, 33% and 100% of the source pool. The H curve first falls at smaller sizes. PDF pp. 29–30, Figs. S19–S20, extend these plots. Fig. 5c on p. 8 concerns epochs on JARVIS. Treat the endpoint sizes and ratio as rounded descriptions.
- **Settings and label exposure.** PDF p. 9 gives two ALIGNN layers, two GCN layers, batch 16, 25 epochs, layer normalization and other settings inherited from the cited implementation. Its hyperparameter search used a random ID validation set from the whole dataset before applying a shared configuration to all OOD tasks. This leaves H exclusion from historical tuning unverified. Methods IV.B fits a second XGB to errors on the whole dataset for SHAP attribution, including held-out labels. That diagnostic has access to targets and concerns XGB. The PC-6824 constraint applies to new fitting and selection.

## Zhao and Li, arXiv 2609.00915v3

*Origins and limits of chemical extrapolation in materials graph neural networks*, revised 21 December 2026. PDF pp. 2–3 and p. 20 ref. 21 connect the six selected tasks to Li's earlier work. Xiao and Tadano p. 18 ref. 20 cites this arXiv ID under an earlier title. The local v3 supplement is part of the 45-page PDF. [Zhao and Li](https://arxiv.org/abs/2609.00915v3) · [PDF](https://arxiv.org/pdf/2609.00915v3)

### Population, optimization and selection

| Locator | Checked detail |
| --- | --- |
| pp. 3–4, Table 1, pp. 12–13, 37–39, Tables S16–S18 | Materials Project 2021.11.10, formation energy per atom, filter above 5 eV/atom, 146,323 structures. Leave Pt, I, B, H, O or F out. For H, 108,784 training and 27,196 validation structures exclude H. H pool 10,343. Training contains 39,352 chemical systems and 77,216 reduced formulas. |
| pp. 13, 18, 22, Fig. 1 legend, p. 37, Table S16 | The common H test contains 7,631 structures after excluding the union of 2,712 ever added back across experiments, including pure H. This common population also applies to the zero-shot comparisons. |
| pp. 13–14 | Primitive cells, up to 20 incoming neighbors per atom within 7 Å including periodic images. Two ALIGNN plus two graph convolution layers, node width 256, 16 distance bins and 40 angle bins. Batch 16, MSE, AdamW, peak learning rate 0.001, weight decay 0.00001, OneCycleLR pct_start 0.3, div_factor 25, final_div_factor 10000, 25 epochs, mixed precision with float32 outputs and loss. Each run recomputes target mean and sample SD on its training split. The lowest H-free validation RMSE selects the checkpoint. These details describe this MP implementation. |
| pp. 13, 17–18, 22–24, Fig. 4 legend and Table S2 | Zero-shot main comparisons use initialization seeds 0, 42, 123 on a common partition. For positive n, main runs use training seed 42 and sampling seeds 13, 29, 43, with nested prefixes of each target permutation. Error bars denote sample SD across the relevant three replicates. Different sources of variation govern the two regimes. The numerical seed for constructing the initial source train/validation partition is unspecified in these passages. |

### Results and overlap boundaries

All MAEs below are in eV/atom. Each locator refers to this preprint.

- **Zero-shot features.** Table 2 p. 5, Fig. 2A p. 6 and its legend p. 22, Table S7 p. 30. H MAEs for fixed-zero, one-hot, atomic number alone, atomic number plus period/group, k-hot and continuous are respectively 2.399 ± 0.228, 2.780 ± 0.234, 0.479, about 0.50, 1.605 ± 0.177 and 1.878 ± 0.434. The plain atomic-number entry is identifiable in the rendered Fig. 2A. Reporting the best H value across these alternatives is retrospective. The separate 0.880 label-informed reference uses embeddings from a random-split formation-energy model exposed to H compounds, then freezes them (pp. 4, 6, 14). It fails the strict target-label condition.
- **Descriptor perturbations and spectral priors.** Pp. 7–8, 14–16, 25–29, Fig. S1 and Tables S3, S5–S6. The matched continuous deletion experiment gives 1.876 to 0.710 on removing covalent radius. The 1.876 is specific to the matched comparison. Other established controls include permutations, matched random features, monotone transforms and grouped ablations. The graph combines an RBF similarity of standardized element attributes with periodic adjacency and uses 16 nontrivial spectral coordinates. It is constructed without formation energies. The H ablation uses five paired seeds (0, 42, 123, 71, 101), giving 0.731 ± 0.109 for the original graph, 1.067 ± 0.103 without adjacency, 1.902 ± 0.201 for adjacency alone and 0.555 ± 0.115 for direct descriptors. The authors explicitly report inconsistent paired signs for several smaller H differences. Keep this five-seed table distinct from the main three-seed comparisons.
- **Architecture and target support.** Pp. 8–11, 22, 30–33, Figs. 4–5 and S3, Tables S7–S11. At zero shot the H means are RF 0.782 ± 0.007, CGCNN without message passing 0.279 ± 0.007, CGCNN 1.303 ± 0.332 and ALIGNN 1.605 ± 0.177. The no-message-passing architecture is a CGCNN variant. The learning curve varies the number n of **labeled target structures** added to a fixed source base, using n = 0, 2, 4, 10, 100, 1000 for k-hot ALIGNN. At n = 2, 4, 10 the H means are 0.367 ± 0.142, 0.167 ± 0.045, 0.134 ± 0.005. At n = 10 the authors report 94.5% of the n = 1000 gain. Supervised additions, including pure H (p. 28 Table S4), affine or constant corrections and frozen-initial-layer retraining with ten target labels lie outside the PC-6824 fitting rule.
- **Offset and atom-level controls.** Pp. 16–17, 24, 33–37, Figs. S4–S5 and Tables S12–S15. Moving two H-free validation examples into training gives 1.452 ± 0.067 from the training-seed-42 reference 1.555 (sampling 13 and 43). Fitting an H-fraction offset on two labeled H examples gives 0.935, 0.978, 2.259 across seeds 13, 29, 43. H-role offsets give 0.777, 0.765, 0.929, versus full retraining at 0.301, 0.271, 0.531. The seed-13 role fit is underdetermined and uses a minimum-norm solution. The paper reports a 2,000-structure k-hot decomposition of the change after two labeled additions, assigning signed shares 0.288, 0.309, 0.403 to H, first shell and remaining atoms. The seven H pairs share models. These are prediction changes under supervised add-back and lack a physical atomic-energy interpretation. They cannot identify the effect of increasing H-free N.
- **H heterogeneity.** Pp. 17 and 40–45, Tables S21–S25. Zero-shot H means across ascending H-fraction groups are 0.947, 1.679, 2.157, 1.667. The third group peaks. Metal-neighbor and O-neighbor groups give 0.518 and 1.828 with counts 636 and 4,553. The study also groups by constituent count, crystal system and primitive-cell size. These are associations under a single source partition, with potentially correlated covariates. The tables give absolute errors, leaving residual sign unidentified.

**Independent arithmetic check.** Weighting each printed H group mean by its group count reconstructs the common-set mean. For a fixed group partition weighting commutes with taking a mean over the same runs. All five partitions sum to 7,631. The arithmetic below operates on the rounded printed means, with no resampling.

| Table | Groups | Reconstructed n = 0 | Reconstructed n = 2 |
| --- | ---: | ---: | ---: |
| S21 | 4 | 1.605463 | 0.367691 |
| S22 | 8 | 1.605505 | 0.367195 |
| S23 | 4 | 1.605647 | 0.367644 |
| S24 | 7 | 1.605552 | 0.367378 |
| S25 | 4 | 1.605494 | 0.367546 |

The maximum absolute discrepancy against Table S7 is below 0.0007. Rounding each group mean and the printed overall mean to 0.001 permits a combined discrepancy up to 0.001. Intersecting ±0.0005 intervals around the weighted means and the S7 mean, also including the S13 mean at n = 2, gives approximate compatible intervals [1.605147, 1.605500] and [0.367191, 0.367500]. These are rounding bounds conditional on nearest rounding and identical weighting, with endpoints displayed to six decimals. They carry no sampling confidence interpretation. Table S13’s three full-retraining rows average 0.367667 with sample SD 0.142244 when calculated from the printed values.

**Entry points.** PDF p. 18 links the authors’ processing and training code and the MP processed data. Hyperlinks were read from the cached PDF annotations. Remote content and repository versions were outside this local review. [Code](https://github.com/SorenGioro/chemiprior) · [Processed data](https://doi.org/10.5281/zenodo.24340849)

## Xiao and Tadano, arXiv 2611.23837v1

*Materials representations organize transferable supervision for chemical extrapolation*, 18 November 2026. PDF pp. 2, 5 and 17 ref. 10 build on Li's representation-overlap observations. Pp. 13 and 18 ref. 17 identify the earlier Li *Exploiting redundancy* archive as the dataset source. P. 17 places Supplementary Figs. 1–22 and Supplementary Table 1 in a separate file. The cached 21-page PDF contains only the main paper and references. Claims about the supplemental figures are limited to what the main text says. [Xiao and Tadano](https://arxiv.org/abs/2611.23837v1) · [PDF](https://arxiv.org/pdf/2611.23837v1)

### Representations and label use

- **Data and models.** PDF pp. 3–4 and 13–14, section 4.1. JARVIS22, MP21 and OQMD21, formation energy and bandgap. Engineered features are 273 precomputed Matminer descriptors. The second representation averages 128 scalar features per atom after the first four message-passing layers of frozen eSEN-30M-OAM. The downstream models are RF, XGB and RBF SVR. RF/XGB hyperparameters follow Li ref. 10, SVR uses C = 1, epsilon = 0.1, gamma = scale. The paper reports no task-specific tuning and gives no numerical seeds for the five resamples.
- **Target access.** PDF pp. 6–7 and 13–15. The geometry and sorting use unlabeled probe compounds, including structures with X, standardized across each full dataset. Prediction preprocessing fits standardization on the sampled source training set. Target labels score held-out performance. The method uses target compositions and for some rankings target crystal structures. The paper reports no audit establishing H-free energy supervision in the upstream pretrained model. Distinguish downstream label-free ranking from full pretraining provenance.
- **Rank construction.** PDF p. 6, Eqs. 1–2. Regress each element's five representation centroids on fraction centers 0.1, 0.3, 0.5, 0.7, 0.9 with half-width 0.1. Rank source elements Y by cosine similarity between the fitted directions for X and Y. OQMD serves as the common probe collection for all three prediction datasets. Interdataset mean Spearman rank correlations are 0.92, 0.83, 0.82 for JARVIS–MP, JARVIS–OQMD, MP–OQMD. Controls use pre-message-passing pooled embeddings, embedding cosine, cosine of 22 elemental properties, or same periodic group (pp. 7–10 and 15).

### Distinct sampling designs

| Locator | Fixed or varying quantity | Outcome and interpretation |
| --- | --- | --- |
| pp. 4–5, Fig. 2, pp. 14–15, section 4.2 | 50,000 / 70,000 / 100,000 X-free examples for JARVIS / MP / OQMD, five resamples with fixed test compounds. Eight overlapping fraction windows with centers 0.1 through 0.8, half-width 0.1, at least 50 examples in each. Eligible elements 64 / 72 / 84. | Normalized Sinkhorn separation and R² versus **target fraction**. The scratch ALIGNN and two end-to-end eSEN comparisons use JARVIS formation energies only. A cross-dataset change in sample counts cannot estimate an OQMD size slope. |
| pp. 6–8, Fig. 3, pp. 9–11, Fig. 4a, pp. 15–16, section 4.3 | Five draws of 10,000 X-free compounds per pool. Delete the union of the top 2, 4, 6 overlapping Y-containing subsets, ranks 11–16, or a periodic group. At least 100 test compounds and exclusion of 32 group-3 targets give 60 / 61 / 61 eligible elements. | Each exclusion is paired to a baseline on identical test compounds, fX > 0.4. The main filter removes test compounds containing any top-six Y for that ranking. This filter can differ by ranking. It can leave newly unseen Y in ranks 11–16 or same-group controls. Pool ΔMAE over targets and repetitions, trimming 10% per tail. The paper reports similar conclusions without that filter in the separate supplement. |
| pp. 7–9 and 11, Figs. 3a–b and 4a | OQMD, fixed 10,000. Top-six removal in eSEN geometry raises formation-energy MAE by about 100–110 meV/atom across regressors. Ranks 11–16 shift it by less than 5 meV/atom. Engineered features give about 55–100 and less than 7 meV/atom respectively. | These trimmed aggregate effects concern many held-out elements. They give neither an H-specific deletion effect nor a signed H bias. |
| pp. 10–12, Fig. 4b and Table 1 | Fig. 4b shows seven individual elements, including H, with 10,000 training examples from each full pool and **no source deletion**. Table 1 correlates the mean of the six largest similarities with MAE across elements on filtered fX > 0.4 tests. | OQMD formation-energy Spearman coefficients in RF, XGB, SVR order are −0.39, −0.45, −0.38 for eSEN and −0.41, −0.41, −0.44 for engineered features. The text reports mismatched score and error order within H, N, O, F. No H-specific scaling series is shown. |

**Entry points.** PDF p. 16 annotations supply the exact underscores lost in plain-text extraction. These are paper-provided pointers. Remote contents and licensing were outside the scope of this local review. [Code](https://github.com/nims-spin-theory/Axy_extrapolation) · [Data](https://huggingface.co/datasets/nims-spin-theory/Axy_extrapolation)

## Distinguishing prior evidence from the open claim

The existing literature already covers element descriptors and their perturbations, H-fraction and neighbor strata, target-supervised offset corrections, atom-score decompositions after labeled additions, frozen embeddings, no-message-passing baselines, geometric ranking and fixed-count source exclusion. Merely observing high H MAE or lower error after changing a feature at one size duplicates part of that evidence. An explanation of the requested curve concerns a joint change of signed H bias, H MAE and H-free ID error with source sample count under a specified intervention and H-free training and selection. No such joint intervention is reported in the two follow-ups reviewed here. The absence of this evidence in these sources is a scoped literature finding, independent of whether any particular mechanism is correct.

## Local provenance and commands

The commands ran from the PC-6824 working directory. Python 3.10.12 and Poppler 22.02.0 were used. Re-extracting all PDFs with pdftotext -layout to memory matched the three cached text files byte-for-byte. Poppler emitted a font-type mismatch warning during extraction. A first call yielded before printing all checksums and the same check was repeated to completion. Page 6 of Zhao and Li, page 11 of Xiao and Tadano, and page 8 of Li et al. were additionally rendered to memory to inspect Figs. 2A, 4b and 5 respectively. Cached input hashes follow.

~~~text
62414499c28181d487d921f5f6c4d43de67e417f5a76ec122fd9ef78421c6b8a  local/web/2406.06489.pdf
e4a117a1a9469bb4249acfc7beb968572099fe5091a725198ab3004d94fc0d3d  local/web/2609.00915.pdf
9afe7c0ca9111adbc1cd3c66bf8b18485a8d672904d85c3a3faa0159c21ad298  local/web/2611.23837.pdf
7a80ff3f92bd6ad7d08c180ac77666d1f3c657a63d3a98d9f6c017866fa8b93d  local/web/2406.06489.txt
f594e244cce455899634ff76c017653e9c3bc9087ad72a5319d635fcb5f297b0  local/web/2609.00915.txt
a997c8aff9dcd5974fb6dc6f445a50bbc200f01383657a7eaaaecb084b7d4889  local/web/2611.23837.txt
~~~

<details>
<summary>Complete local literature-inspection commands in call order</summary>

These read-only commands include one failed metadata query and its corrected rerun. The failed invocation split the Python regex across two lines during quoting and returned SyntaxError. A malformed page-reader helper failed at the orchestration layer before reaching a shell, then the reader below succeeded. One long display was truncated, so the affected pages were reread. The initial form-feed delimiter is represented by its Python escape. The three render commands emit base64 JPEGs to the viewer. Private trace bookkeeping and document authoring are outside this list.

~~~sh
date -u +%FT%TZ

ls -ld local/web/2609.00915.txt local/web/2611.23837.txt local/tmp local/trace evidence

ls -lh local/web

python3 -B - <<'PY'
from pathlib import Path
for code in ('2406.06489','2609.00915','2611.23837'):
    pages=Path(f'local/web/{code}.txt').read_text().split('\f')
    print(code)
    for i,page in enumerate(pages,1):
        lines=[x.strip() for x in page.splitlines() if x.strip()]
        if lines:
            print(i,len(page),lines[0][:95],lines[-1][-60:])
PY

rg -n -i 'arxiv|H-containing|hydrogen|alignment|training|scale|source|202[4-6]' local/web/problem.html

rg -n -i 'github|available|code|training size|random seeds?|Li et al.|OQMD|hydrogen' local/web/2609.00915.txt local/web/2611.23837.txt

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 1 <= i <= 11:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 12 <= i <= 18:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 9 <= i <= 11:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 20 <= i <= 24:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 27 <= i <= 32:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 33 <= i <= 41:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 25 <= i <= 26:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2611.23837.txt').read_text().split('\f'),1):
    if 1 <= i <= 8:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2611.23837.txt').read_text().split('\f'),1):
    if 9 <= i <= 12:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2611.23837.txt').read_text().split('\f'),1):
    if 13 <= i <= 21:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

rg -n -i 'seed|split|OQMD|model training|Zenodo|github|Hydrogen|leave-h|epochs|MAE.*train|training.*MAE|inverse|overfitting|learning curve|random|bias|residual' local/web/2406.06489.txt

rg -n 'citation_(date|title|arxiv|version)|comments|Submission history|Submitted on|revised' local/web/2609.00915.html local/web/2611.23837.html local/web/2406.06489.html

pdfinfo -url local/web/2611.23837.pdf

pdfinfo -url local/web/2609.00915.pdf

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2406.06489.txt').read_text().split('\f'),1):
    if 7 <= i <= 10:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

sha256sum local/web/2406.06489.pdf local/web/2609.00915.pdf local/web/2611.23837.pdf local/web/2406.06489.txt local/web/2609.00915.txt local/web/2611.23837.txt

rg -n -i 'seed|early stopp|validation|target-property|top six|without.*labels|held-out H|training sets of|10,000|100,000' local/web/2611.23837.txt

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 42 <= i <= 45:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2406.06489.txt').read_text().split('\f'),1):
    if 29 <= i <= 30:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

sed -n '64,139p' local/web/2406.06489.txt

# Failed metadata query, preserved verbatim
python3 -B - <<'PY'
from pathlib import Path
import re
for code in ('2406.06489','2609.00915','2611.23837'):
    text=Path(f'local/web/{code}.html').read_text()
    print(code,re.findall(r'[vd+]',text),re.findall(r'[Submitted on [^
]+',text))
PY

rg -n -i 'references|source|generalizability|challenge|2609|2611|previous|run|policy|label' local/web/problem.html

python3 -B - <<'PY'
from pathlib import Path
import re
for code in ('2406.06489','2609.00915','2611.23837'):
    text=Path(f'local/web/{code}.html').read_text()
    print(code,re.findall(r'\[v\d+\]',text),re.findall(r'\[Submitted on [^\n]+',text))
PY

python3 -B - <<'PY'
from pathlib import Path
from statistics import mean, stdev
import re
pages=Path('local/web/2609.00915.txt').read_text().split('\f')
for table,pnum in zip(range(21,26),[40,41,42,43,45]):
    rows=[line.split() for line in pages[pnum-1].splitlines() if re.match(r'^\s*H\s',line)]
    weights=[int(row[-8].replace(',','')) for row in rows]
    predicted=[sum(w*float(row[col]) for row,w in zip(rows,weights))/sum(weights) for col in (-6,-3)]
    print(table,len(rows),sum(weights),*(round(x,6) for x in predicted))
    assert sum(weights)==7631
    assert all(abs(x-ref)<0.001 for x,ref in zip(predicted,[1.605,0.367]))
rows=[line.split() for line in pages[33].splitlines() if re.match(r'^\s*H\s',line)]
for i in (3,4,5):
    numbers=[float(row[i]) for row in rows]
    print('S13',i,numbers,round(mean(numbers),6),round(stdev(numbers),6))
print('S16',108784+27196+10343,10343-7631)
PY

which pdftoppm

date -u +%FT%TZ

python3 -B - <<'PY'
import base64,subprocess
pdf=subprocess.check_output(['pdftoppm','-f','6','-l','6','-scale-to','1350','-singlefile','-jpeg','local/web/2609.00915.pdf'])
print(base64.b64encode(pdf).decode())
PY

python3 -B - <<'PY'
import base64,subprocess
pdf=subprocess.check_output(['pdftoppm','-f','11','-l','11','-scale-to','1350','-singlefile','-jpeg','local/web/2611.23837.pdf'])
print(base64.b64encode(pdf).decode())
PY

python3 -B - <<'PY'
import base64,subprocess
pdf=subprocess.check_output(['pdftoppm','-f','8','-l','8','-scale-to','1350','-singlefile','-jpeg','local/web/2406.06489.pdf'])
print(base64.b64encode(pdf).decode())
PY

python3 -B - <<'PY'
from pathlib import Path
for i,page in enumerate(Path('local/web/2609.00915.txt').read_text().split('\f'),1):
    if 19 <= i <= 19:
        print(f'\nPDF p. {i}')
        print('\n'.join(' '.join(line.split()) for line in page.splitlines() if line.strip()))
PY

rg -n -i -C 2 'Exploiting redundancy|Probing out-of-distribution|overfitting to the|contributions of the second' local/web/2406.06489.txt

pdftotext -v

python3 -V

date -u +%FT%TZ

ls -l evidence

python3 -B - <<'PY'
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
for code in ['2406.06489','2609.00915','2611.23837']:
    raw = check_output(['pdftotext','-layout',f'local/web/{code}.pdf','-'])
    same = raw == Path(f'local/web/{code}.txt').read_bytes()
    print(code, same, sha256(raw).hexdigest())
PY

date -u +%FT%TZ

python3 -B - <<'PY'
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
for code in ['2406.06489','2609.00915','2611.23837']:
    raw = check_output(['pdftotext','-layout',f'local/web/{code}.pdf','-'])
    same = raw == Path(f'local/web/{code}.txt').read_bytes()
    print(code, same, sha256(raw).hexdigest())
PY

python3 -B - <<'PY'
from pathlib import Path
import re
pages = Path('local/web/2609.00915.txt').read_text().split('\f')
for col,overall in [(-6,1.605),(-3,0.367)]:
    means = [overall]
    for pnum in [40,41,42,43,45]:
        rows=[line.split() for line in pages[pnum-1].splitlines() if re.match(r'^\s*H\s',line)]
        means.append(sum(int(row[-8].replace(',',''))*float(row[col]) for row in rows)/7631)
    if col == -3:
        means.append(sum(float(line.split()[-1]) for line in pages[33].splitlines() if re.match(r'^\s*H\s',line))/3)
    print(overall,format(max(means)-.0005,'.9f'),format(min(means)+.0005,'.9f'))
PY

date -u +%FT%TZ
~~~

</details>
