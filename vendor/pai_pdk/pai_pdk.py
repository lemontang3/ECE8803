"""
This file contains the so-called PDK that we will be using for our course.
It is built upon the GDSFactory generic PDK and can be used as such. For 
your design project you will be limited to using the components in this
PDK or those of your own creation! 

Requirements: Python 3.12-3.14 (course env: 3.14) and
`pip install gdsfactory matplotlib numpy`

--------------------------------------------------------------------------
WHAT THIS IS
--------------------------------------------------------------------------
pai_pdk.PDK is a real gdsfactory `Pdk` object -- not just a bag of
functions. It's built by *cloning* gdsfactory's built-in Generic PDK
(same layers, cross-sections, layer stack, routing strategies) and
layering a curated set of devices into its cell registry, covering:

  - waveguides & bends       waveguide(_sin), bend_euler(_sin),
                             bend_circular(_sin), taper,
                             elevator_si_to_sin, elevator_sin_to_si
  - fiber coupling & WDM     edge_coupler(_array), grating_coupler,
                             mux_demux_2ch
  - phase shifters           pn_phase_shifter (electro-optic),
                             thermal_phase_shifter
  - active devices           mzm, mrm, photodetector -- BARE devices, no
                             pads or routing added; wire them up yourself
                             with pad()/pad_row()/route_electrical()
  - electrical               pad, pad_row, route_electrical
  - floorplan                chip_boundary (with edge-coupler cutout),
                             vgroove, vgroove_array

This is NOT an independent process PDK -- it defines no layers,
cross-sections, or design rules of its own; everything is built on top of
gdsfactory's Generic PDK. See the CELLS/PDK section near the bottom for
why, and for how the cell registry is assembled without breaking the
Generic PDK's own internal component dependencies (a real bug we hit
building this -- worth reading if you're going to add cells of your own).

--------------------------------------------------------------------------
QUICK START
--------------------------------------------------------------------------
    import pai_pdk as pai

    pai.PDK.activate()          # runs automatically on import too
    c = pai.mzm(length_x=2000)
    c.write_gds("my_mzm.gds")

Or, since it's a real Pdk, by name through plain gdsfactory:

    import gdsfactory as gf
    import pai_pdk as pai

    pai.PDK.activate()
    c = gf.get_component("mzm", length_x=2000)

Run this file directly (`python pai_pdk.py`) to build one of every
component and confirm your install works.

--------------------------------------------------------------------------
WIRING UP A BARE DEVICE (pads + routing are on you now)
--------------------------------------------------------------------------
    import gdsfactory as gf
    import pai_pdk as pai

    c = gf.Component()
    device = c << pai.mzm(length_x=1500)
    pads = c << gf.components.array(component="pad_small", columns=4, column_pitch=150)
    pads.x = device.x
    pads.y = device.y - 150

    pai.route_electrical(c, device.ports["top_top_e2"], pads.ports["e1_1_1"])
    pai.route_electrical(c, device.ports["top_bot_e2"], pads.ports["e1_1_2"])
    pai.route_electrical(c, device.ports["bot_l_e2"], pads.ports["e1_1_3"])
    pai.route_electrical(c, device.ports["bot_r_e2"], pads.ports["e1_1_4"])

--------------------------------------------------------------------------
ADDING A NEW CELL
--------------------------------------------------------------------------
    @gf.cell
    def my_new_device(length: float = 100.0) -> gf.Component:
        ...

    pai.register_cell("my_new_device", my_new_device)

No need to edit this file -- register_cell() adds it to both pai.CELLS
(the curated, browsable list) and pai.PDK.cells (so
gf.get_component("my_new_device") resolves it too), and warns you if the
name collides with something the Generic PDK depends on internally.
"""

import sys
from collections.abc import Callable

"""if sys.version_info < (3, 12):
    raise RuntimeError(
        f"pai_pdk requires Python 3.12+ (gdsfactory's own minimum as "
        f"of the version this was built against); you're running "
        f"{sys.version_info[0]}.{sys.version_info[1]}. Install a newer "
        f"Python (conda: `conda create -n photonics python=3.12`; pyenv: "
        f"`pyenv install 3.12`; or from https://www.python.org/downloads/) "
        f"and re-run this in that environment."
    )"""

import numpy as np
import gdsfactory as gf
import gdsfactory.components as gc
from gdsfactory.typings import ComponentSpec, CrossSectionSpec, LayerSpec

__version__ = "0.0.1"


# ==========================================================================
# Waveguides and bends -- silicon (default) and silicon nitride
# ==========================================================================
# Thin, documented wrappers around Generic PDK primitives. They don't add
# new geometry -- the point is one obvious, well-named place to find "the
# waveguide" and "the bend" instead of hunting through gf.components'
# several hundred entries.
#
# waveguide/bend_euler/bend_circular/taper default to 'strip' -- the
# standard single-mode SILICON waveguide. The Generic PDK also has a
# silicon NITRIDE waveguide layer/cross-section ('nitride', on layer
# WGN) -- lower loss and a wider transparency window than silicon, at
# the cost of weaker confinement (its minimum bend radius is 20 um vs.
# silicon's 10 um) and no way to dope it for active devices. The
# _sin-suffixed functions below use it; everything else defaults to
# silicon. To move light between the two layers on one chip, use
# elevator_si_to_sin / elevator_sin_to_si.
#
# NOTE: these call the underlying gdsfactory functions DIRECTLY (gc.xxx),
# not via gf.get_component("xxx", ...) string lookup. That matters because
# several of these names (bend_euler, bend_circular, taper) are IDENTICAL
# to Generic PDK cell names that other Generic PDK cells depend on
# internally by that same string -- see the CELLS/PDK section below for
# the full story. Calling the function directly sidesteps the active PDK's
# registry entirely for this call, so it can never self-recurse or get
# shadowed regardless of what's registered under that name later.

@gf.cell
def waveguide(length: float = 10.0, cross_section: CrossSectionSpec = "strip") -> gf.Component:
    """A straight silicon waveguide.

    Args:
        length: waveguide length (um).
        cross_section: cross-section spec. 'strip' is the default
            single-mode silicon strip waveguide in the Generic PDK.
    """
    return gc.straight(length=length, cross_section=cross_section)


@gf.cell
def waveguide_sin(length: float = 10.0, cross_section: CrossSectionSpec = "nitride") -> gf.Component:
    """A straight silicon NITRIDE waveguide -- lower loss and a wider
    transparency window than silicon, but weaker confinement (larger
    minimum bend radius) and can't be doped, so no active (PN/heater)
    devices live directly in a nitride waveguide the way they do in
    silicon.

    Args:
        length: waveguide length (um).
        cross_section: cross-section spec. 'nitride' is the Generic PDK's
            nitride waveguide (layer WGN).
    """
    return gc.straight(length=length, cross_section=cross_section)


@gf.cell
def bend_euler(radius: float = 10.0, angle: float = 90.0, cross_section: CrossSectionSpec = "strip") -> gf.Component:
    """An Euler (clothoid) bend in silicon -- curvature ramps smoothly
    instead of snapping to a fixed radius, which lowers bend loss compared
    to a circular bend of the same minimum radius. This is what you want
    by default in a real layout.

    Args:
        radius: minimum bend radius (um). Silicon's minimum is ~10 um.
        angle: turn angle (degrees).
        cross_section: cross-section spec.
    """
    return gc.bend_euler(radius=radius, angle=angle, cross_section=cross_section)


@gf.cell
def bend_euler_sin(radius: float = 20.0, angle: float = 90.0, cross_section: CrossSectionSpec = "nitride") -> gf.Component:
    """An Euler bend in silicon nitride. Nitride's weaker confinement means
    a larger minimum bend radius than silicon (20 um vs. 10 um in this
    PDK) -- the default here reflects that; going tighter will raise a
    min-radius error.

    Args:
        radius: minimum bend radius (um).
        angle: turn angle (degrees).
        cross_section: cross-section spec.
    """
    return gc.bend_euler(radius=radius, angle=angle, cross_section=cross_section)


@gf.cell
def bend_circular(radius: float = 10.0, angle: float = 90.0, cross_section: CrossSectionSpec = "strip") -> gf.Component:
    """A constant-radius circular bend in silicon. Simpler to reason about
    than an Euler bend (single radius, easy to hand-calculate arc length =
    radius * angle_in_radians) -- useful for a first bend-loss / footprint
    lesson before introducing Euler bends.

    Args:
        radius: bend radius (um).
        angle: turn angle (degrees).
        cross_section: cross-section spec.
    """
    return gc.bend_circular(radius=radius, angle=angle, cross_section=cross_section)


@gf.cell
def bend_circular_sin(radius: float = 20.0, angle: float = 90.0, cross_section: CrossSectionSpec = "nitride") -> gf.Component:
    """A constant-radius circular bend in silicon nitride (see
    bend_euler_sin for why the default radius is larger than silicon's).

    Args:
        radius: bend radius (um).
        angle: turn angle (degrees).
        cross_section: cross-section spec.
    """
    return gc.bend_circular(radius=radius, angle=angle, cross_section=cross_section)


@gf.cell
def taper(length: float = 10.0, width1: float = 0.5, width2: float = 1.0) -> gf.Component:
    """A linear width taper (within a single layer -- e.g. widening a
    silicon waveguide before an MMI). For moving between the silicon and
    silicon-nitride LAYERS, use elevator_si_to_sin / elevator_sin_to_si
    instead -- this is not that.

    Args:
        length: taper length (um).
        width1: width at the input (um).
        width2: width at the output (um).
    """
    return gc.taper(length=length, width1=width1, width2=width2)


@gf.cell
def elevator_si_to_sin(
    width_si: float = 0.5, width_sin: float = 1.0, length: float = 20.0
) -> gf.Component:
    """A vertical (interlayer) transition from a silicon waveguide up to a
    silicon nitride waveguide -- students sometimes call this an
    "elevator." Both waveguides taper to a narrow tip over the transition
    length, adiabatically handing the optical mode from one layer to the
    other rather than requiring a single-layer taper (which can't change
    layers at all).

    Use this, for example, to route a signal from an active silicon
    section (MZM, MRM, PD -- all silicon, since only silicon is doped
    here) onto low-loss nitride for a long passive routing run, then
    elevator_sin_to_si back to silicon at the far end.

    Ports:
        o1: silicon side (layer WG).
        o2: nitride side (layer WGN).

    Args:
        width_si: silicon waveguide width at the wide end (um).
        width_sin: nitride waveguide width at the wide end (um).
        length: transition length (um) -- longer is more adiabatic (lower
            loss) but bigger footprint.
    """
    return gc.taper_sc_nc(width1=width_si, width2=width_sin, length=length)


@gf.cell
def elevator_sin_to_si(
    width_sin: float = 1.0, width_si: float = 0.5, length: float = 20.0
) -> gf.Component:
    """The reverse of elevator_si_to_sin: silicon nitride down to silicon.

    Ports:
        o1: nitride side (layer WGN).
        o2: silicon side (layer WG).

    Args:
        width_sin: nitride waveguide width at the wide end (um).
        width_si: silicon waveguide width at the wide end (um).
        length: transition length (um).
    """
    return gc.taper_nc_sc(width1=width_sin, width2=width_si, length=length)


# ==========================================================================
# Fiber couplers (edge + grating) and WDM mux/demux
# ==========================================================================
# The mux/demux is an unbalanced 2x2 MZI ("interleaver"): two 3 dB
# directional couplers around an arm-length difference (delta_length) that
# sets how often the response repeats (the FSR). Pick delta_length so the
# FSR equals 2x your channel spacing, and the device alternates each
# wavelength channel between its two output ports -- the same physical
# component works as a mux (feed channels in at o3/o4, combined signal out
# o1) or a demux (signal in at o1, channels separate out o3/o4), since
# it's a reciprocal linear device.

@gf.cell
def edge_coupler(length: float = 100.0, width_waveguide: float = 0.5, width_tip: float = 0.2) -> gf.Component:
    """An inverse-taper edge coupler: tapers the waveguide down to a narrow
    tip at the chip facet, expanding the on-chip mode so it matches a
    lensed or cleaved fiber better than the bare waveguide mode would.

    Ports:
        o1: on-chip side (wide end) -- connect this to your circuit.
        o2 (port_type='edge_coupler'): facet side (narrow tip) -- this end
            should land exactly on the diced/polished chip edge.

    Args:
        length: taper length (um).
        width_waveguide: width at the on-chip (wide) end (um).
        width_tip: width at the facet (narrow) end (um).
    """
    return gc.edge_coupler_silicon(length=length, width1=width_waveguide, width2=width_tip)


@gf.cell
def edge_coupler_array(n: int = 8, pitch: float = 127.0, edge_coupler: ComponentSpec = "edge_coupler_silicon") -> gf.Component:
    """n edge couplers on a pitch. 127 um is the standard pitch for a
    commercial fiber array (matches standard fiber cladding + a bit of
    margin), so this lines up with off-the-shelf fiber-array hardware.

    Args:
        n: number of edge couplers.
        pitch: spacing between couplers (um).
        edge_coupler: which edge-coupler component to array.
    """
    return gc.edge_coupler_array(n=n, pitch=pitch, edge_coupler=edge_coupler)


@gf.cell
def grating_coupler(polarization: str = "te") -> gf.Component:
    """A vertical grating coupler: diffracts light up/down out of the chip
    plane, so a fiber can approach from directly above instead of from the
    chip edge. Easier to test (no dicing/polishing needed, fiber can land
    anywhere on the chip surface) but narrower bandwidth (~30-40 nm) and
    higher loss than a good edge coupler.

    Args:
        polarization: 'te' or 'tm'.
    """
    fn = gc.grating_coupler_te if polarization.lower() == "te" else gc.grating_coupler_tm
    return fn()


@gf.cell
def mux_demux_2ch(delta_length: float = 17.5678, length_y: float = 2.0) -> gf.Component:
    """A 2-channel WDM mux/demux (unbalanced 2x2 MZI interleaver).

    Ports:
        o1, o2: the "combined" side (o1 is the one you actually use; o2
            picks up whatever doesn't cancel there and is normally left
            unconnected/terminated).
        o3, o4: the "channel" side -- each wavelength channel predominantly
            exits (as demux) or should be injected (as mux) one of these.

    delta_length sets the free spectral range: FSR ~ wavelength^2 /
    (group_index * delta_length). For channels spaced d_lambda apart, you
    want FSR = 2 * d_lambda. The default (17.5678 um) was solved
    numerically to interleave the 1531/1551 nm ITU CWDM channel pair; for
    a different channel pair, sweep delta_length and check where the
    transmission peaks land (a SAX circuit simulation, not a layout
    operation).

    Args:
        delta_length: arm-length difference between the two interferometer
            arms (um) -- the parameter that sets the FSR.
        length_y: length of the vertical connecting waveguide sections (um).
    """
    return gc.mzi_coupler(delta_length=delta_length, length_y=length_y)


# ==========================================================================
# Phase shifters (standalone)
# ==========================================================================
# The electro-optic (PN) and thermo-optic (heater) building blocks used
# inside mzm/mrm below. Exposed separately here so a class can build and
# inspect them on their own before combining them into a full modulator.

@gf.cell
def pn_phase_shifter(length: float = 2000.0) -> gf.Component:
    """A reverse-biased PN-junction phase shifter (electro-optic, fast --
    this is the active element inside an MZM's RF arm). Applying a reverse
    voltage widens the depletion region, changing the waveguide's
    effective index and so the optical phase.

    Real devices are typically 2-5 mm long -- Vpi*length for a
    reverse-biased Si PN phase shifter is commonly a few V*cm, so a
    longer phase shifter trades footprint for a lower drive voltage.

    Ports:
        o1, o2: optical.
        top_e1..e4, bot_e1..e4: electrical (P and N contact rows) --
            route these to RF pads.

    Args:
        length: phase shifter length (um).
    """
    return gc.straight_pin(length=length, cross_section="pn")


@gf.cell
def thermal_phase_shifter(length: float = 200.0) -> gf.Component:
    """A resistive-heater thermal phase shifter (thermo-optic, slow --
    this is the DC bias-trim element used to set an MZM's operating point
    or tune an MRM's resonance). Current through the heater raises the
    local temperature, which raises the waveguide's effective index via
    silicon's thermo-optic coefficient.

    Much slower than a PN phase shifter (thermal time constants are
    microseconds, vs GHz for carrier depletion) but needs no special
    doping and works with a simple resistor -- fine for bias trim, not for
    data modulation.

    Ports:
        o1, o2: optical.
        l_e1..e4, r_e1..e4: electrical (heater contacts, left/right).

    Args:
        length: phase shifter length (um).
    """
    return gc.straight_heater_metal(length=length)


# ==========================================================================
# Active devices: MZM, MRM, photodetector
# ==========================================================================
# Complete, fiber-and-pad-ready blocks built from the phase shifters above.

@gf.cell
def mzm(
    length_x: float = 3000.0,
    length_y: float = 2.0,
    delta_length: float = 40.0,
) -> gf.Component:
    """A single-drive Mach-Zehnder modulator core: one arm is a
    PN-junction RF phase shifter, the other is a thermal phase shifter for
    DC bias trim. Bare component -- no pads, no routing. Wire it up
    yourself with pad()/pad_row() and route_electrical() (or
    gf.routing.route_bundle_electrical directly); see the module
    docstring for the pattern this library's own devices used to use.

    This is the "push only" configuration (RF on one arm only) -- turn
    this into a dual-drive/push-pull design (RF on both arms) by setting
    straight_x_bot='straight_pin' too.

    Ports:
        in_o1: optical input.
        ou_o1: optical output.
        top_top_e1..e4, top_bot_e1..e4: electrical, RF arm (P and N
            contact rows of the PN junction).
        bot_l_e1..e4, bot_r_e1..e4: electrical, heater arm (left/right
            heater contacts).

    Args:
        length_x: RF/heater arm length (um). Real reverse-biased Si PN
            phase shifters are typically 2-5 mm; longer arms trade
            footprint for lower Vpi.
        length_y: vertical connecting waveguide length (um).
        delta_length: static arm-length imbalance (um) -- shifts where on
            the raised-cosine transfer function V_RF=0 naturally sits;
            the heater is what you use to actively correct/set the bias
            point in operation.
    """
    return gf.get_component(
        "mzi", length_x=length_x, straight_x_top="straight_pin", straight_x_bot="straight_heater_metal",
        cross_section_x_top="pn", length_y=length_y, delta_length=delta_length, auto_rename_ports=False,
    )


@gf.cell
def mrm(radius: float = 5.0, gap: float = 0.3) -> gf.Component:
    """A single-bus micro-ring modulator core: a doped ring (PN junction,
    RF modulation) with an integrated heater (DC resonance trim). Bare
    component -- no pads, no routing; wire it up yourself (see mzm's
    docstring for the pattern).

    Much smaller than an MZM (radius here is a few um vs. an MZM's
    mm-scale arms) but resonant, so it's wavelength-selective and
    sensitive to fabrication variation -- that's exactly why the heater is
    essential here (not just nice-to-have like on the MZM): without it,
    process variation alone is likely to detune the ring off your laser
    wavelength.

    Ports:
        o1, o2: optical through-port (bus waveguide).
        gnd, sig: electrical, RF (PN junction).
        heater_sig, heater_gnd: electrical, thermal bias.

    Args:
        radius: ring radius (um).
        gap: bus-to-ring coupling gap (um) -- smaller gap = stronger
            coupling; sets the ring's coupling regime (over/critically/
            under-coupled) together with the ring's own round-trip loss.
    """
    c = gf.get_component("ring_single_pn", radius=radius, gap=gap)
    c.info["device_type"] = "MRM"
    return c


@gf.cell
def photodetector(length: float = 40.0) -> gf.Component:
    """A germanium waveguide photodetector: absorbs light coupled in from
    an on-chip waveguide and produces a photocurrent read out from 2
    electrical contacts.

    Terminating device -- there's no optical output port, only o1 (input)
    plus the two electrical contacts.

    Ports:
        o1: optical input.
        top, bot: electrical (photocurrent + bias).

    Args:
        length: germanium absorber length (um) -- longer absorbs more
            completely (higher responsivity) but adds capacitance
            (lower bandwidth); this is the classic PD design trade-off.
    """
    return gc.ge_detector_straight_si_contacts(length=length)


# ==========================================================================
# Electrical pads and routing
# ==========================================================================
# Every active device above already wires itself out to pads. These are
# for building your OWN pad layouts when composing devices into a bigger
# chip (e.g. sharing a pad row across several devices).

@gf.cell
def pad(size: tuple[float, float] = (80.0, 80.0)) -> gf.Component:
    """A single square bond pad.

    Args:
        size: (width, height) of the pad (um).
    """
    return gc.pad(size=size)


@gf.cell
def pad_row(n: int = 4, pitch: float = 150.0, pad_component: ComponentSpec = "pad_small") -> gf.Component:
    """n bond pads in a single row, on a pitch.

    150 um pitch is a common, comfortably wire-bondable spacing; tighten
    it if you're probing instead of wire-bonding.

    Args:
        n: number of pads.
        pitch: center-to-center spacing (um).
        pad_component: pad component spec.
    """
    return gf.components.array(component=pad_component, columns=n, rows=1, column_pitch=pitch)


def route_electrical(component: gf.Component, port_a, port_b, **kwargs) -> None:
    """Route a single electrical connection between two ports, in place,
    on the metal_routing cross-section.

    This is the same primitive mzm()/mrm() use internally to wire devices
    to their pads -- use it directly when you're placing pads yourself.

    Args:
        component: the Component to add the route into.
        port_a: first port.
        port_b: second port.
        **kwargs: forwarded to gf.routing.route_bundle_electrical
            (e.g. radius, separation, bend).
    """
    gf.routing.route_bundle_electrical(component, [port_a], [port_b], cross_section="metal_routing", **kwargs)


# ==========================================================================
# Chip outline and fiber-attach (V-groove) structures
# ==========================================================================

@gf.cell
def chip_boundary(
    size: tuple[float, float] = (10_000.0, 5_000.0),
    edge_couplers: bool = True,
    edge_coupler_edge: str = "W",
    n_edge_couplers: int = 8,
    edge_coupler_pitch: float = 127.0,
    cutout_depth: float = 50.0,
    cutout_margin: float = 50.0,
    cutout_offset: float = 0.0,
    centered: bool = False,
    layer: LayerSpec = "FLOORPLAN",
) -> gf.Component:
    """Chip/die boundary outline, with an optional cutout for edge
    couplers.

    Draws a rectangular chip boundary of the given (x, y) size. When
    `edge_couplers` is True, a rectangular notch is cut into the chosen
    edge, sized to clear a fiber array of `n_edge_couplers` at
    `edge_coupler_pitch` (matches edge_coupler_array's own n/pitch
    convention) plus `cutout_margin` on each side. When False, the
    boundary is a plain rectangle (e.g. for grating-coupler-only dies
    where edge access isn't needed).

    For a chip with couplers on more than one edge, build one
    chip_boundary per edge and combine with gf.boolean(..., operation="and").

    Args:
        size: (x, y) chip dimensions (um).
        edge_couplers: cut a notch for edge-coupler access if True; plain
            rectangle if False.
        edge_coupler_edge: which edge gets the notch: "W", "E", "N", or "S".
        n_edge_couplers: number of edge couplers the notch should clear.
        edge_coupler_pitch: spacing between edge couplers (um).
        cutout_depth: how far the notch cuts into the chip (um).
        cutout_margin: extra clearance on each side of the coupler span (um).
        cutout_offset: shifts the notch along the edge from its midpoint (um).
        centered: if True, center the boundary on the origin instead of
            lower-left at (0, 0).
        layer: layer for the boundary outline.

    Returns:
        Component with the boundary polygon, and (if edge_couplers=True) a
        center port named "edge_coupler_ref" on the notch, for aligning an
        edge-coupler array to it.
    """
    if edge_coupler_edge not in ("W", "E", "N", "S"):
        raise ValueError(f"edge_coupler_edge must be one of 'W','E','N','S', got {edge_coupler_edge!r}")

    c = gf.Component()
    x, y = size
    dx = -x / 2 if centered else 0.0
    dy = -y / 2 if centered else 0.0

    if not edge_couplers:
        c.add_polygon([(dx, dy), (dx + x, dy), (dx + x, dy + y), (dx, dy + y)], layer=layer)
        return c

    span = (n_edge_couplers - 1) * edge_coupler_pitch + 2 * cutout_margin

    if edge_coupler_edge in ("W", "E"):
        if span >= y:
            raise ValueError(f"Cutout span ({span:.1f} um) doesn't fit within chip height ({y:.1f} um).")
        center = dy + y / 2 + cutout_offset
        c0, c1 = center - span / 2, center + span / 2
        if edge_coupler_edge == "W":
            points = [
                (dx, dy), (dx + x, dy), (dx + x, dy + y), (dx, dy + y),
                (dx, c1), (dx + cutout_depth, c1), (dx + cutout_depth, c0), (dx, c0),
            ]
            port_center, port_orientation = (dx, center), 180
        else:
            points = [
                (dx, dy), (dx + x, dy), (dx + x, c0),
                (dx + x - cutout_depth, c0), (dx + x - cutout_depth, c1),
                (dx + x, c1), (dx + x, dy + y), (dx, dy + y),
            ]
            port_center, port_orientation = (dx + x, center), 0
    else:
        if span >= x:
            raise ValueError(f"Cutout span ({span:.1f} um) doesn't fit within chip width ({x:.1f} um).")
        center = dx + x / 2 + cutout_offset
        c0, c1 = center - span / 2, center + span / 2
        if edge_coupler_edge == "S":
            points = [
                (dx, dy), (c0, dy), (c0, dy + cutout_depth), (c1, dy + cutout_depth), (c1, dy),
                (dx + x, dy), (dx + x, dy + y), (dx, dy + y),
            ]
            port_center, port_orientation = (center, dy), 270
        else:
            points = [
                (dx, dy), (dx + x, dy), (dx + x, dy + y),
                (c1, dy + y), (c1, dy + y - cutout_depth), (c0, dy + y - cutout_depth), (c0, dy + y),
                (dx, dy + y),
            ]
            port_center, port_orientation = (center, dy + y), 90

    c.add_polygon(points, layer=layer)
    c.add_port(name="edge_coupler_ref", center=port_center, orientation=port_orientation,
               width=span, layer=layer, port_type="optical")
    return c


@gf.cell
def vgroove(
    length: float = 5_000.0,
    fiber_diameter: float = 125.0,
    target_depth: float | None = None,
    etch_angle: float = 54.74,
    layer: LayerSpec = "DEEP_ETCH",
) -> gf.Component:
    """Top-view mask shape for one KOH-etched V-groove, sized to seat a
    fiber at a chosen depth.

    For sidewalls at `etch_angle` (54.74 deg for KOH on <100> silicon)
    from the wafer surface, a fiber of radius r resting against both
    walls has its center at depth h below the surface, related to the
    mask opening width W by W = 2*(r + h*cos(phi)) / sin(phi).
    `target_depth` is h; None defaults to h = r (fiber center level with
    the wafer surface).

    Args:
        length: groove length along the fiber axis (um).
        fiber_diameter: fiber cladding diameter (um); 125 for SMF-28.
        target_depth: depth of the fiber's center below the surface (um).
        etch_angle: sidewall angle from horizontal (degrees).
        layer: mask layer for the etch opening.
    """
    r = fiber_diameter / 2
    phi = np.deg2rad(etch_angle)
    h = r if target_depth is None else target_depth
    width = 2 * (r + h * np.cos(phi)) / np.sin(phi)
    width = round(width / 0.002) * 0.002

    c = gf.Component()
    c.add_polygon(
        [(-length / 2, -width / 2), (length / 2, -width / 2), (length / 2, width / 2), (-length / 2, width / 2)],
        layer=layer,
    )
    c.info["mask_width"] = float(width)
    c.info["fiber_center_depth"] = float(h)
    c.add_port(name="o1", center=(-length / 2, 0), orientation=180, width=width, layer=layer, port_type="optical")
    c.add_port(name="o2", center=(length / 2, 0), orientation=0, width=width, layer=layer, port_type="optical")
    return c


@gf.cell
def vgroove_array(
    n: int = 8,
    pitch: float = 127.0,
    length: float = 5_000.0,
    fiber_diameter: float = 125.0,
    target_depth: float | None = None,
    layer: LayerSpec = "DEEP_ETCH",
) -> gf.Component:
    """n V-grooves on a pitch (default 127 um, matching a standard fiber
    array and edge_coupler_array's own n/pitch convention)."""
    c = gf.Component()
    groove = vgroove(length=length, fiber_diameter=fiber_diameter, target_depth=target_depth, layer=layer)
    for i in range(n):
        ref = c.add_ref(groove)
        ref.y = i * pitch
        c.add_port(name=f"o1_{i + 1}", port=ref.ports["o1"])
        c.add_port(name=f"o2_{i + 1}", port=ref.ports["o2"])
    c.info["mask_width"] = groove.info["mask_width"]
    return c


# ==========================================================================
# The PDK object itself
# ==========================================================================
# Rather than defining layers/cross-sections/routing strategies from
# scratch (fragile -- easy to silently miss something gdsfactory's own
# component library depends on internally), we clone the real Generic PDK
# object with pydantic's `model_copy` and only override `name` and
# `cells`. That means:
#
#   - PDK.cells = {every Generic PDK cell} + {our curated devices}. The
#     Generic PDK's cells stay in there because our curated devices are
#     BUILT from them internally (mzm's own code calls
#     gf.get_component("mzi", ...), which only resolves if "mzi" is
#     registered in whichever PDK is active) -- dropping them would break
#     every composite cell above.
#   - CELLS is the actual curated list -- just the ~18 cells from this
#     file, for browsing/documentation/autocomplete. This is what you
#     iterate over if you want "only the cells we discussed."
#
# A few curated names (bend_euler, bend_circular, taper, pad) are
# IDENTICAL to Generic PDK cell names that OTHER Generic PDK cells use
# internally as a default ComponentSpec (e.g. mzi()'s own default bend is
# literally the string "bend_euler", resolved via gf.get_component() at
# build time -- whatever's registered under that name in the ACTIVE pdk,
# not necessarily the original). Registering our simplified wrapper under
# one of those names would shadow the original for every internal caller,
# and since our wrappers intentionally expose a smaller parameter set (no
# cross_section on taper, etc.), that breaks any Generic PDK cell that
# calls the original with parameters ours doesn't accept. This was a real
# bug hit building this file -- it showed up as infinite recursion.
#
# The fix: actually check every Generic PDK cell's signature for this
# before registering anything, rather than guessing which collisions
# matter. "mzm" also collides with a Generic PDK name (a bare, padless
# partial) but isn't used as anyone's internal default, so our richer
# version safely takes over that name too.

_GENERIC = gf.gpdk.PDK

CELLS: dict[str, Callable[..., gf.Component]] = {
    "waveguide": waveguide,
    "waveguide_sin": waveguide_sin,
    "bend_euler": bend_euler,
    "bend_euler_sin": bend_euler_sin,
    "bend_circular": bend_circular,
    "bend_circular_sin": bend_circular_sin,
    "taper": taper,
    "elevator_si_to_sin": elevator_si_to_sin,
    "elevator_sin_to_si": elevator_sin_to_si,
    "edge_coupler": edge_coupler,
    "edge_coupler_array": edge_coupler_array,
    "grating_coupler": grating_coupler,
    "mux_demux_2ch": mux_demux_2ch,
    "pn_phase_shifter": pn_phase_shifter,
    "thermal_phase_shifter": thermal_phase_shifter,
    "mzm": mzm,
    "mrm": mrm,
    "photodetector": photodetector,
    "pad": pad,
    "pad_row": pad_row,
    "chip_boundary": chip_boundary,
    "vgroove": vgroove,
    "vgroove_array": vgroove_array,
}


def _names_used_as_internal_defaults(candidate_names: set[str]) -> set[str]:
    import inspect

    used = set()
    for cell_fn in _GENERIC.cells.values():
        try:
            sig = inspect.signature(cell_fn)
        except (TypeError, ValueError):
            continue
        for param in sig.parameters.values():
            try:
                if param.default in candidate_names:
                    used.add(param.default)
            except TypeError:
                continue  # unhashable default (e.g. a dict) -- not a name match anyway
    return used


_protected = sorted(_names_used_as_internal_defaults(set(CELLS) & set(_GENERIC.cells)))
if _protected:
    import warnings

    warnings.warn(
        f"pai_pdk cells {_protected} share a name with a Generic PDK "
        f"cell that other Generic PDK components depend on internally as a "
        f"default. The original Generic PDK version stays registered under "
        f"that name (gf.get_component(name) resolves to it); the "
        f"pai_pdk wrapper is still usable directly, e.g. "
        f"pai_pdk.{_protected[0]}(...).",
        stacklevel=2,
    )

#: The real gdsfactory Pdk: a clone of the Generic PDK with our curated
#: cells layered into its cell registry alongside the inherited ones.
PDK = _GENERIC.model_copy(update={
    "name": "pai_pdk",
    "cells": {**_GENERIC.cells, **{k: v for k, v in CELLS.items() if k not in _protected}},
})


def register_cell(name: str, cell_function: Callable[..., gf.Component]) -> None:
    """Add a new cell to the teaching PDK. See the module docstring for
    an example."""
    if name in CELLS:
        raise ValueError(
            f"{name!r} is already registered. Pick a different name, or "
            f"remove the existing entry from pai_pdk.CELLS first if "
            f"you intend to replace it."
        )
    if _names_used_as_internal_defaults({name}):
        import warnings

        warnings.warn(
            f"{name!r} is used as a default ComponentSpec by other Generic "
            f"PDK cells. Registering it will shadow the original for "
            f"gf.get_component({name!r}) and for anything that resolves it "
            f"by that name internally -- pick a different name unless you "
            f"specifically intend to replace the original everywhere.",
            stacklevel=2,
        )
    CELLS[name] = cell_function
    PDK.cells[name] = cell_function


PDK.activate()


# ==========================================================================
# Self-test: `python pai_pdk.py`
# ==========================================================================
if __name__ == "__main__":
    checks = [(name, fn) for name, fn in CELLS.items()]
    failures = []
    print(f"pai_pdk {__version__} -- active PDK: {gf.get_active_pdk().name!r}\n")
    for name, fn in checks:
        try:
            c = fn()
            print(f"  OK   {name:22s} size={c.dxsize:.1f} x {c.dysize:.1f} um")
        except Exception as e:
            print(f"  FAIL {name:22s} {type(e).__name__}: {e}")
            failures.append(name)
    print()
    if failures:
        print(f"{len(failures)} FAILED: {failures}")
        raise SystemExit(1)
    print(f"All {len(checks)} components built successfully.")