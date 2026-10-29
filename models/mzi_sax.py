"""SAX integration fixtures for the layout-extracted project MZI.

These are ideal/parameterized component models, not extracted device data.
Common propagation phase is removed and straight sections are phase-neutral
in this test fixture. The geometry's coupling ratio is not yet calibrated.
"""
import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
import sax


def coupler_fixture(wl=1.55, gap=0.236, length=20.0, dy=30.0, dx=40.0,
                    coupling=0.5):
    t = jnp.sqrt(1-coupling) + 0j
    cross = 1j*jnp.sqrt(coupling)
    return sax.reciprocal({("o3", "o2"): t, ("o4", "o1"): t,
                           ("o4", "o2"): cross, ("o3", "o1"): cross})


def phase_fixture(wl=1.55, length=200.0, phase=0.0, loss_db=0.0):
    value = 10**(-loss_db/20) * jnp.exp(1j*phase)
    return sax.reciprocal({("o2", "o1"): value})


def straight_fixture(wl=1.55, length=200.0):
    return sax.reciprocal({("o2", "o1"): jnp.asarray(1+0j)})


MODELS = {"pai_compute_coupler": coupler_fixture,
          "pai_compute_phase": phase_fixture,
          "pai_compute_straight": straight_fixture}


def optical_netlist(cell):
    """Keep extracted optical connections; preserve full raw netlist separately.

    The explicit conversion avoids treating electrical heater contacts as
    optical scattering ports. It never inserts a hand-authored connection.
    """
    raw = cell.get_netlist(on_dangling_port="error")
    optical_top = {p.name for p in cell.ports if p.port_type == "optical"}
    optical_internal = {f"{inst.name},{p.name}" for inst in cell.insts
                        for p in inst.ports if p.port_type == "optical"}
    connections = {}
    for net in raw["nets"]:
        a, b = net["p1"], net["p2"]
        if a in optical_internal and b in optical_internal:
            connections[a] = b
        elif (a in optical_internal) != (b in optical_internal):
            raise ValueError(f"Mixed optical/electrical net: {a} -> {b}")
    result = {"instances": {name: {"component": data["component"],
                                    "settings": data["settings"]}
                            for name, data in raw["instances"].items()},
              "connections": connections,
              "ports": {name: port for name, port in raw["ports"].items()
                        if name in optical_top}}
    return raw, result


def build_mzi_circuit(cell):
    raw, netlist = optical_netlist(cell)
    circuit, info = sax.circuit(netlist=netlist, models=MODELS,
                                backend="filipsson_gunnar")
    return circuit, raw, netlist
