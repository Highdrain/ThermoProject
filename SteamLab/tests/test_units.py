import pytest
from units import to_si, from_si, UNITS

@pytest.mark.parametrize('prop,value,unit,expected', [('P',1,'bar',100000),('P',100,'kPa',100000),('T',32,'°F',273.15),('T',0,'°C',273.15),('v',1,'L/kg',.001),('x',50,'%',.5),('h',1,'kJ/kg',1000)])
def test_conversions(prop,value,unit,expected):
    assert to_si(prop,value,unit) == pytest.approx(expected)
    assert from_si(prop,expected,unit) == pytest.approx(value)

def test_all_units_round_trip():
    for prop, units in UNITS.items():
        for unit in units:
            assert from_si(prop,to_si(prop,42,unit),unit) == pytest.approx(42)
