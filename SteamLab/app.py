"""HTTP interface for SteamLab. The desktop entry point remains main.py."""
from flask import Flask, jsonify, request, send_from_directory
from calculator import calculate
from units import UNITS, NAMES

app = Flask(__name__, static_folder='web', static_url_path='/static')

@app.get('/')
def index():
    return send_from_directory('web', 'index.html')

@app.get('/api/properties')
def properties():
    return jsonify({'units': UNITS, 'names': NAMES})

@app.post('/api/calculate')
def calculate_state():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('inputs'), list):
        return jsonify(error='Provide two property inputs.'), 400
    pairs = data['inputs']
    if len(pairs) != 2 or any(not isinstance(p, list) or len(p) != 3 or not all(isinstance(v, (str, int, float)) and not isinstance(v, bool) for v in p) for p in pairs):
        return jsonify(error='Each input must contain a property, value and unit.'), 400
    try:
        result = calculate(pairs)
    except (ValueError, TypeError, KeyError) as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception('Calculation failed')
        return jsonify(error='The calculation could not be completed. Check the inputs and try again.'), 400
    return jsonify(result)
