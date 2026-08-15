import os

from flask import Flask, jsonify, request, render_template

from lotto_machine import LottoMatchingMachine

app = Flask(__name__)
machine = LottoMatchingMachine()


@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    return response


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/status')
def api_status():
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
        return jsonify({'success': True, 'message': 'Your 19 numbers were saved successfully.', 'numbers': machine.my_numbers})
    return jsonify({'success': False, 'message': 'Please enter exactly 19 valid numbers between 1 and 49.'})


@app.route('/api/add_result', methods=['POST'])
def add_result():
    payload = request.get_json(silent=True) or {}
    try:
        result = machine.add_historical_result(
            payload.get('date'),
            payload.get('numbers', []),
            payload.get('bonus')
        )
        return jsonify({'success': True, 'result': result})
    except ValueError as exc:
        return jsonify({'success': False, 'message': str(exc)})


@app.route('/api/match')
def match():
    matches = machine.match_numbers()
    return jsonify({'matches': matches})


@app.route('/api/analysis')
def analysis():
    return jsonify(machine.analyze_patterns())


@app.route('/api/predict')
def predict():
    predictions = machine.predict_next_numbers()
    return jsonify({'predictions': predictions})


@app.route('/api/generate_sample', methods=['POST'])
def generate_sample():
    machine.generate_simulated_results(50)
    return jsonify({'success': True, 'message': 'Sample Lotto data generated.', 'draw_count': len(machine.historical_results)})


@app.route('/api/live_results', methods=['POST'])
def live_results():
    payload = request.get_json(silent=True) or {}
    country = payload.get('country', 'us')
    days_back = int(payload.get('days_back', 30))
    results = machine.fetch_real_time_results(country=country, days_back=days_back)
    return jsonify({'success': True, 'results': results})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
