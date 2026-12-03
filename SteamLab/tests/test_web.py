from app import app

def test_web_calculation_and_error():
    client = app.test_client()
    assert client.get('/').status_code == 200
    result = client.post('/api/calculate', json={'inputs': [['P', '100', 'kPa'], ['x', '0.5', 'decimal']]})
    assert result.status_code == 200
    assert result.json['state'] == 'Saturated mixture'
    assert result.json['values']['x'] == 0.5
    invalid = client.post('/api/calculate', json={'inputs': [['P', '100', 'kPa'], ['x', '2', 'decimal']]})
    assert invalid.status_code == 400
    assert 'quality' in invalid.json['error'].lower()

def test_web_rejects_malformed_input():
    client = app.test_client()
    for data in ({}, {'inputs': [[], []]}, {'inputs': [['P', {}, 'kPa'], ['T', '25', '°C']]}):
        assert client.post('/api/calculate', json=data).status_code == 400
