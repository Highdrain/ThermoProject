"""Conversions between display units and the SI units used by the engine."""
UNITS = {
    'P': ('kPa', 'Pa', 'MPa', 'bar'), 'T': ('°C', 'K', '°F'),
    'v': ('m³/kg', 'L/kg'), 'u': ('kJ/kg', 'J/kg'),
    'h': ('kJ/kg', 'J/kg'), 's': ('kJ/(kg·K)', 'J/(kg·K)'),
    'x': ('decimal', '%'),
}
NAMES = {'P': 'Pressure', 'T': 'Temperature', 'v': 'Specific volume',
         'u': 'Internal energy', 'h': 'Enthalpy', 's': 'Entropy', 'x': 'Vapor quality'}

def to_si(prop, value, unit):
    if unit not in UNITS[prop]:
        raise ValueError(f'Unsupported unit for {prop}: {unit}')
    if prop == 'T':
        return value + 273.15 if unit == '°C' else (value - 32) * 5 / 9 + 273.15 if unit == '°F' else value
    factors = {'kPa': 1000, 'MPa': 1e6, 'bar': 1e5, 'L/kg': .001,
               'kJ/kg': 1000, 'kJ/(kg·K)': 1000, '%': .01}
    return value * factors.get(unit, 1)

def from_si(prop, value, unit):
    if value is None:
        return None
    if unit not in UNITS[prop]:
        raise ValueError(f'Unsupported unit for {prop}: {unit}')
    if prop == 'T':
        return value - 273.15 if unit == '°C' else (value - 273.15) * 9 / 5 + 32 if unit == '°F' else value
    return value / to_si(prop, 1, unit)
