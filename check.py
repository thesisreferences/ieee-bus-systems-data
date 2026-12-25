"""Solves every system in these folders and compares it with the solved tables that lie beside the data.

    python check.py

Needs only NumPy. Every line should end with "same" (or "solved", where no table of results lies beside the data).
"""
import csv
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def program(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", HERE / folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def column(path, name):
    with open(HERE / path, newline="", encoding="utf-8-sig") as f:
        return np.array([float(row[name] or 0) for row in csv.DictReader(f)])


def grid(folder, system, solved=None, branches="branches", order=None):
    """A meshed system, solved with Newton-Raphson. (Angles count from the slack bus, so a constant shift is no difference:
    the 118-bus archive sets its slack to 30 degrees.)"""
    tool = program(folder, "ieee_load_flow")
    data = [tool.read(system, table, HERE / folder) for table in ("buses", "generators", branches)]
    result = tool.load_flow(*data)
    text = f"load {result['load'].real:8.1f} MW   losses {result['losses']:8.3f} MW   lowest voltage {result['voltage'].min():.4f} p.u."
    if solved is None:
        return text, None
    place = np.arange(len(data[0])) if order is None else order
    turned = result["angle"][place] - column(solved, "angle_deg")
    return text, max(np.abs(result["voltage"][place] - column(solved, "voltage_pu")).max(), np.abs(turned - turned[0]).max())


def matpower_order():
    """Where each bus of the book stands in MATPOWER's numbering of the 9-bus system."""
    return column("ieee9/ieee9-bus-numbers.csv", "bus_in_matpower").astype(int) - 1


def feeder(number):
    """A radial feeder, solved with a backward/forward sweep."""
    folder = f"ieee{number}"
    tool = program(folder, f"ieee{number}_load_flow")
    lines, loads = tool.read(f"{folder}-lines.csv"), tool.read(f"{folder}-loads.csv")
    losses, _, voltage = tool.load_flow(lines, loads)
    total = sum(float(row["p_kw"]) for row in loads)
    text = f"load {total:8.1f} kW   losses {losses:8.3f} kW   lowest voltage {voltage.min():.4f} p.u."
    return text, np.abs(voltage - column(f"{folder}/{folder}-voltages.csv", "base_case_pu")).max()


CASES = [
    ("9 buses, the book's numbers", lambda: grid("ieee9", "ieee9", "ieee9/ieee9-solved-buses.csv")),
    ("9 buses, MATPOWER's numbers", lambda: grid("ieee9", "case9", "ieee9/ieee9-solved-buses.csv", order=matpower_order())),
    ("14 buses", lambda: grid("ieee14", "ieee14", "ieee14/ieee14-solved-buses.csv")),
    ("30 buses, the archive's", lambda: grid("ieee30", "ieee30", "ieee30/ieee30-solved-buses.csv")),
    ("30 buses, two digits corrected", lambda: grid("ieee30", "ieee30", None, "branches-two-digits-corrected")),
    ("30 buses, MATPOWER's case30", lambda: grid("ieee30", "case30", "ieee30/case30-solved-buses.csv")),
    ("33 buses", lambda: feeder(33)),
    ("39 buses, as in PowerFactory", lambda: grid("ieee39", "ieee39", "ieee39/ieee39-solved-buses.csv")),
    ("39 buses, MATPOWER's case39", lambda: grid("ieee39", "case39", "ieee39/case39-solved-buses.csv")),
    ("69 buses", lambda: feeder(69)),
    ("118 buses", lambda: grid("ieee118", "ieee118", "ieee118/ieee118-solved-buses.csv")),
]

if __name__ == "__main__":
    wrong = 0
    for name, solve in CASES:
        text, gap = solve()
        same = gap is None or gap <= 1.1e-4  # the tables are rounded to four or five digits
        wrong += not same
        print(f"{name:32s}{text}   {'solved' if gap is None else 'same' if same else f'NOT THE SAME: {gap:.5f}'}")
    sys.exit(bool(wrong))
