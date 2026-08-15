import os
import sys

from flask import Flask, jsonify, request

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from lotto_machine import LottoMatchingMachine

app = Flask(__name__)
machine = LottoMatchingMachine()


@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({
        'app': 'LottoMatch Pro',
        'status': 'online',
        'my_numbers': machine.my_numbers,
        'draw_count': len(machine.historical_results),
    })


@app.route('/api/set_numbers', methods=['POST'])
def set_numbers():
    payload = request.get_json(silent=True) or {}
    numbers = payload.get('numbers', [])
    if machine.set_my_numbers(numbers):
        return jsonify({'success': True, 'numbers': machine.my_numbers})
    return jsonify({'success': False, 'message': 'Invalid numbers'})


@app.route('/api/match', methods=['GET'])
def match():
    return jsonify({'matches': machine.match_numbers()})


@app.route('/api/analysis', methods=['GET'])
def analysis():
    return jsonify(machine.analyze_patterns())


@app.route('/api/predict', methods=['GET'])
def predict():
    return jsonify({'predictions': machine.predict_next_numbers()})


@app.route('/api/generate_sample', methods=['POST'])
def generate_sample():
    machine.generate_simulated_results(30)
    return jsonify({'success': True})


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def catch_all(path):
    return jsonify({'app': 'LottoMatch Pro', 'mode': 'Firebase Cloud Function'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
