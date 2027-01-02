# PC-4657 selected research-tool trajectory

[session.jsonl](session.jsonl) contains 322 timestamped tool events from
January 1, 2027, 06:36:47.448–17:50:53.982 UTC. The [manifest](manifest.json)
marks this selective excerpt incomplete. Of 163 calls, 159 have a corresponding
result record. The other four are web calls whose results were missing from
the checked sources.

## Finding the experiments and corrections

- Events 1–194 cover the initial problem and code checks, periodic baseline,
  geometric perturbations, two-particle runs and terminal-LP checks.
- Events 195–222 include a failed patch and its correction, the isolation
  calculation, the planar singleton test and its independent sampler.
- Events 223–251 include source lookups, sampling-law checks and replay commands.
- Events 252–289 show the fixed-dimensional calculation, a sampler correction,
  the first interval estimate and the improved midpoint certificate.
- Events 290–320 include source lookups and the log-area verification.
- Events 321–322 record a correction to the finite-particle optimizer
  selection hypotheses.

The [work log](../log.md) documents additional attempts and results.
The [independent replay](../verification/release-20270102/README.md) records
separate checks performed on January 2.

## How to read the records

Each `seq` gives the event's position in this file. The `source_timestamp`
field preserves milliseconds and determines the ordering. The `t` field
reports UTC to the second. Each `call_id` links a call to its immediate
result when available. The selection labels distinguish three levels of
detail.

| Selection | Calls | Results | Retained evidence |
| --- | ---: | ---: | --- |
| `previously_screened` | 33 | 33 | Redacted call and immediate result text, including patches, failures, corrections and numerical output. |
| `new_conservative_excerpt` | 122 | 122 | Shell commands. In 87 results, selected numeric fields, exit codes, literal status markers or indications of asynchronous execution survive. The other 35 carry an output-withheld marker only. |
| `whitelisted_source_evidence` | 8 | 4 | Public source URLs and operation types. Two calls mention source lists, two run curl and four invoke a web tool. The four available responses retain only omission markers and, in one case, curl error code 6. |

A command reading source code or a log can return numbers or status words
embedded in that file. Such fields record text observed in the output.
A URL in a source list documents a mention. An asynchronous return identifies
a launch whose completion may fall outside the selection. See the original
calculation files and replay reports for numerical verification.

## Provenance and gaps

The source aliases `round14` and `round16` refer to the incomplete exports
captured at 15:52:51 and 18:02:33 UTC. They contained 3,727 and 117 events.
The aliases `native/study-0` and `native/study-5` identify the two locally
retained sessions from which two missing result records were recovered.
The suffix after each source alias gives a line number in the local record.

Project, interpreter and replay locations use placeholders such as
`[PROJECT]`, `[PYTHON]`, `[REPLAY_SCRIPT]` and `[REPLAY_REPORT]`.
Call, process and output chunk identifiers use pseudonyms. The selection
omits messages, internal reasoning, mixed-project work, sensitive or
ambiguous records, most unpaired calls, source-page text and most original
tool output. Some responses were already truncated at capture. The two
longest gaps in this selection are 09:39:52–13:34:14 and 15:44:16–17:50:53 UTC.
They give no measure of time spent working.

The format checker accepted all 322 events. Screening covered local paths,
email addresses, common credential patterns, native identifiers, unrelated
problem numbers and exact word overlap with six source texts. These checks
have limited coverage. The redacted commands are historical records.
For reproduction, use the [package instructions](../README.md).
