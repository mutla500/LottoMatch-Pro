import pytest

from app import app
from lotto_machine import LottoMatchingMachine


@pytest.fixture
def machine():
    return LottoMatchingMachine()


def test_set_my_numbers_accepts_valid_list(machine):
    assert machine.set_my_numbers([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]) is True
    assert machine.my_numbers == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]


def test_set_my_numbers_rejects_invalid_list(machine):
    assert machine.set_my_numbers([1, 2, 3, 4, 5]) is False


def test_match_numbers_returns_sorted_matches(machine):
    machine.set_my_numbers([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19])
    machine.historical_results = [
        {"date": "2024-01-01", "numbers": [1, 2, 3, 20, 21, 22], "bonus": 23},
        {"date": "2024-01-02", "numbers": [10, 11, 12, 13, 30, 31], "bonus": 32},
    ]

    matches = machine.match_numbers()
    assert len(matches) == 2
    assert matches[0]["match_count"] >= matches[1]["match_count"]
    assert matches[0]["matched_numbers"] == [10, 11, 12, 13]


def test_predict_next_numbers_returns_sorted_predictions(machine):
    machine.set_my_numbers([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19])
    machine.historical_results = [
        {"date": "2024-01-01", "numbers": [1, 2, 3, 4, 5, 6], "bonus": 7},
        {"date": "2024-01-02", "numbers": [1, 2, 3, 4, 20, 21], "bonus": 22},
        {"date": "2024-01-03", "numbers": [10, 11, 12, 13, 14, 15], "bonus": 16},
    ]
    machine.matches = machine.match_numbers()

    predicted = machine.predict_next_numbers()
    assert isinstance(predicted, list)
    assert all(isinstance(n, int) for n in predicted)
    assert predicted == sorted(predicted)


def test_api_status_allows_cross_origin_requests():
    client = app.test_client()
    response = client.get('/api/status')

    assert response.status_code == 200
    assert response.headers.get('Access-Control-Allow-Origin') in {'*', 'https://lottomatch-pro.web.app'}
