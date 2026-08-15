from flask import Flask, render_template, request, jsonify
from lotto_machine import LottoMatchingMachine
import json

app = Flask(__name__)
machine = LottoMatchingMachine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/set_numbers', methods=['POST'])
def set_numbers():
    data = request.json
    numbers = data.get('numbers', [])
    if machine.set_my_numbers(numbers):
        return jsonify({'success': True, 'message': 'Numbers set successfully!'})
    return jsonify({'success': False, 'message': 'Invalid numbers'})

@app.route('/add_result', methods=['POST'])
def add_result():
    data = request.json
    date = data.get('date')
    numbers = data.get('numbers')
    bonus = data.get('bonus')
    machine.add_historical_result(date, numbers, bonus)
    return jsonify({'success': True})

@app.route('/match')
def match():
    matches = machine.match_numbers()
    return jsonify({'matches': matches})

@app.route('/analysis')
def analysis():
    analysis = machine.analyze_patterns()
    return jsonify(analysis)

@app.route('/predict')
def predict():
    predictions = machine.predict_next_numbers()
    return jsonify({'predictions': predictions})

if __name__ == '__main__':
    app.run(debug=True)