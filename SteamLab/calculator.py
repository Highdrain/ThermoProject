"""Water-property engine. All inputs and outputs use SI mass-specific units.

CoolProp's HEOS water equation of state supplies the equilibrium properties.
Only pairs known to be supported reliably by its flash solver are exposed here.
"""
from CoolProp.CoolProp import PropsSI, PhaseSI
from validation import validate

FLUID = 'Water'
SUPPORTED = {frozenset(pair) for pair in ('PT', 'Px', 'Tx', 'Ph', 'Ps', 'Pv', 'Pu', 'Th', 'Ts', 'Tv', 'hs')}
KEY = {'P': 'P', 'T': 'T', 'v': 'Dmass', 'u': 'Umass', 'h': 'Hmass', 's': 'Smass', 'x': 'Q'}
OUTPUT = {'P': 'P', 'T': 'T', 'v': 'Dmass', 'u': 'Umass', 'h': 'Hmass', 's': 'Smass'}
PC = PropsSI('Pcrit', FLUID)
TC = PropsSI('Tcrit', FLUID)
PT = PropsSI('ptriple', FLUID)

def saturation(pressure):
    """Return saturated liquid/vapor properties at a subcritical pressure."""
    if not PT <= pressure < PC:
        return None
    result = {}
    for name, q in [('f', 0), ('g', 1)]:
        state = {}
        for prop, key in OUTPUT.items():
            value = PropsSI(key, 'P', pressure, 'Q', q, FLUID)
            state[prop] = 1 / value if prop == 'v' else value
        result[name] = state
    return result

def calculate(pairs):
    values = validate(pairs)
    if frozenset(values) not in SUPPORTED:
        raise ValueError('This property combination is not supported. See Help for supported pairs.')
    if set(values) == {'P', 'T'} and PT <= values['P'] < PC:
        tsat = PropsSI('T', 'P', values['P'], 'Q', 0, FLUID)
        if abs(values['T'] - tsat) <= max(0.001, tsat * 1e-6):
            raise ValueError('Pressure and temperature are at saturation; specify quality or another independent property.')
    args = []
    for prop, value in values.items():
        args.extend((KEY[prop], 1 / value if prop == 'v' else value))
    try:
        result = {}
        for prop, key in OUTPUT.items():
            value = PropsSI(key, *args, FLUID)
            result[prop] = 1 / value if prop == 'v' else value
        q = PropsSI('Q', *args, FLUID)
        phase = PhaseSI(*args, FLUID)
        sat = saturation(result['P'])
    except Exception as exc:
        raise ValueError('The engine could not determine a unique water state for these inputs. Check the values, range and property pair.') from exc
    # CoolProp returns Q = -1 outside the vapor dome; quality has no meaning there.
    result['x'] = min(1.0, max(0.0, q)) if -1e-8 <= q <= 1 + 1e-8 else None
    if result['x'] is not None:
        x = result['x']
        state = 'Saturated liquid' if x <= 1e-8 else 'Saturated vapor' if x >= 1 - 1e-8 else 'Saturated mixture'
        explanation = f'At saturation, vapor mass fraction x = {x:.5g}; liquid mass fraction = {1-x:.5g}.'
    elif result['P'] >= PC and result['T'] >= TC:
        state = 'Supercritical fluid'
        explanation = 'Pressure and temperature are at or above the critical point; liquid and vapor are not distinct.'
    elif phase in ('liquid', 'supercritical_liquid'):
        state = 'Compressed liquid'
        explanation = 'The state is on the liquid side of the saturation boundary.'
    elif phase in ('gas', 'supercritical_gas'):
        state = 'Superheated steam'
        explanation = 'The state is on the vapor side of the saturation boundary.'
    else:
        state = 'Supercritical fluid'
        explanation = f'CoolProp identifies the state as {phase}; ordinary vapor quality is undefined.'
    if sat and result['x'] is None and set(values) == {'P', 'T'}:
        explanation += f" At this pressure, saturation temperature is {sat['f']['T'] - 273.15:.4f} °C."
    return {'values': result, 'inputs': values, 'state': state, 'explanation': explanation, 'saturation': sat}
