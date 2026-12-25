# IEEE bus systems: data and solved base cases

The test systems with 9, 14, 30, 33, 39, 69 and 118 buses as files you can open anywhere: CSV, Excel and PSS/E RAW. Each comes with its solved load flow, so you can see at once whether your own model is right. The Python and MATLAB programs that solve them are here too.

We use these systems at [ThesisReferences](https://thesisreferences.com) and kept running into copies that disagree with each other. So we put them in one place and wrote down where they differ.

| System | Load | Losses | Lowest voltage | About the system |
| --- | --- | --- | --- | --- |
| [9 buses (WSCC)](ieee9) | 315 MW | 4.641 MW | 0.9956 p.u. at bus 5 | [both bus numberings, machine data](https://thesisreferences.com/blog/ieee-9-bus-system-data) |
| [14 buses](ieee14) | 259 MW | 13.393 MW | 1.0100 p.u. at bus 3 | [compared with the 1993 file](https://thesisreferences.com/blog/ieee-14-bus-system-data) |
| [30 buses](ieee30) | 283.4 MW | 17.557 MW | 0.9922 p.u. at bus 30 | [three networks with one name](https://thesisreferences.com/blog/ieee-30-bus-system-data) |
| [33 buses](ieee33) | 3,715 kW | 202.68 kW | 0.9131 p.u. at bus 18 | [why some papers report 211 kW](https://thesisreferences.com/blog/ieee-33-bus-system-data) |
| [39 buses (New England)](ieee39) | 6,097.1 MW | 43.711 MW | 0.9820 p.u. at bus 31 | [6,097 or 6,254 MW, machine data](https://thesisreferences.com/blog/ieee-39-bus-system-data) |
| [69 buses](ieee69) | 3,802.1 kW | 224.99 kW | 0.9092 p.u. at bus 65 | [with all five tie lines](https://thesisreferences.com/blog/ieee-69-bus-system-data) |
| [118 buses](ieee118) | 4,242 MW | 132.863 MW | 0.9430 p.u. at bus 76 | [3,668 or 4,242 MW](https://thesisreferences.com/blog/ieee-118-bus-system-data) |

![Single-line diagram of the IEEE 33-bus feeder](diagrams/png/ieee33-diagram.png)

## Try it

You need Python with NumPy, or MATLAB or Octave. No toolbox.

```
cd ieee14
python ieee_load_flow.py ieee14        # MATLAB: ieee_load_flow('ieee14')

cd ../ieee33
python ieee33_load_flow.py             # MATLAB: ieee33_load_flow
python ieee33_load_flow.py 7,9,14,32,37   # the same feeder with these lines open: 139.55 kW
```

`python check.py` in the main folder solves all systems and compares them with the results stored here.

## What is in a folder

Every folder works on its own.

- `*-buses.csv`, `*-generators.csv`, `*-branches.csv`: the meshed systems, in per unit on 100 MVA, loads and outputs in MW and MVAr
- `*-lines.csv`, `*-loads.csv`: the two feeders, in ohms, kW and kVAr, at 12.66 kV
- `*-solved-*.csv` and `*-voltages.csv`: the solved base case
- `*-bus-data.xlsx`: the same tables in one Excel file
- `*-bus-data.raw`: for PSS/E and programs that read its files (version 33)
- `ieee9-machines.csv` and `ieee39-machines.csv`: inertia and reactances for stability studies
- the load flow program, for Python and for MATLAB

`diagrams` holds single-line diagrams of all seven systems as PDF, SVG, PNG, TikZ and PowerPoint. You can use and change them in your own papers. `ieee-bus-systems.csv` lists 33 test systems from 4 to 300 buses with their base-case results.

## One name, two versions

Check this before you compare your numbers with a paper.

- **33 buses.** Line 7, from bus 7 to bus 8, is 0.7114 + j0.2351 ohm in some files and 1.7114 + j1.2351 ohm in others. The first gives 202.68 kW of losses, the second 211.00 kW. The tables here have the first; `ieee33-bus-data-211kw.raw` has the second.
- **30 buses.** The archive's system has 283.4 MW of load. MATPOWER's `case30` is a different one with 189.2 MW. Both are here (`ieee30-*` and `case30-*`).
- **30 buses, two digits.** Compared with the paper by Alsac and Stott, two values in the archive look misread: the reactance of line 1-3 (0.1652, the paper has 0.1852) and the resistance of line 16-17 (0.0524, the paper has 0.0824). `ieee30-branches-two-digits-corrected.csv` has the paper's values.
- **39 buses.** MATPOWER's `case39` has 6,254.2 MW of load, PowerFactory's example has 6,097.1 MW. The losses are nearly the same (43.64 and 43.71 MW), so they don't warn you. Bus 31 does: it produces 677.9 or 520.8 MW. Both are here (`case39-*` and `ieee39-*`).
- **69 buses.** MATPOWER's file ends at line 68. The five tie lines that studies add are in `ieee69-tie-lines.csv`, in both versions that are in use.
- **118 buses.** The archive says 3,668 MW and MATPOWER says 4,242 MW. It's the same network: 574 MW are booked at machines in one and as loads in the other, and every voltage is the same.
- **9 buses.** Anderson and Fouad's book and MATPOWER number the buses differently. `ieee9-bus-numbers.csv` translates.

## How it was checked

The programs here solve every case. The RAW files were also solved with [ANDES](https://github.com/CURENT/andes) 2.0.0 and [PowSyBl](https://www.powsybl.org/) 1.18.0. The largest gap to the tables is 0.00005 p.u., which is their rounding. PSS/E itself was not at hand, so please say if it complains.

## Where the data comes from

- 9 buses: P. M. Anderson and A. A. Fouad, *Power System Control and Stability*, 2nd ed., IEEE Press, 2002, [10.1109/9780470545577](https://doi.org/10.1109/9780470545577)
- 14, 30 and 118 buses: R. D. Christie, [Power Systems Test Case Archive](https://labs.ece.uw.edu/pstca/), University of Washington, 1993
- 39 buses: T. Athay, R. Podmore and S. Virmani, "A practical method for the direct analysis of transient stability," 1979, [10.1109/TPAS.1979.319407](https://doi.org/10.1109/TPAS.1979.319407). The machine data: Table 3 of [a paper of 2022](https://www.usenix.org/system/files/sec22-shekari.pdf), compared with two other sources
- 33 buses: M. E. Baran and F. F. Wu, "Network reconfiguration in distribution systems for loss reduction and load balancing," 1989, [10.1109/61.25627](https://doi.org/10.1109/61.25627)
- 69 buses: M. E. Baran and F. F. Wu, "Optimal capacitor placement on radial distribution systems," 1989, [10.1109/61.19265](https://doi.org/10.1109/61.19265)

The values were compared with the case files of [MATPOWER](https://matpower.org/).

## Using it

Cite the original source of the system you use. If the solved cases, the programs or the drawings helped, name this collection too (`CITATION.cff`, or "Cite this repository" on GitHub). Our own parts (solved cases, programs, drawings, this text) are under [CC BY 4.0](LICENSE): use, change and share them. The network data was published by others, as named above, and we claim no rights in those numbers.

Found a mistake? Please open an issue. We'd rather hear it from you than from a reviewer.

## Read more

- [Which IEEE bus system to use](https://thesisreferences.com/blog/ieee-bus-system-list): the full list, from 4 to 300 buses
- [Newton-Raphson load flow in MATLAB](https://thesisreferences.com/blog/newton-raphson-load-flow-matlab-code): the program explained step by step
- [Gauss-Seidel, Newton-Raphson and fast decoupled compared](https://thesisreferences.com/blog/gauss-seidel-newton-raphson-fast-decoupled-comparison)
- [ieee-33-bus-system](https://github.com/thesisreferences/ieee-33-bus-system): more on the 33-bus feeder, with all 50,751 switch settings solved
- [24-hour load data for the 33-bus feeder](https://thesisreferences.com/blog/ieee-33-bus-24-hour-load-data)
- [IEEE citation generator](https://thesisreferences.com/ieee-citation-generator) and [reference checker](https://thesisreferences.com/reference-checker), both free
