"""Every part prints: one solid flat on the bed, inside it, watertight, tops on layer boundaries."""
import pytest
from build123d import Pos

from braider import assembly
from braider.params import P
from cadkit.checks import off_layer_z, open_edges, printable_problems

NAMES = sorted(assembly.prototypes(P))


@pytest.fixture(scope="module")
def protos():
    return assembly.prototypes(P)


@pytest.mark.parametrize("name", NAMES)
def test_prints(protos, name):
    part = protos[name]
    bb = part.bounding_box()
    part = Pos(-bb.min.X, -bb.min.Y, 0) * part  # parts are modelled round their axis; the plates move them
    assert printable_problems(part, P.printer) == []
    assert open_edges(part) == 0


@pytest.mark.parametrize("name", NAMES)
def test_on_layers(protos, name):
    assert off_layer_z(protos[name], P.printer) == []
