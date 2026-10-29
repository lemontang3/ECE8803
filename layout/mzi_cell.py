"""Learning/reference four-port MZI built from the course teaching PDK.

This constructs geometry and explicit interfaces; it does not characterize
the coupler's split ratio or establish DRC/manufacturing signoff.
"""
from pathlib import Path
import sys
import gdsfactory as gf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor/pai_pdk"))
import pai_pdk as pai


@gf.cell
def pai_compute_coupler(gap: float = 0.236, length: float = 20.0,
                        dy: float = 30.0, dx: float = 40.0) -> gf.Component:
    """Registered Generic directional-coupler geometry; k remains unextracted."""
    c = gf.Component()
    ref = c << gf.components.coupler(gap=gap, length=length, dy=dy, dx=dx)
    c.add_ports(ref.ports)
    c.info["model_status"] = "coupling ratio requires extraction"
    return c


@gf.cell
def pai_compute_phase(length: float = 200.0) -> gf.Component:
    """Optical o1/o2 plus all alternate electrical access directions."""
    c = gf.Component()
    ref = c << pai.thermal_phase_shifter(length=length)
    c.add_ports(ref.ports)
    return c


@gf.cell
def pai_compute_straight(length: float = 200.0) -> gf.Component:
    c = gf.Component()
    ref = c << pai.waveguide(length=length)
    c.add_ports(ref.ports)
    return c


@gf.cell
def pai_compute_mzi(phase_length: float = 200.0) -> gf.Component:
    """C2 D(theta) C1 D(phi), channel0 on the upper physical waveguide.

    Four external optical ports. Each heater has two terminal groups, each
    exposed in four directions; these are not eight independent electrodes.
    Pads and electrical routing are a subsequent integration checkpoint.
    """
    c = gf.Component()
    c1 = c << pai_compute_coupler(); c1.name = "splitter"
    phi = c << pai_compute_phase(length=phase_length); phi.name = "phi"
    phi.connect("o2", c1.ports["o2"])
    input_lower = c << pai_compute_straight(length=phase_length); input_lower.name = "input_lower"
    input_lower.connect("o2", c1.ports["o1"])
    theta = c << pai_compute_phase(length=phase_length); theta.name = "theta"
    theta.connect("o1", c1.ports["o3"])
    arm_lower = c << pai_compute_straight(length=phase_length); arm_lower.name = "arm_lower"
    arm_lower.connect("o1", c1.ports["o4"])
    c2 = c << pai_compute_coupler(); c2.name = "combiner"
    c2.connect("o2", theta.ports["o2"])
    # The equal-length lower branch must meet the combiner without a gap.
    assert abs(c2.ports["o1"].dx-arm_lower.ports["o2"].dx) < 1e-6
    assert abs(c2.ports["o1"].dy-arm_lower.ports["o2"].dy) < 1e-6
    c.add_port("in_0", port=phi.ports["o1"])
    c.add_port("in_1", port=input_lower.ports["o1"])
    c.add_port("out_0", port=c2.ports["o3"])
    c.add_port("out_1", port=c2.ports["o4"])
    for name, ref in [("phi", phi), ("theta", theta)]:
        c.add_ports([p for p in ref.ports if p.port_type == "electrical"], prefix=name+"_")
    c.info["phase_convention"] = "C2 D(theta) C1 D(phi); upper channel0"
    c.info["status"] = "bare preliminary cell; no DRC or extracted optical parameters"
    return c


for function in (pai_compute_coupler, pai_compute_phase, pai_compute_straight, pai_compute_mzi):
    if function.__name__ not in pai.CELLS:
        pai.register_cell(function.__name__, function)
