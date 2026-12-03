import pytest
from validation import validate

@pytest.mark.parametrize('pairs', [[('P','-100','kPa'),('T','20','°C')], [('P','1','bar'),('P','2','bar')], [('P','1','bar'),('x','1.5','decimal')], [('T','-274','°C'),('P','1','bar')], [('v','0','m³/kg'),('P','1','bar')], [('P','nan','Pa'),('T','1','K')], [('P','inf','Pa'),('T','1','K')], [('P','','Pa'),('T','1','K')]])
def test_invalid(pairs):
    with pytest.raises(ValueError): validate(pairs)
