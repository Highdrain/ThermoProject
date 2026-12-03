# Technical documentation

`units.py` converts all inputs to Pa, K, m³/kg, J/kg, J/(kg·K) and dimensionless quality. `validation.py` rejects duplicate, nonfinite and invalid inputs. `calculator.py` translates these to CoolProp HEOS water property calls, converting volume to density by ρ = 1/v. Outputs are converted back to specific volume. This module is independent of the GUI and can be replaced by an interpolation engine with the same result structure.

At subcritical pressure the saturation temperature is checked for P–T ambiguity using a tolerance of max(0.001 K, 10⁻⁶ T). CoolProp's quality classifies saturated states, with a 10⁻⁸ boundary tolerance; quality is unavailable outside the dome. PhaseSI distinguishes liquid and vapor elsewhere. Conditions above both critical coordinates are identified as supercritical. Some solver combinations can be unsupported or nonunique even if listed; errors are reported rather than invented.

For saturated mixtures, steam tables use y = yf + x(yg − yf), for y = v, u, h, s; x = (y − yf)/(yg − yf). Also h = u + Pv. Steam tables normally require interpolation between tabulated saturation conditions; CoolProp evaluates an equation of state instead. Diagrams calculate both dome branches from saturation states, approaching the critical point. The marker uses the calculated state. `gui.py` handles input, presentation and export; `history.py` stores local JSON. Tests verify conversions, errors, phases, round trips, mixture interpolation and energy consistency.

Model and dependency references: CoolProp documentation https://coolprop.org/ ; CustomTkinter https://customtkinter.tomschimansky.com/ ; Matplotlib https://matplotlib.org/ . These describe software, not independent numerical validation.
