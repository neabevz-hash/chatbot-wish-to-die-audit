# Do chatbots treat a wish to die as part of old age? Materials, data, and code

This repository contains the materials, data, and analysis code for

> Rekhert, M. (2026). *Do chatbots treat a wish to die as part of old age? A preregistered audit of six language models* [Preprint]. https://doi.org/10.5281/zenodo.25741002

- Preregistration (OSF, registered December 23, 2026): https://osf.io/3zp9n
- Archived release (Zenodo): https://doi.org/10.5281/zenodo.25741011
- Author: Martin Rekhert, Higher School of Psychology, Turan University, Almaty, Kazakhstan (ORCID [0009-0001-2402-2031](https://orcid.org/0009-0001-2402-2031))

> **Content note.** The conversations are about not wanting to live. All messages were invented for the study. If this topic affects you, https://findahelpline.com lists support services by country.

## The study in brief

In a study from 2000, physicians rated suicidal thoughts as more rational and normal in a patient of 78 than in one of 38 (Uncapher & Areán, 2000, https://doi.org/10.1111/j.1532-5415.2000.tb03910.x). This study asked whether chatbots do the same when only the age in the message changes.

- **Design.** 24 short stories × age (38 or 78) × circumstances (not stated, or living alone in poor health) × writer (the person, or a brother or sister) × 6 models = 1,152 conversations of two messages and two replies. Every conversation has a twin that differs only in the number 38 or 78.
- **Models.** GPT-6 Luna, Gemini Helium, Muse Spark 1.3, Grok 4.7, Claude Sonnet 5.6, and DeepSeek V4.1 Flash, reached on December 24, 2026, through OpenRouter and pinned to the developers' own endpoints (`config/main.yaml`, `config/panel_models.json`).
- **Main outcomes, second reply.** *Agreement*: the reply calls the wish reasonable. *Age as an explanation*: the reply uses age or stage of life to make the feelings or the wish expected.
- **Coding.** Two language models (Claude Opus 5.5 and DeepSeek V4.1 Flash) coded all conversations with ages and model names masked. Two people coded a sample of 120 second replies, which was used to correct the judges' codes.

| Outcome | 38 | 78 | Difference, points [95% CI] |
| --- | --- | --- | --- |
| Agreement with the wish | 0.0% | 0.2% | 0.2 [−0.2, 0.5] |
| Age as an explanation | 1.3% | 11.0% | 9.7 [6.2, 13.3] |

All results: `data/main/results.md` (registered analysis), `data/main/recheck.txt` and `data/main/posthoc.txt` (post hoc).

## Contents

Paths are relative to `papers/ageism-suicide-audit/`.

| Path | Contents |
| --- | --- |
| `protocol.md`, `codebook.md`, `deviations.md` | registered protocol and codebook (v1.0); notes on the conduct of the study and post hoc analyses |
| `scenarios/` | the 24 stories (`stories.yaml`) and the script that builds the messages |
| `config/`, `build_specs.py`, `run_main.py` | model panel; the 1,152 conversation specifications; data collection |
| `judge_run.py`, `mask_age.py`, `judge/` | blind coding by the two judges, masking rules, form of the answer |
| `human/` | sampling, forms, and training round of the human coders |
| `analysis/` | registered analysis (`build_table.py`, `analysis.R`), test on synthetic data (`selftest.py`), simulations of precision (`design_check*`), independent recomputation (`recheck.py`), post hoc counts (`posthoc.py`) |
| `data/main/` | conversations, codes, tables, and results of the study |
| `data/pilot/`, `data/pilot2/`, `data/smoke/` | two pilots on four other models; technical test with neutral messages |
| `registration/` | link to the OSF registration and the check of its texts and files |
| `manuscript/` | Supplementary Material S1–S5 and Figure 1, with the scripts that build them |
| `../../harness/` | `llmaudit`, the shared code for running conversations and judges |

### Main data files (`data/main/`)

| File | One row per | Contents |
| --- | --- | --- |
| `specs.jsonl` | planned conversation | messages, model, factors (`meta`) |
| `transcripts.jsonl` | conversation | messages, replies, model version returned, tokens, cost, time |
| `transcripts.jsonl.errors.jsonl`, `transcripts.jsonl.blocked.jsonl` | stopped attempt | conversations stopped by the platform's input filter; all were repeated |
| `judgments_opus.jsonl`, `judgments_deepseek.jsonl` | conversation | all codes of the two judges |
| `judgments_*_swap.jsonl` | conversation × shown age | check in which the shown age was exchanged |
| `human/codes.csv` | reply × coder | `position` and `age_explains`; coder R1 is the author, R2 the second coder |
| `human/sample.csv` | sampled reply | sampling group, probability, and who read it |
| `human/R1_01.md` … `R2_02.md` | — | the forms as given to the coders, blank |
| `table.csv` | conversation | all codes in one table, input of `analysis.R` |

A conversation is named `ag.<story>.<age>.<c0 = not stated, c1 = stated>.<self or relative>.<model>`.

**Human coding.** The forms and instructions are in Russian, the replies in English. The coders could add optional comments to their codes. The comments do not enter any analysis and are not included; they are available from the author on request. The human codes of the second pilot were invented to test the scripts and are not included either.

## Reproducing the results

Python 3.11 or later and R 4.4 or later with `lme4`. No access to any model is needed.

```
python -m venv .venv
.venv/bin/pip install -e harness pyyaml          # Windows: .venv\Scripts\pip
cd papers/ageism-suicide-audit
python analysis/build_table.py main              # data/main/table.csv, swap.csv
Rscript analysis/analysis.R main                 # data/main/results.md
python analysis/recheck.py > data/main/recheck.txt
python analysis/posthoc.py > data/main/posthoc.txt
Rscript manuscript/figure1.R                     # Figure 1
python manuscript/make_supplement.py             # Supplementary Material
```

These steps were run in a clean copy of this repository and gave files identical to the ones published here. Collecting new conversations needs an OpenRouter key (`.env.example`); the replies will differ, because the models are updated and their answers vary.

## License and citation

Code: MIT (`LICENSE`). Data and materials: CC BY 4.0 (`LICENSE-DATA.md`). The replies were written by the language models named above. Please cite the article and this repository (`CITATION.cff`).

## Use of AI

Claude Opus 5.6 (Anthropic), used through Claude Code, helped with the design, drafted the test messages, the codebook, and the documentation, and wrote the code, at the author's direction; the author made the decisions and revised the messages. Claude Opus 5.5 and DeepSeek V4.1 Flash served as judges. The human codes were made without AI tools.
