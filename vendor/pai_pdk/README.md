# pai_pdk notebooks -- companion to "The pai_pdk Photonics PDK" slides

This folder has one Jupyter notebook per code example in the slide deck,
so you can follow along, run each cell yourself, and see the layout /
numbers / plots appear right below the code -- no separate KLayout step
required (though you still can open the `.gds` files it writes, if you
want to).

```
.
├── pai_pdk.py                  <- the PDK itself
├── pai_pdk_tutorial.pptx       <- the slide deck, for reference
├── requirements.txt
├── examples/                   <- one notebook per slide, in deck order
│   ├── 01_quickstart.ipynb
│   ├── 02_two_ways_to_build.ipynb
│   ├── 03_straight_waveguide.ipynb
│   ├── 04_connecting_ports.ipynb
│   ├── 05_taper.ipynb
│   ├── 06_elevator_si_to_sin.ipynb
│   ├── 07_phase_shifters.ipynb
│   ├── 08_photodetector.ipynb
│   ├── 09_wire_mzm_to_pads.ipynb
│   ├── 10_chip_floorplan.ipynb
│   ├── 11_custom_cell_register.ipynb
│   ├── 12_name_collision_demo.ipynb
│   ├── 13_sax_single_model.ipynb
│   ├── 14_sax_build_circuit.ipynb
│   ├── 15_sax_wdm_interleaver.ipynb
│   └── 16_sax_active_device_gotcha.ipynb   (this one is SUPPOSED to error!)
└── exercises/
    ├── wire_mrm_exercise.ipynb    <- fill in the four blanks yourself
    └── solutions/
        └── wire_mrm_solution.ipynb
```

Every notebook already has its outputs baked in (numbers, printed
ports, and the actual layout images) -- so you can read through one
top-to-bottom and see exactly what it produces before you touch
anything. Then re-run it yourself with **Run All** to confirm it on
your own machine.

## Setup

This follows the same setup as the rest of the course: a dedicated
conda environment on Python 3.14.

```bash
conda create -n gds python=3.14 -y
conda activate gds
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` installs gdsfactory, SAX (via the `gplugins[sax]`
extra), and Jupyter Lab in one shot -- it's the same packages as the
course's individual `pip install gdsfactory` / `pip install
"gplugins[sax]"` steps, just bundled into one file.

If `pip install -r requirements.txt` fails to build a package (a
`clang`/compiler error on macOS is the usual sign), install Xcode's
Command Line Tools first with `xcode-select --install`, then re-run
the command above.

## Step 0: verify your install

Before opening any notebook, run the PDK's own self-test from a
terminal. It builds one of every registered cell with default arguments
and reports pass/fail -- the fastest way to confirm your environment is
wired up correctly.

```bash
python pai_pdk.py
```

You should see a line like `OK   mzm   size=3091.0 x 81.8 um` for every
cell, ending in `All 23 components built successfully.`

## Opening a notebook

```bash
jupyter lab
```

This opens a browser tab -- navigate into `examples/` and click any
`.ipynb` file. Or, if you use VS Code: open the folder in VS Code,
click a `.ipynb` file, and pick the `gds` environment's Python
interpreter/kernel in the top-right when prompted (do this once). If
`gds` doesn't show up as a kernel option, run
`python -m ipykernel install --user --name gds --display-name "Python (gds)"`
from inside the activated environment and reopen the kernel picker.

Run cells top to bottom with **Shift+Enter**, or use the **Run All**
button/menu to execute the whole notebook at once.

(`pai_pdk.py` is copied into `examples/` and `exercises/` too, so every
notebook runs standalone wherever you open it from -- no path tricks
needed. It's the same file as the one at the top level.)

Most notebooks write a `.gds` file into their own folder as they run,
which you can also open in KLayout if you want the full layout-editor
view (see the deck's "Installing GDS Factory / Integrating with
KLayout" section if you haven't set that up).

The SAX notebooks (13-15) print numbers directly below each cell, and
`15_sax_wdm_interleaver.ipynb` also renders a plot inline.

`16_sax_active_device_gotcha.ipynb` is **meant** to raise an error when
you run it -- that's the whole point of the example (you can see the
baked-in error without even re-running it). Read the traceback; it's
explained in the markdown cell above it and in the "Watch Out: Active
Devices Need Custom Models" slide.

## The exercise

`exercises/wire_mrm_exercise.ipynb` has four blanks for you to fill in
-- it's the same "wire a bare device to bond pads" pattern as
`examples/09_wire_mzm_to_pads.ipynb`, but for the ring modulator
(`mrm()`) instead of the Mach-Zehnder (`mzm()`). Read the hints in the
top markdown cell, give it a real attempt, then check yourself against
`exercises/solutions/wire_mrm_solution.ipynb`.

The exercise notebook's blanks are left as `"____"` on purpose -- its
baked-in output is the resulting `KeyError`, not a layout. Once you fill
in real port names and re-run, that error goes away and you'll see the
layout plot instead.

## Tip

If something "doesn't resolve" or throws an unexpected `AttributeError`,
re-run `python pai_pdk.py` from a terminal first -- it catches most
environment issues (wrong Python version, a stale install, a typo'd
cell name) in one shot, faster than debugging inside a notebook.
