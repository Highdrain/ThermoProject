"""Checks that inputs are finite and physically meaningful before calling CoolProp."""
import math
from units import UNITS, to_si

def validate(pairs):
    if len(pairs) != 2 or pairs[0][0] == pairs[1][0]:
        raise ValueError('Choose two different independent properties.')
    values = {}
    for prop, raw, unit in pairs:
        if prop not in UNITS:
            raise ValueError('Unknown property.')
        try:
            value = float(raw)
        except (TypeError, ValueError):
            raise ValueError(f'Enter a valid number for {prop}.') from None
        if not math.isfinite(value):
            raise ValueError(f'{prop} must be a finite number.')
        value = to_si(prop, value, unit)
        if prop in ('P', 'T', 'v') and value <= 0:
            raise ValueError(f'{prop} must be greater than zero in absolute SI units.')
        if prop == 'x' and not 0 <= value <= 1:
            raise ValueError('Vapor quality must be between 0 and 1 (0–100%).')
        values[prop] = value
    return values
