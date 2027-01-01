# PC-1910 delivery-document audit

审计模型为 **GPT-6.1 Terra ultra**。审计范围包括 README.md、issue.md、protocol.md、bounds.md、log.md、当前 Git 状态、官方本地 task 包，以及 2026-12-30 新缓存的 #13890 审稿意见。没有改动 README 或 issue。本文件是唯一新增的交付审计文件。

## 输入指纹与当前状态

审计时工作目录为 PC-1910。HEAD 为 f5d7622，提交标题为 Audit review 13890 and preserve interrupted U run。当前状态命令为

~~~sh
git status --short --branch
git log -1 --format='%h %ad %s' --date=iso-strict
~~~

输出显示 evidence/audit/within-bin-review-terra.md 和 evidence/fits/learn-U.txt 有未提交修改，且 U4-20000-graph.csv、U5-20000/55000-{graph,composition}.csv、learn-U-resume.txt 与本审计文件尚未提交。没有 U4/U5-lock.json，也没有 evidence/results/U4 或 evidence/results/U5。工作树仍在变化，以下 U 状态均按这个命令快照记录。

关键文件 SHA-256 如下。

| 文件 | SHA-256 |
| --- | --- |
| README.md | 592515663b93e246c94741e3688a8f11570e4edd8a18b01c25e563f9a651a6bd |
| issue.md | ebb9fa8b6f9790ad8053955ca7aa6b56568b3212c5e1dc4cfcaa3c63953ee19f |
| protocol.md | 083ec17d06222396c52fdf834d889b7ddfa5ce1c10bfa48031b9550896fd41ba |
| bounds.md | ab5b7bd4f0ce776a85fc54df5c52863a0e2f6199b1c798004e56b8a8209985d2 |
| log.md | f8dca78e8ad6f9e62da2b8db0f8b193417188954c1c2de2b0956aba9a1645e1b |
| ../datasets/physics-commons-git/tasks/PC-001910/task.toml | d6960b8091dd5406b0b1e5e6745344b9bdba211d655f65ce1b72e39ba5647698 |
| ../datasets/physics-commons-git/tasks/PC-001910/instruction.md | 323d75a181d143247bc1ca04170305a48f302acaea5fd5a44ab81c1cfe6dde21 |
| ../datasets/physics-commons-git/tasks/PC-001910/tests/README.md | 8e0e3119e8ae97c9508199e36399e466763c616371a1ea5befd134ef3a1c268a |

## Official task package and checker wording

 task.toml sets verification_type = V6, has_checker = false, and explains that submissions receive expert review. tests/README.md says there is no machine checker and no test.sh. instruction.md asks for the exact result, derivation or proof, code and data that reproduce every number, source relations, and an honest partial-result statement when appropriate.

README.md line 3 says Expert review, which is consistent with V6. issue.md lines 23-25 says no checking program for this problem, which is substantively correct, but it does not preserve the more precise no machine checker, expert review V6 wording from the package. The same wording appears in the cached #13890 issue. It should not be read as absence of review or reproduction requirements.

issue.md lines 27-33 still contains the Materials and AI trajectory placeholders. The package requires reproducible materials for review. The current issue also does not point to the local evidence tree, the Terra audit files, or the recorded model interruption.

## Model switch, interruption and Git record

log.md lines 192-194 records the research session resuming after a model interruption under GPT-6.1 Terra ultra, with earlier GPT-6.3 Astra persistent results retained. log.md lines 197-203 records that no interrupted M4 process was still running, that the first M4 lock invocation exited 127 before Python started because of shell placement of environment assignments, and that the corrected lock, score, raw-target replay, reassignment and scale checks passed.

log.md lines 206-212 records the later review audit and an interrupted U training run. The U5 graph seed 1910 process was interrupted at epoch 40 of the 55,000 prefix. The log says the 20,000 graph output and all model archives were saved, while the 55,000 graph prediction and composition or M4 output had not yet been written at interruption. The current working tree now contains uncommitted U5 graph and composition CSVs, so those later files are an additional working-tree increment that is absent from the issue and README and still lacks U locks and score tables.

issue.md lines 49-55 only says GPT-6, Codex session with independent review agents. It does not name GPT-6.3 Astra, GPT-6.1 Terra ultra, the interruption, or the resumed-checkpoint boundary. README.md has no model or interruption metadata. issue.md lines 31-33 leaves the AI trajectory placeholder, so the model switch and interruption are recorded in log.md but are not represented in the proposed delivery form.

## A, MP and M4 results present in evidence but absent from delivery prose

The issue result in issue.md lines 15-17 reports J5 and J4 JARVIS headline values only. It does not report the MP replication, the standardized-reference U path, the B transport diagnostic, the C common-readout status, or the D within-bin audit.

The log now contains the following results.

| Increment | Evidence currently recorded | Delivery gap |
| --- | --- | --- |
| MP M5 | log.md lines 172-176 records graph high-bin hits 105/222 and 195/254, MAE 0.13700945 and 0.09196700, 50 common formulas with 87 LL, 27 HL, 67 HH, graph HH persistence 32, reassignment mean 33.38961, and integrated change -0.010832 with interval [-0.018149,-0.003352]. | No MP result appears in README.md or issue.md. |
| MP M4 | log.md lines 197-203 records graph high-bin hits 2128/2433 and 2201/2491, fixed-support hits 1495/1672 and 1566/1672, graph persistence 1471/1672, exposure change +0.00068013 with interval [-0.00267430,0.00409835], and graph K medians 0.08802 and 0.07503. | No M4 result appears in README.md or issue.md. |
| B | log.md line 188 records graph median residual-gap-over-W changes for J5, J4 and M5. log.md line 201 adds M4 pooled contrasts and scale summaries. bounds.md states the conditional model and points to scale tables. | The issue and README contain no B numbers or conditional interpretation. The protocol requires per-model summaries, pair counts and improvements over direct and tail costs, while the log prose gives mainly graph summaries. |
| C | protocol.md lines 49-57 fixes reassignment, common initial/trained readouts and concentration checks. Basis CSVs and basis locks exist in evidence/estimates, and evidence/fits/basis-J-M5.txt contains fit diagnostics. | log.md line 188 still says C readouts are in progress. There are no C result tables in evidence/results, and score.py only accepts graph, composition and frozen versions. A complete C result cannot be reproduced from the normal scoring entry point. |
| D and within-bin | protocol.md lines 69-76 defines exploratory D. log.md line 190 records the external script and output hashes. evidence/audit/within-bin-review-terra.md replays the external output and finds native J4 HH extreme ordering 12/41 graph versus 27/41 frozen, five-decimal endpoint ambiguities, and a J5 HH frozen better change from 2/3 to 1/3 under relaxed gaps. | The source script and CSV live under ../research/verification/PC-1910, outside this repository. The issue and README do not link the audit or state that D is exploratory and externally sourced. Reproduction depends on an external path and SHA rather than repository files. |

## U reference route and lock gap

protocol.md lines 59-67 requires U5 and U4 to refit every model from scratch, create new locks, score both native and standardized results, repeat C diagnostics, and report the same-setting limitation. log.md lines 178-186 records target shifts above 0.10 eV/atom for 237/20,000 and 672/55,000 U5 rows and 281/20,000 and 701/55,000 U4 rows, plus the four target prefix hashes.

evidence/audit/uniform-review-terra.md verifies the archive, wheel, unary table, Decimal arithmetic, row splits, and four frozen U CSVs. The review reports that graph and composition U outputs and both U locks were absent at its check. The current working tree has since gained U5 graph and composition CSVs and a U4-20000 graph CSV, but still has no U lock or evidence/results/U*. The interrupted U process and the later uncommitted files are both part of the current research history. No U result should be presented as locked until the manifest, score and independent checks exist.

The logged command block at log.md lines 180-184 contains python scripts/uniform.py, python scripts/scales.py J5 J4 M5 and python scripts/basis.py J5 J4 M5. It does not give the U training, resume, lock or score commands. The U route is not reproducible from the README command block or from a single complete log block.

## #13890 review comment from 2026-12-30T02:23:59Z

The new review cache was read without modifying it. The source hashes are

~~~text
../research/cache/check-0.json
 dc33b2d2a10a1cdc70841da3c09c43ad23fabae4dadd3aee8fb8febad3bf3183

../research/cache/check-20261230T033126Z/comments-13890.json
 b02c4d382ba30063294646fcf3fa31d5d549b8bb6869614f9ffd529dfc5db82a
~~~

The complete read-only excerpts are in [#13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) and the local discussion cache. The independent review command was

~~~sh
python3 -B -u scripts/review_13890.py
~~~

The three requested points were checked as follows.

1. **At-most-four-element MAE.** J4 is a strict four-element test with at-most-three-element training. On all 4,064 J4 test crystals, graph ensemble MAE is 0.0919597 at 20,000 and 0.0716454 at 55,000. The trainable composition control is 0.1356319 and 0.1096730. The native frozen ridge is 0.3141770 and 0.3128024. Li et al. Table I gives JARVIS random-split MAE 0.036 ALIGNN, 0.081 GMP, 0.068 LLM-Prop, 0.074 XGB and 0.099 RF eV/atom. The Li table is a different random split, model family and training setup. The J4 values are a descriptive comparison and do not reproduce Table I.

2. **Same-support composition baseline.** On the locked J5 q=.75 support, the original frozen ridge has high-bin 2/19 and 2/18 with MAE 0.3690395 and 0.2970533. The independently rebuilt central-element-fraction ridge reproduces the reviewer values 5/19 and 4/18 with MAE 0.2603696 and 0.3030512. The current graph ensemble gives 14/19 and 14/18 with MAE 0.0783848 and 0.0759567. The current trainable composition control gives 11/19 and 10/18 with MAE 0.1094389 and 0.1394531. The last control uses the A architecture, AdamW and hidden-weight training. It is not the reviewer’s same-ridge central-fraction baseline.

3. **Quantile sensitivity.** The q=.5, .6, .7, .75, .8 and .9 scan is saved in evidence/audit/review-13890-thresholds.csv. For the original frozen ridge, 20,000 high-bin hits are zero at q=.5, .6, .7, .8 and .9, with 2/19 at the locked q=.75. The graph and trainable composition controls have hits on several alternate thresholds, but support is sparse, with only 1, 7, 5, 10 and 3 formulas at q=.5, .6, .7, .8 and .9. The scan does not establish threshold-invariant behavior. issue.md lines 19-21 correctly labels the submission a partial result, while protocol.md line 14 still fixes q=.75 as the prespecified A threshold.

The review’s full MAE table, threshold table and run output are in evidence/audit/review-13890-full-mae.csv, evidence/audit/review-13890-thresholds.csv and evidence/audit/review-13890-run.txt. These review controls must remain distinguished from the locked A contribution.

## Reproducibility command gaps

README.md lines 7-18 documents only the public #13890 replay. The following delivery operations have evidence files but no complete command block in README or issue.

| Operation | Evidence | Missing command detail |
| --- | --- | --- |
| M4 lock and score | evidence/fits/score-M4-lock.txt, score-M4.txt | log.md line 203 names files but does not show the exact corrected score.py M4 --lock, score.py M4 and timing invocation. |
| M4 independent checks | evidence/audit/check-M4.txt, reassign-M4.txt, evidence/geometry/scales-M4.txt | No single replay block for check_scores.py M4 --weights, reassign.py M4 and scales.py M4. |
| U target and model route | uniform-training.txt, frozen-U.txt, learn-U.txt, current U CSVs | No complete uniform, learn, resume, lock, score and independent-check sequence. U is not locked. |
| C readouts | basis-J-M5.txt and basis locks | No scorer or result-table command for initial and trained versions. |
| D within-bin | external within_bin.py and within_bin.csv | The script is outside PC-1910. Only SHA references and an external path are recorded. |
| Final delivery | issue.md lines 27-33 placeholders | No materials URL, no evidence manifest, no redacted trajectory pointer and no fixed commit identifier in the issue draft. |

The official task package does not require a machine checker, but it does require a reader to reproduce every number. The current repository contains enough locked A, MP and M4 evidence for a partial result, while U, C, D source portability and final issue materials remain separate delivery gaps.
