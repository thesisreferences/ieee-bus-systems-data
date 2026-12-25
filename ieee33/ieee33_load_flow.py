"""Load flow for the IEEE 33-bus feeder (Baran and Wu, 1989) with a backward/forward sweep.

Needs only NumPy. Run it, and it prints the losses and the lowest voltage of the base case.
From https://thesisreferences.com/blog/ieee-33-bus-system-data . Free to use and change.
"""
import csv
import sys
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE_KV = 12.66


def read(name):
    with open(HERE / name, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_flow(lines, loads, open_lines=(33, 34, 35, 36, 37), tolerance=1e-10):
    """lines: rows with line, from, to, r_ohm, x_ohm. loads: rows with bus, p_kw, q_kvar.
    open_lines: the line numbers whose switch is open. Returns losses (kW, kVAr) and voltages (p.u.)."""
    n = len(loads)
    s = np.array([complex(float(b["p_kw"]), float(b["q_kvar"])) for b in loads]) * 1e3 / 3  # W per phase
    neighbours = {i: [] for i in range(n)}
    for row in lines:
        if int(row["line"]) in open_lines:
            continue
        a, b = int(row["from"]) - 1, int(row["to"]) - 1
        z = complex(float(row["r_ohm"]), float(row["x_ohm"]))
        neighbours[a].append((b, z))
        neighbours[b].append((a, z))

    # Walk outwards from bus 1: every bus gets one parent. A second way in means a loop.
    parent, impedance, order, queue = {0: None}, {}, [0], deque([0])
    while queue:
        a = queue.popleft()
        for b, z in neighbours[a]:
            if b == parent[a]:
                continue
            if b in parent:
                raise ValueError("The network has a loop. Open one more line.")
            parent[b], impedance[b] = a, z
            order.append(b)
            queue.append(b)
    if len(order) != n:
        raise ValueError("Some buses are not connected. Close one more line.")

    source = BASE_KV * 1e3 / np.sqrt(3)
    v = np.full(n, source, dtype=complex)
    while True:
        current = np.conj(s / v)                      # what each load draws
        for b in reversed(order[1:]):                 # backward: add the currents up
            current[parent[b]] += current[b]
        new = v.copy()
        for b in order[1:]:                           # forward: subtract the voltage drops
            new[b] = new[parent[b]] - impedance[b] * current[b]
        change = np.max(np.abs(new - v))
        v = new
        if change < tolerance * source:
            break
    loss = 3 * sum(abs(current[b]) ** 2 * impedance[b] for b in order[1:]) / 1e3
    return loss.real, loss.imag, np.abs(v) / source


if __name__ == "__main__":
    lines, loads = read("ieee33-lines.csv"), read("ieee33-loads.csv")
    open_lines = tuple(int(x) for x in sys.argv[1].split(",")) if len(sys.argv) > 1 else (33, 34, 35, 36, 37)
    p, q, v = load_flow(lines, loads, open_lines)
    print(f"Open lines: {open_lines}")
    print(f"Losses: {p:.2f} kW and {q:.2f} kVAr")
    print(f"Lowest voltage: {v.min():.4f} p.u. at bus {v.argmin() + 1}")
