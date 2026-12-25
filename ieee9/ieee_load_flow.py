"""Load flow (Newton-Raphson) for an IEEE test system. Needs only NumPy.

    python ieee_load_flow.py ieee14

reads ieee14-buses.csv, ieee14-generators.csv and ieee14-branches.csv from this folder and prints
the solved case. Works the same for the other systems on https://thesisreferences.com . Free to
use and change.
"""
import csv
import sys
from pathlib import Path

import numpy as np

BASE = 100.0  # MVA


def read(system, table, folder=Path(__file__).resolve().parent):
    with open(folder / f"{system}-{table}.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return [{key: value if key in ("type", "name") else float(value or 0) for key, value in row.items()} for row in rows]


def load_flow(buses, generators, branches, tolerance=1e-10):
    place = {int(b["bus"]): i for i, b in enumerate(buses)}
    n = len(buses)

    # 1. The admittance matrix, with taps, phase shifts, line charging and shunts.
    Y = np.zeros((n, n), complex)
    for b in buses:
        i = place[int(b["bus"])]
        Y[i, i] += complex(b.get("shunt_mw_at_1pu", 0), b.get("shunt_mvar_at_1pu", 0)) / BASE
    ends = []
    for line in branches:
        f, t = place[int(line["from_bus"])], place[int(line["to_bus"])]
        y = 1 / complex(line["r_pu"], line["x_pu"])
        half = 0.5j * line["b_total_pu"]
        tap = (line["tap_at_from_bus"] or 1) * np.exp(1j * np.radians(line.get("shift_deg", 0)))
        ends.append((f, t, y, half, tap))
        Y[f, f] += (y + half) / abs(tap) ** 2
        Y[t, t] += y + half
        Y[f, t] -= y / np.conj(tap)
        Y[t, f] -= y / tap

    # 2. What is given: loads, generator output, and the voltage at generator buses.
    demand = np.array([complex(b["load_mw"], b["load_mvar"]) for b in buses]) / BASE
    output = np.zeros(n)
    size = np.ones(n)
    held = set()
    for g in generators:
        i = place[int(g["bus"])]
        output[i] += g["output_mw"] / BASE
        size[i] = g["voltage_setpoint_pu"]
        held.add(i)
    slack = next(i for i, b in enumerate(buses) if b["type"] == "slack")
    angles = [i for i in range(n) if i != slack]
    loads = [i for i in range(n) if i not in held]
    want = output - demand

    # 3. Newton-Raphson: correct angles and voltages until the powers fit.
    angle = np.zeros(n)
    for rounds in range(1, 51):
        V = size * np.exp(1j * angle)
        current = Y @ V
        miss = V * np.conj(current) - want
        error = np.r_[miss.real[angles], miss.imag[loads]]
        if np.max(np.abs(error)) < tolerance:
            break
        by_angle = 1j * np.diag(V) @ np.conj(np.diag(current) - Y @ np.diag(V))
        unit = np.diag(V / np.abs(V))
        by_size = np.diag(V) @ np.conj(Y @ unit) + np.conj(np.diag(current)) @ unit
        J = np.block([
            [by_angle.real[np.ix_(angles, angles)], by_size.real[np.ix_(angles, loads)]],
            [by_angle.imag[np.ix_(loads, angles)], by_size.imag[np.ix_(loads, loads)]],
        ])
        step = np.linalg.solve(J, -error)
        angle[angles] += step[: len(angles)]
        size[loads] += step[len(angles):]
    else:
        raise ValueError("No solution found. Check the data.")

    made = (V * np.conj(Y @ V) + demand) * BASE
    flows = [
        (V[f] * np.conj((y + half) / abs(tap) ** 2 * V[f] - y / np.conj(tap) * V[t]) * BASE,
         V[t] * np.conj((y + half) * V[t] - y / tap * V[f]) * BASE)
        for f, t, y, half, tap in ends
    ]
    return {"voltage": np.abs(V), "angle": np.degrees(np.angle(V)), "made": made, "flows": flows, "rounds": rounds - 1,
            "losses": sum((a + b).real for a, b in flows), "held": held, "load": demand.sum() * BASE}


if __name__ == "__main__":
    system = sys.argv[1] if len(sys.argv) > 1 else "ieee14"
    buses, generators, branches = (read(system, table) for table in ("buses", "generators", "branches"))
    result = load_flow(buses, generators, branches)
    print(f"{system}: solved in {result['rounds']} rounds")
    print(f"Load: {result['load'].real:.1f} MW and {result['load'].imag:.1f} MVAr")
    print(f"Losses: {result['losses']:.2f} MW")
    print("Bus   Voltage (p.u.)   Angle (deg)       MW     MVAr")
    for i, b in enumerate(buses):
        made = "".join(f"{round(x, 1) + 0.0:9.1f}" for x in (result["made"][i].real, result["made"][i].imag)) if i in result["held"] else ""
        print(f"{int(b['bus']):3d}{result['voltage'][i]:14.4f}{result['angle'][i]:14.2f}{made}")
