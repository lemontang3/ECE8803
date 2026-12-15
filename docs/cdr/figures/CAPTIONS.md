# CDR figure captions and slide mapping

Layout screenshots are KLayout views of `chip_pads_draft.gds` (layer 64 outline, 1 waveguide, 47 heaters, 43/44/45/49 metal and vias).
Add scale / layer key in PowerPoint where noted (screenshots 1, 2, 3, 5 have no scale bar).

| File | Slide | Caption |
|---|---|---|
| ss_full_die.png | 4 (main), 3 (backup) | Near-final layout, 5.4 x 1.8 mm die; 6 two-heater MZIs + 4 output phase shifters, 32 pads (16 top, 16 bottom) |
| ss_west.png | 4 inset | Input facet at x = -900 um: 8 edge-coupler stubs, 4 used + 4 spare |
| ss_east.png | 4 inset | Output facet at x = 4400 um: 8 edge-coupler stubs, 4 used + 4 spare |
| ss_mzi.png | 4, 6 backup | MZI close-up (100 um scale bar): 2.5 um x 200 um heaters, passive arm 30.0 um from heater arm |
| ss_outputs.png | 4 | Output heater region, heaters 100 um apart. M3 traces appear to cross output waveguides in plan view; instructor DRC / metal-over-waveguide confirmation pending (M3 is 2.98 um above core) |
| coupler_v2_split_and_loss.png | 5 | Coupler v2 split and excess loss vs wavelength (provisional: k = 0.460, 0.192 dB at design wavelength; -19 dB reflection under convergence check) |
| thermal_crosstalk_vs_distance.png | 6 | Thermal coupling ratio vs distance from Sharanya's HEAT table; 30 um and 100 um marked; PDR 2% assumption shown as reference |

Slides 7-10 use PNGs from results/cdr_study_layout and results/pdr_study.
