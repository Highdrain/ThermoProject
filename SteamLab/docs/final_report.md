# SteamLab — final report draft

## Introduction and objectives
The project aims to determine the thermodynamic state and properties of water from two independent inputs, present engineering units, and explain the result through an accessible desktop application.

## Background and methodology
The seven properties are P, T, v, u, h, s and vapor mass quality x. In the saturation region y = yf + x(yg − yf), and h = u + Pv. SteamLab converts inputs to SI, checks their validity and evaluates CoolProp's HEOS water model. At saturation, P and T are dependent and do not determine mixture quality. The software distinguishes the five required states and identifies supercritical conditions separately.

## Design and implementation
Python modules separate units, validation, calculation, presentation, diagrams and local history. CustomTkinter supplies the desktop interface and Matplotlib plots saturation curves and the current state. The user manual and technical documentation describe operation and architecture. CoolProp is provisional and professor approval remains unconfirmed.

## Testing and accuracy
Automated tests cover units, error conditions, state classification, energy consistency and round trips. On the development machine, 29 tests passed using Python 3.12.15. The desktop workflow still needs checking with a Tcl/Tk-enabled Python installation. Independent steam-table comparison has not yet been completed; use the validation template and cite the exact source. No accuracy claim is made until that work is complete.

## Limitations and future work
Not every pair of thermodynamic properties is supported or uniquely determines a state. Some pairs may be rejected by the library flash solver. Values outside the water model's valid range and ambiguous saturation states must not be interpreted as results. Future work includes independent validation, broader pair coverage with documented uniqueness checks, and an alternative tabular interpolation backend if required.

## References
CoolProp documentation: https://coolprop.org/ ; CustomTkinter: https://customtkinter.tomschimansky.com/ ; Matplotlib: https://matplotlib.org/ . Add the exact independently consulted steam tables and project proposal once available. Document actual development challenges and measured results rather than inventing them.
