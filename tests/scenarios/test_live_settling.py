"""While a set is on its way to a command, a clearly worse grid is corrected at once (live)."""

from __future__ import annotations

import pytest

from sim.device import SimSet
from sim.runner import Simulation, Trace, constant, energy_wh, steps


def _run(*points: tuple[float, float], solar: tuple[tuple[float, float], ...] = (), **kwargs: float) -> tuple[Simulation, Trace]:
    sim = Simulation(
        load=steps(*points), solar=steps(*solar) if solar else constant(0.0), sets=[SimSet(report_lag=1.5, **kwargs)], step_interval=1.0
    )
    sim.engine.set_live(True, 0.0, [])
    return sim, sim.run(140)


def _outputs(sim: Simulation, after: float) -> list[tuple[float, int]]:
    return [(t, w["outputLimit"]) for t, w in sim.sets[0].writes if t > after and "outputLimit" in w]


def test_load_gone_while_ramping_up_cuts_the_export() -> None:
    # 500 -> 1200 W, and 2 s later the load drops to 300 W: 900 W went to the grid for 4 s.
    sim, tr = _run((0, 500), (100, 1200), (102, 300))
    writes = _outputs(sim, 100)
    assert writes[0][1] >= 1100
    assert writes[1][0] < 103.5 and 250 <= writes[1][1] < 700, writes
    assert energy_wh(tr, -1, start=100) < 0.6


@pytest.mark.parametrize("ramp_down", [100.0, 300.0, 2000.0])
def test_own_ramp_down_is_not_corrected_twice(ramp_down: float) -> None:
    # The export while the set still ramps down is ZEPHYR's own: no second step below the load.
    sim, _ = _run((0, 1200), (100, 400), ramp_down=ramp_down)
    writes = _outputs(sim, 100)
    assert writes and min(w for _, w in writes) >= 350, writes


@pytest.mark.parametrize("ramp_up", [50.0, 330.0])
def test_more_load_while_ramping_up_does_not_overshoot(ramp_up: float) -> None:
    sim, _ = _run((0, 400), (100, 900), (102, 1500), ramp_up=ramp_up)
    assert max(w for _, w in _outputs(sim, 100)) <= 1550


def test_solar_drop_while_charging_more_does_not_swing() -> None:
    sim, _ = _run((0, 200), solar=((0, 1000), (100, 2000), (102, 1200)))
    charge = [w["inputLimit"] for t, w in sim.sets[0].writes if t > 100 and "inputLimit" in w]
    assert charge and min(charge) >= 850, charge
