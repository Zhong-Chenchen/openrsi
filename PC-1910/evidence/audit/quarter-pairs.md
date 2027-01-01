# When a formula constant cannot account for accurate predictions

In the five-or-more-element Materials Project test panel, the two 19-atom crystals with formula H4Na2NiO10Se2 have reference energies −0.9237420071 and −1.4553162571 eV/atom. A predictor restricted to one value per reduced formula must miss at least one crystal by **at least 0.26578 eV/atom**. Every one of the six graph fits (20k and 55k training rows, each with seeds 1910, 1911 and 1912) hits **both** within 0.058 eV/atom. One crystal retains 17/19 poorly covered sites at both sizes.

The tables below describe the initial search with three seeds. In a subsequent test the first pair passed for 5/6 fresh seeds and the second for 1/6. [Test fixed before the twelve new fits](fresh-seed-plan.md) · [Results and misses](fresh-seeds.md)

## Scope and selection

The [original protocol](../../protocol.md) fixes the species-sensitive site distance, development-set cutoff, half and quarter bins and 0.10 and 0.05 eV/atom error tolerances. The subsequent search for same-formula pairs with a gap large enough to rule out all formula constants is exploratory. The primary split uses p < 1/2 versus p ≥ 1/2. We also pooled the quarter bins on either side of each of the three interior boundaries. This retains every structure on a supported formula at a given size. The paired persistence test requires the **same** two structures on opposite sides at both sizes. The lower member can move among bins below the boundary. The data include only formulas represented more than once.

The high member of the first pair has p = 17/19 at both sizes. The partner moves from 11/19 to 7/19. Thus the half split puts both in the high bin at 20k. The 75% boundary separates them at both training sizes. All cuts in (11/19,17/19] would separate this pair at both sizes. For CaFeLaO6V the corresponding interval is (22/30,9/10]. The fixed site-distance threshold is 0.3334180525505748 throughout. It is distinct from the cutoff on the fraction of sites exceeding it.

## Complete persistence counts

For a given tolerance τ, an eligible pair has an absolute reference gap ≥ 2τ. A hit requires strict absolute errors < τ on **both** structures at both sizes. The ensemble is the mean prediction of the three seeds at each size. The all-seed test requires twelve hits individually. The frozen model is a ridge readout of fixed structural features. Each pair can contribute to several comparisons.

| Panel | Cut | Formulas | All pairs | Eligible at 0.10 / 0.05 | Ensemble hits | All-seed hits | Frozen hits |
|---|---:|---:|---:|---:|---:|---:|---:|
| M5 | 1/4 | 26 | 201 | 7 / 9 | 0 / 0 | 0 / 0 | 0 / 0 |
| M5 | 1/2 | 50 | 162 | 19 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M5 | 3/4 | 57 | 98 | 39 / 49 | 2 / 2 | 1 / 1 | 1 / 0 |
| J5 or U5, each | 1/4 | 2 | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| J5 or U5, each | 1/2 | 5 | 21 | 1 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| J5 or U5, each | 3/4 | 1 | 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

For the persistent 75% MP groups, count each crystal once in each size's MAE table. The low and high rows come from the same 57 supported formulas. These are all supported crystals, before applying any energy-gap restriction.

| Training rows | Below 75% MAE | Strict hits < 0.10 | At least 75% MAE | Strict hits < 0.10 |
|---|---:|---:|---:|---:|
| 20,000 | 0.110600 | 43/66 | 0.189390 | 40/75 |
| 55,000 | 0.083875 | 48/66 | 0.136252 | 48/75 |

On the original 50% cut with membership evaluated at each size, the MP ensemble qualifies on 1 of 32 eligible pairs at 20k and 5 of 51 at 55k, out of 735 and 593 total pairs. The all-seed counts are 1 and 3. The lower member of every 55k ensemble hit was high at 20k. The intersection at the primary cut therefore answers a narrower question. The full listing gives denominators, distinct-crystal errors, hits and the identities of all qualifying pairs for each model. [All three panels, both sizes, both tolerances and every cut](quarter-pairs-check.txt)

## Two distinct examples passing all three original seeds at 75%

All numbers are in eV/atom. Row IDs are zero-based positions in the pinned Matbench MP snapshot. The two rows in each pair are ordered by poor fraction. Printed error ceilings round upward and reference floors downward.

| Formula and row IDs | Poor counts at 20k → 55k | Reference gap | Constant floor | Worst of 12 errors | Worst ensemble error | Tolerance |
|---|---|---:|---:|---:|---:|---:|
| H4Na2NiO10Se2, 54101 and 67036 | 11→7 of 19, 17→17 of 19 | 0.53157425 | 0.26578712 | 0.05753892 | 0.02750607 | 0.10 |
| CaFeLaO6V, 120535 and 117233 | 22→22 of 30, 9→9 of 10 | 0.10316953 | 0.05158476 | 0.04589219 | 0.03934505 | 0.05 |

The first pair's ensemble passes both tolerances. Its worst individual fit exceeds 0.05. The second pair has too small a gap to rule out a constant at 0.10. The frozen model misses these pairs with respective worst errors above 0.54 and 0.12. Its single 0.10 certificate is a different pair, F2FeNbNiO4. The additional 0.10 ensemble certificate is AlF2KMg3O10Si3, with one seed error above 0.1018.

For either pair let E be the worst graph error and h half the reference gap. Changing each target by at most ε can increase E by at most ε and decrease h by at most ε. Thus E+ε < τ ≤ h−ε preserves both claims for every perturbation. With forecasts held fixed, ε = 0.04 works for the first pair and ε = 0.0015 for the second. These are arithmetic sensitivity checks. The MP snapshot lacks complete numerical DFT settings. A forecast can exploit any structural feature correlated with the energy. These observations identify neither atomic error contributions nor a universal extrapolation rate.

## Independent checks

From the project root, `python3 -I -B scripts/quarter_pairs.py` reads the original signed prediction tables, coverage rows and label files. It verifies their SHA-256 locks and joins by row identifier. It also independently checks all 204 fixed-half-split rows of the [full tolerance frontier](large-gap-frontier.csv), including empty intervals, flags and overlap with the JARVIS test set. It uses Python's standard library.

For the geometry check, install NumPy 2.0.1 and SciPy 1.14.1. Place the MP archive at the location and hash in [source-hashes.txt](source-hashes.txt). On a separate copy build the training cache with `python3 -B scripts/graphs.py M` then `python3 -B scripts/coverage_sites.py M --orders 5`. Run `python3 -B scripts/check_mp_witness.py`. The check streams the original structures, verifies both formulas, occupancies and energies, reconstructs query descriptors from fractional coordinates and explicit lattice images, and computes all same-species distances against training sites by direct Euclidean search. It uses the existing training features and development distances. All 156 query distances agree with the original search within 10⁻¹⁰. The smallest distance-to-threshold margin on the first pair is above 0.00767. [Script](../../scripts/check_mp_witness.py) · [Complete distances and volumes](mp-witness-check.txt) · [Locked ID table](large-gap-lock.csv)
