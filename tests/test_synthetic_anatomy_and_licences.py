import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/synthetic-anatomy-and-licences/scripts"))

import draw_phantom as d  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402


def test_the_example_and_its_checks():
    d.check()


def test_a_box_that_ignores_growth_cuts_the_shape_off():
    """The trap the skill describes, so that the advice stays true of the code."""
    points, _ = d.slab("axial", 0.0, 0.5)
    ends = (-200, 0, 0), (200, 0, 0)
    right = np.clip(0.5 - (d.rod(points, *ends, 38, grow=7) - 7) / d.VOXEL, 0, 1).sum()
    wrong = np.clip(0.5 - (d.rod(points, *ends, 38) - 7) / d.VOXEL, 0, 1).sum()
    assert right * d.VOXEL**2 == pytest.approx(np.pi * 45**2, rel=0.01)
    assert wrong < 0.95 * right


@pytest.mark.parametrize("plane", ["axial", "coronal", "sagittal"])
def test_a_thick_slice_is_the_mean_of_thin_ones(plane):
    thick = d.load_slice(plane, 0.0, 1.0)
    thin = [d.load_slice(plane, position, 0.5) for position in (-0.25, 0.25)]
    for name in d.TISSUES:
        assert np.allclose(thick[name], (thin[0][name] + thin[1][name]) / 2)
