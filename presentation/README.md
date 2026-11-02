# PDR presentation

**Review draft for November 3, 2026:** seven main slides, seven backup slides, 7:30 of content and 0:30 for transitions. All three team members speak; suggested roles are flexible.

- [Editable PowerPoint](output/ECE8803_PDR_Review_Draft.pptx)
- [PDF viewing copy](output/ECE8803_PDR_Review_Draft.pdf)
- [Speaker notes](output/speaker-notes.md)
- [Timing, rehearsal and defensible answers](rehearsal.md)
- [Build manifest and evidence hashes](output/manifest.json)

The PowerPoint has editable text, diagrams, tables and quantitative charts; layout pictures remain images. The PDF is a high-resolution rendered viewing copy of the same slides. On this host, Artifact Tool's PDF exporter could not resolve its standard-font resources, so `export_preview_pdf.py` packages slide renders instead. Edit the PowerPoint or builder, not the PDF.

## Review and present

1. Open the PowerPoint in the application used for the talk. Check all 14 slides, equations, charts, fonts and speaker notes; compare the PDF. Package checks and first-party reimport do **not** establish native PowerPoint application rendering.
2. Trace each claim through the [evidence register](../docs/pdr/evidence.md) and [behavioral study](../results/pdr_study/README.md). Keep assumptions and incomplete physical work visible. All five combined-error inference cases worsen despite lower optical error.
3. Develop the team's submitted version and record actual contributions and assistance disclosure under the course policy. This assistant-prepared review draft is not automatically submission-ready work.
4. Rehearse twice using [the timing sheet](rehearsal.md), confirm the Canvas upload requirements, and verify the submitted file and receipt.

Slides 1–7 form the talk. Slides 8–14 support questions about the MZI, error/loss metrics, thermal sensitivity, inference, FastX simulation, interfaces and references. Do not include backup slides in the timed talk unless requested.

## Rebuild the editable draft

From the repository root on the prepared machine:

```sh
cd "/Users/tanmaygupta/Desktop/ECE 8803/ECE8803"
/Users/tanmaygupta/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node presentation/build_pdr.mjs
```

The current builder is [build_pdr.mjs](build_pdr.mjs). It reads saved evidence, exports and checks the PowerPoint, renders the PDF viewing copy, and writes speaker notes and a manifest. It does not run optical simulations. [generate_presentation.py](generate_presentation.py) is the retained historical outline generator, not the current builder.

The builder uses the installed first-party Artifact Tool runtime and presentation utilities. If their locations differ, set these environment variables before running it:

| Variable | Required location |
|---|---|
| `ARTIFACT_NODE_MODULES` | Node modules directory containing `@oai/artifact-tool` |
| `PRESENTATION_SKILL_DIR` | Presentation skill directory containing `container_tools` |
| `ARTIFACT_PYTHON` | Python executable for package validators and PDF helper |

The source contains this machine's defaults. The Python environment needs the validator dependencies plus `pypdf` and `reportlab` for the PDF fallback. Do not substitute an unrelated package of the same name.

Rebuilding overwrites the named PowerPoint, PDF and speaker-notes outputs. Save manually edited team versions under a different filename first. Working inspection images, timing data and validation receipts live in `.build/`. The output manifest records evidence hashes and slide structure. Inspect the rebuilt slides after changes.

The delivered build was visually inspected across all 14 slides. Package/layout checks reported no findings or warnings, native chart/table checks covered four charts and seven tables, and first-party PowerPoint reimport passed. Native PowerPoint application execution remains a team check.

## Remaining team work

Start the [first MODE build-and-inspect checkpoint](../docs/simulation/fastx-runbook.md#first-checkpoint-build-and-inspect-one-waveguide). Licensed MODE/FDTD results, physical route phase/loss, heater parameters and course-rule DRC remain pending. Add physical results only with geometry, numerical data and convergence evidence; otherwise retain pending status.

Use [your actions](../docs/your-actions.md) for the full sequence and [the rehearsal checklist](rehearsal.md#before-the-talk) for final presentation steps. Choose one owner and one teammate reviewer for each task; speaking roles do not restrict technical ownership.
