# Consistent but Unvalidated: LLM security control mapping for frontier AI infrastructure

[![License: MIT / CC BY 4.0](https://img.shields.io/badge/license-MIT%20%2F%20CC%20BY%204.0-blue)](#sources-and-licenses)
[![Predictions: logged before the runs](https://img.shields.io/badge/predictions-logged%20before%20the%20runs-brightgreen)](#predictions-written-before-the-runs)
[![Mapping: 60 controls x 7 vectors](https://img.shields.io/badge/mapping-60%20controls%20%C3%97%207%20vectors-informational)](#summary)
[![Standard: SL5 v0.1.4](https://img.shields.io/badge/standard-SL5%20v0.1.4-8A2BE2)](https://arxiv.org/abs/2605.08449)
[![Attack vectors: RAND RR-A2849-1](https://img.shields.io/badge/attack%20vectors-RAND%20RR--A2849--1-orange)](https://www.rand.org/t/RRA2849-1)

![Project image](assets/project-image.png)

Can an LLM map the SL5 Standard's security controls to the state-level attack vectors that RAND's own control mapping leaves out, in a form an expert can check, and how far can the result be trusted?

**[Read the report (PDF, 8 pages)](report/Consistent-but-Unvalidated_LLM-Security-Control-Mapping.pdf)** · **[Slides (PDF, 8 slides)](slides/Consistent-but-Unvalidated_slides.pdf)**

This repository holds the report, slides, code, prompts, run outputs and research record for a project written for the [Apart Research x SL5 Threat Intelligence & Threat Modelling Hackathon](https://apartresearch.com/sprints/threat-intelligence-threat-modelling-2026) (December 4–6, 2026), Track 2: Threat Modelling. It takes up one of the hackathon's suggested questions: can an LLM map each SL5 control to the RAND attack vectors it addresses, in a form an expert can check mapping by mapping, and where does it go wrong?

**Authors:** [Anthony Martini](https://github.com/amarti65), [Ariana Caiati](https://github.com/ariana-rcc) (Independent)

## Summary

RAND's [*Securing AI Model Weights*](https://www.rand.org/t/RRA2849-1) lists 38 attack vectors. RAND's [SL3 report](https://www.rand.org/t/RRA4704-1) maps NIST SP 800-53 controls to 31 of them and omits seven that are feasible only for the most capable attackers: intentional backdoors, model extraction, side-channel attacks, evasion of physical access control, penetration of physical hardware security, armed break-in and military takeover.

We built a structured LLM pipeline that maps the 60 controls of the [SL5 Standard](https://arxiv.org/abs/2605.08449) to those seven vectors. Every credit must name an attack step and quote the control text, and the quote is checked in code.

| Check | Result |
|---|---|
| Agreement between two independent mapping runs (420 pairs) | 95.7%, Cohen's kappa 0.86 |
| Agreement with RAND's published SL3 mapping (100 held-out pairs) | kappa 0.20 (single-prompt baseline: 0.12) |
| Blind review by one human rater (29 pairs) | disagreed with the mapper on 12 of 19 scoreable pairs |

The mapping is consistent and easy to check line by line, but its correctness is not established. RAND's authors, the model and the human reviewer each applied a different idea of what it means for a control to "address" an attack. Read the report's limitations before using any number here.

![SL5 controls credited against each of the seven vectors](report/figure1_coverage.png)

*SL5 controls rated Direct or Conditional against each vector. Dark bars: credited by both mapping runs. Light bars: credited by one run only. These are the mapper's ratings before human review.*

## Issues noticed in the source documents

Working through the published files turned up several things that affect anyone doing this kind of mapping, whatever tool they use. They are observations from the versions available in December 2026, not errors confirmed by the documents' authors. Details and sources are in the [research record](logs/research-record.md).

**SL5 Standard (OSCAL profile v0.1.4)**

- 33 of the 60 control statements still contain at least one unfilled NIST parameter, and 14 of those have no SL5 guidance, so the text does not settle what the control requires at SL5 (F43).
- The profile is not self-contained: one control, SR-13, is imported from a catalog file that does not ship with it, and its text had to be taken from NIST SP 800-161r1 (F38).
- The TEMPEST and other ICD 705 facility requirements sit in narrative sections outside the control list, so a mapping over controls alone understates SL5's coverage of the side-channel and physical vectors (F41).
- The profile lists 60 controls, but only 43 carry SL5 guidance, the same 43 the paper specifies; the paper also names a few control IDs that are not in the profile (F52).

**RAND's reports and SL3 data release**

- For the number of vectors feasible only for the most capable attackers, the 2024 report's Table 5.2 shows nine, while its text gives eight in one place and "about a dozen" in another (F6, F10).
- Control family names and control ID formats differ between RAND's SL3 files and the NIST catalog (for example "AC-2 (1)" with a space), so controls have to be matched by normalised ID, never by family name (F28, F32).
- RAND's SL3 mapping credits monitoring and detection controls and maps some controls to most vectors, a broader convention than a direct-effect reading, which may partly explain why a stricter mapper agrees with it only weakly (F29, F40).
- The mapping was built by the report's authors and shared for feedback at a small workshop, so it is one team's judgment, useful as a reference but not as ground truth (F51).

A wider consistency review of these documents, covering labels, tags and counts in RAND's 2024 report and SL5's base files, produced further findings. It is being written up in [security-document-reviews](https://github.com/amarti65/security-document-reviews).

## Predictions, written before the runs

Three predictions were logged before any input was loaded. They are in the [research record](logs/research-record.md), and the report scores them in Section 4.4.

| Prediction | Outcome |
|---|---|
| The LLM mapping will have an error rate | **Inconclusive.** The reviewer disagreed with the mapper on 12 of 19 scoreable pairs, but with one rater that is a disagreement rate, not a measured error rate |
| Some attack paths will not be addressed, and controls in System and Communications Protection will often not apply | **Mixed.** No vector is wholly uncovered, but military takeover is credited only at its last step. The second half was wrong: that family was credited most (28 of 67 agreed positives) |
| Confidence in judging these mappings by hand will be low | **Supported.** 19 of the reviewer's 29 confidence ratings were Medium or Low |

## What is here

| Folder | Contents |
|---|---|
| `report/` | [The report](report/Consistent-but-Unvalidated_LLM-Security-Control-Mapping.pdf) and Figure 1 |
| `slides/` | [The overview deck](slides/Consistent-but-Unvalidated_slides.pdf), eight slides |
| `prompts/` | Prompts given to the Claude Opus subagents: single-prompt mapper, structured mapper, narrative-section mapper, attack-step writer, critic |
| `scripts/` | Python scripts that build inputs, draw samples, and score runs |
| `outputs/` | Run outputs and scored results: calibration runs, the two mapping runs, the critic's flags, the narrative track, the frozen attack steps, the blind-review sample, its key and the reviewer's labels |
| `inputs/` | The SL5 OSCAL profile v0.1.4 and the SR-13 control statement from NIST SP 800-161r1 |
| `logs/` | [`research-record.md`](logs/research-record.md), an extract from the working research log: predictions written before the runs, the protocol and its one change, and numbered findings F37 to F54 with the source of each number |

## What is not here, and how to rebuild it

- **RAND's report text.** The vector descriptions and examples from RAND RR-A2849-1 are not redistributed. The task files given to the mappers embed that text, so they are omitted, as are the source phrases of the attack steps. To rebuild them: download the PDF from [rand.org/t/RRA2849-1](https://www.rand.org/t/RRA2849-1), run `pdftotext -layout`, then `scripts/build_inputs.py`, `scripts/build_vectors_v2.py` and `scripts/make_tasks_v2.py`.
- **NIST SP 800-53 Rev 5.2.0 OSCAL catalog.** Fetch from `usnistgov/oscal-content` at commit `78650f02`.
- **RAND's SL3 data release.** `github.com/RANDCorporation/achieving-ai-model-weight-sl3` at commit `52e539f3`. `outputs/calibration_sample_with_rand_labels.json` holds only the 100 sampled control-vector pairs and RAND's yes/no label for each.

In `outputs/spotcheck_reviewer_labels.json` the spelling and grammar of the reviewer's five free-text notes were corrected; labels, confidence ratings and meaning are as recorded.

The scripts are included as a record of how the numbers were computed, not as a ready-to-run pipeline: they use the original working paths and need the files listed above. Model sampling settings could not be fixed, so exact outputs will not reproduce.

## How the work was done

Mappings, attack steps and critic flags were generated by Claude Opus (Anthropic). Analysis scripts and the report draft were written with Claude and reviewed by the first author, who designed the study, set the predictions and protocol, and performed the blind review. The two mapping runs were kept independent by instruction, not by technical isolation.

## Sources and licenses

- SL5 Standard OSCAL profile v0.1.4: SL5 Task Force, CC BY 4.0 ([license notice](https://standard.sl5.org/license)). NIST material within it is public domain.
- RAND SL3 data release: copyright RAND, MIT license. Used here only for the 100 calibration labels.
- Code in `scripts/`: MIT license (see `LICENSE`).
- Report, slides, prompts, outputs and research record: CC BY 4.0.

## Citation

Martini, A., & Caiati, A. (2026). *Consistent but Unvalidated: Evaluating LLM-Based Security Control Mapping for Frontier AI Infrastructure.* Prepared for the Apart Research x SL5 Threat Intelligence & Threat Modelling Hackathon, December 2026 (unpublished manuscript).

For BibTeX, use the "Cite this repository" button in the sidebar.
