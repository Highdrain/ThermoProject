import pytest
from CoolProp.CoolProp import PropsSI
from calculator import calculate

@pytest.mark.parametrize('second,state', [(('T',25,'°C'),'Compressed liquid'),(('x',0,'decimal'),'Saturated liquid'),(('x',.5,'decimal'),'Saturated mixture'),(('x',1,'decimal'),'Saturated vapor'),(('T',200,'°C'),'Superheated steam')])
def test_phases(second,state):
    r=calculate([('P',100,'kPa'),second])
    assert r['state']==state
    v=r['values']
    assert v['h']==pytest.approx(v['u']+v['P']*v['v'],rel=1e-8)

def test_saturation_pt_is_ambiguous():
    t=PropsSI('T','P',100000,'Q',0,'Water')
    with pytest.raises(ValueError,match='saturation'): calculate([('P',100,'kPa'),('T',t,'K')])

def test_equivalent_pressure_units():
    a=calculate([('P',1,'bar'),('T',200,'°C')])['values']
    b=calculate([('P',100,'kPa'),('T',200,'°C')])['values']
    assert a['h']==pytest.approx(b['h'])

@pytest.mark.parametrize('prop,unit', [('h','J/kg'),('s','J/(kg·K)'),('v','m³/kg'),('u','J/kg')])
def test_pressure_round_trip(prop,unit):
    original=calculate([('P',100,'kPa'),('T',200,'°C')])['values']
    back=calculate([('P',100,'kPa'),(prop,original[prop],unit)])['values']
    assert back['T']==pytest.approx(original['T'],rel=1e-5)

def test_saturated_mixture_interpolation():
    r=calculate([('P',100,'kPa'),('x',.5,'decimal')])
    for p in ('v','u','h','s'):
        assert r['values'][p] == pytest.approx((r['saturation']['f'][p]+r['saturation']['g'][p])/2,rel=1e-7)

def test_unsupported_pair():
    with pytest.raises(ValueError,match='not supported'): calculate([('h',1000,'kJ/kg'),('x',.5,'decimal')])
