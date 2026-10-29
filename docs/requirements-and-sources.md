# Course requirements and sources

Verified October 29, 2026 against the supplied course documents. This matrix distinguishes course requirements from team design choices and unknowns. The PDR date of **Tuesday, November 3, 2026** is user-confirmed; the supplied handout does not print a calendar date.

## Source register

| ID | Source | Relevant locations |
|---|---|---|
| S1 | `ECE_8803_PAI_Project_Outline_Guidelines.pdf` | Pages 1–2: scope, proposal requirements, examples |
| S2 | `ECE_8803_PAI_PDR_Guidelines.pdf` | Pages 1–2: format, content, review criteria |
| S3 | `ECE_8803_PAI_Course_Syllabus_S_E_Ralph_Georgia_Tech_Fall_2026_r2.docx` | Semester Project; milestone/grading tables; Weeks 13–15; §4.2; §8.1; late policy |
| S4 | Instructor feedback supplied by Tanmay | Calibration/budget, fabrication/thermal variation, inference comparison, photonic references; tracked in [feedback checklist](pdr/feedback.md) |
| S5 | Tanmay's project messages | November 3 PDR date; team of Aparnaa, Sharanya and Tanmay |

The original course documents are user-supplied references, not reproduced here. Package-specific implementation facts are in [course package notes](design/course-package.md).

## Deliverable and requirement matrix

Weights below are percentages of the **total course grade**. Evidence describes what to retain or submit to demonstrate the requirement; exact upload packaging remains to be confirmed.

| ID | Requirement | Timing / weight | Acceptance evidence | Source |
|---|---|---|---|---|
| R01 | A functional single-chip photonic subsystem relevant to AI-data-center optical I/O, interconnect, or compute | Whole project | System boundary, stated function, complete interfaces and final chip design | S1 pp. 1–2 |
| R02 | Typed two-page proposal with title, topic, background research, simulation plan, layout plan, verification plan and backup ideas; at least three reputable sources | Submitted; **5%** | Submitted proposal and references retained | S1 p. 1; S3 grading |
| R03 | PDR presentation: at most **8 minutes**, then **2 minutes** feedback/questions; all team members participate | **Nov 3, 2026** per user; **10%** | Slides and timed rehearsal with all three speakers | S2 p. 1; S3 grading; S5 |
| R04 | PDR recap, changes since proposal, full-system architecture and performance targets; chip versus external black-box boundary | PDR | System diagram and explicit target/assumption table | S2 p. 1 |
| R05 | Complete hierarchical schematic; component choices, parameters, optical/electrical ports and control signals | PDR | Full schematic, expanded representative cell, port/control table | S2 pp. 1–2 |
| R06 | Initial component and circuit results; tools, models, assumptions, labeled axes/units, comparison to targets and sanity checks | PDR | Reproducible plots and data with provenance; discrepancies and pending work labeled | S2 pp. 1–2 |
| R07 | Estimated die area, rough floorplan, routing and fiber coupling, crossings, DRC approach and expected difficulties | PDR | Dimensioned floorplan and layout-readiness checklist | S2 pp. 1–2 |
| R08 | Risks, open issues, fallback and specific requests for instructor feedback | PDR | Risk/decision list and focused review questions | S2 pp. 1–2 |
| R09 | CDR presentation of motivation, methods, results and conclusions; syllabus format **10 minutes + 5 minutes Q&A**, subject to newer instructions | Syllabus Week 13; **15%** | CDR slides, validated results, presentation rehearsal and recorded feedback | S3 milestone table / Week 13 |
| R10 | Design freeze with DRC-clean layout, peer layout review and pre-tapeout checklist | Syllabus Week 14; no separate weight stated | Layout, DRC report, peer-review findings and disposition | S3 Week 14 |
| R11 | Final report: **8–12 pages, IEEE Journal format**, including introduction, related work, methodology, experiments, results, discussion and references | Syllabus Week 15; combined with GDS **20%** | Final report covering implemented design and supported conclusions | S3 milestone table / grading |
| R12 | Separate final **GDS** layout, DRC-clean, with performance detailed in the final report; retain circuit descriptions and verification results | Syllabus Week 15; included in R11's 20% | Final GDS, verification evidence, circuit description and report cross-references | S3 project overview / milestone table / Week 15 |
| R13 | Project evaluation considers motivation, appropriate metrics/implementation, baseline and stressed simulation rigor, interpretation, presentation/report clarity and novelty or insight | Whole project | Traceable design decisions, baseline/stress results, justified interpretation | S3 §5.2 |
| R14 | All four instructor comments are addressed explicitly | Plan now; evidence as work matures | [Feedback checklist](pdr/feedback.md), algorithm/budget, declared spreads/crosstalk, inference comparison, photonic references | S4 |
| R15 | Submitted writing/code must be the student's or team's; AI assistance is permitted as a learning tool and **must be disclosed** | Before each submission | Team review and reproduction record; accurate AI-assistance disclosure; each presenter can explain their material | S3 §8.1 |
| R16 | Project deliverables cannot be submitted late | Every project deadline | Deadline confirmation, submission buffer and upload receipt/check | S3 late policy |
| R17 | Paper critiques / participation are a **separate combined 10%** category; syllabus describes 4–5 one-page critiques; AI may not be used for critiques | Separate course work; dates/count need confirmation | Student-written critique submissions and participation as instructed | S3 §4.2 / grading / §8.1 |

Project deliverables total **50%**: proposal 5% + PDR 10% + CDR 15% + final report/GDS 20%. Paper critiques/participation are not another project subcategory. The remaining course weights are two homeworks at 15% each and an exam at 10%.

## Scope boundaries and interpretation

- Photonic computing is explicitly in scope in S1, including an optical matrix-multiply accelerator example. Maintain a concrete AI-data-center computing motivation.
- An isolated component without higher-level functionality is out of scope. The first MZI is a validation checkpoint for the processor, not the final subsystem by itself.
- Electrical amplifiers/drivers, ADCs/DACs and similar electronics are behavioral interfaces; their transistor-level design is outside the project scope. Multiple chip designs, interposers and multi-chip modules are out of scope.
- S1 specifies no universal numerical performance threshold. The team's proposed <5% error and twofold median recovery are **team objectives**, not instructor-wide pass/fail thresholds. Report failure or revised objectives honestly.
- PDR examples such as BER and data rate are illustrative. Choose metrics appropriate to the unitary computing core rather than inventing a communication-link claim.
- S2 permits partial results when clearly labeled. Final DRC-clean layout and a completed inference experiment are not stated prerequisites for PDR; retain their plans/status without replacing the required schematic, initial evidence and floorplan.

## Conflicts resolved and unknowns still open

| Item | Treatment |
|---|---|
| PDR duration: syllabus 10+5 versus specific handout 8+2 | Use **8+2** from S2. Its suggested outline timings also total ten minutes, but its maximum is explicitly eight. |
| Proposal length: syllabus 1–2 pages versus specific handout two pages | Use **two pages** from S1. |
| Proposal timing: syllabus milestone Week 7 versus lecture schedule Week 8 | Record the conflict; proposal is already submitted. Do not infer another deadline. |
| “JDS file” versus GDS | The requirement is a separate **GDS layout** and an IEEE-style report. |
| Exact CDR, freeze, final report/GDS dates and submission time | Check current Canvas/instructor announcements. Week numbers alone are not calendar deadlines. |
| Newer CDR/final rubric or formatting instructions | Not supplied. The syllabus is the current basis; update when a more specific handout arrives. |
| Final archive naming, mandatory source-code format, slide export/upload format, formal signoff form | Not specified in reviewed sources. Confirm rather than invent. |
| Participation rubric and exact critique count/dates | Combined 10% confirmed; finer allocation and schedule unspecified. |
| Current DRC deck and required connectivity signoff method | See course package notes; confirm current teaching-flow requirements. Do not equate teaching-PDK checks with foundry-qualified manufacturability. |

## Team learning and disclosure checkpoint

Before submission, each member reviews the material they present, reruns the relevant experiment or layout check, and explains the assumptions and limitations. Keep assistant-generated examples and scaffolding identified as such; reviewing, rerunning, or lightly editing them does not by itself establish team authorship. The team must produce its submitted writing/code in accordance with the course's authorship requirement, using assistance as a learning aid, and clarify with the instructor what incorporation is permitted if that boundary remains uncertain. Record what assistance was used and include an accurate disclosure. This supports R15 and the user's request to learn and own the project. Do not use AI to produce the separate paper critiques.

Use the [working plan](pdr/working-plan.md) for execution and the [evidence register](pdr/evidence.md) for achieved versus pending claims.
