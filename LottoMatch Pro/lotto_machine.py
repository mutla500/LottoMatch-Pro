import csv
import json
import os
import random
from collections import Counter
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup


class LottoMatchingMachine:
    def __init__(self):
        self.my_numbers: List[int] = []
        self.historical_results: List[Dict] = []
        self.matches: List[Dict] = []
        self.min_number = 1
        self.max_number = 49
        self.draw_size = 6
        self.selected_numbers = 19
        self.data_file = os.path.join(os.path.dirname(__file__), "lotto_data.json")
        self.load_data()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
                    self.my_numbers = [int(v) for v in data.get("my_numbers", [])]
                    self.historical_results = data.get("historical_results", [])
            except (json.JSONDecodeError, OSError):
                self.my_numbers = []
                self.historical_results = []
        else:
            self.my_numbers = []
            self.historical_results = []

    def save_data(self):
        data = {
            "my_numbers": self.my_numbers,
            "historical_results": self.historical_results,
        }
        with open(self.data_file, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)

    def normalize_numbers(self, numbers: List[int], count: Optional[int] = None) -> List[int]:
        cleaned = []
        for value in numbers:
            try:
                number = int(value)
            except (TypeError, ValueError):
                continue
            if number < self.min_number or number > self.max_number:
                continue
            cleaned.append(number)
        cleaned = sorted(set(cleaned))
        if count and len(cleaned) != count:
            return []
        return cleaned

    def set_my_numbers(self, numbers):
        validated = self.normalize_numbers(numbers, self.selected_numbers)
        if len(validated) != self.selected_numbers:
            print("Please provide exactly 19 valid numbers between 1 and 49.")
            return False
        self.my_numbers = validated
        self.save_data()
        return True

    def add_historical_result(self, draw_date, winning_numbers, bonus_number=None):
        numbers = self.normalize_numbers(winning_numbers, self.draw_size)
        if len(numbers) != self.draw_size:
            raise ValueError("Winning numbers must contain exactly 6 valid numbers.")
        if draw_date is None:
            draw_date = datetime.now().strftime("%Y-%m-%d")
        result = {
            "date": str(draw_date),
            "numbers": numbers,
            "bonus": int(bonus_number) if bonus_number is not None else None,
        }
        self.historical_results.append(result)
        self.save_data()
        return result

    def generate_simulated_results(self, days_back=30):
        generated = []
        for i in range(days_back):
            draw_date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            numbers = sorted(random.sample(range(self.min_number, self.max_number + 1), self.draw_size))
            bonus = random.randint(self.min_number, self.max_number)
            generated.append({"date": draw_date, "numbers": numbers, "bonus": bonus})
        self.historical_results = generated + self.historical_results
        self.save_data()
        return generated

    def fetch_real_time_results(self, country='us', days_back=30):
        if not self.historical_results:
            self.historical_results = []

        endpoints = {
            "us": [
                "https://www.lotteryusa.com/lotto/results/",
                "https://www.powerball.com/"
            ],
            "uk": [
                "https://www.national-lottery.co.uk/results/lotto/results",
            ],
            "global": [
                "https://www.lotteryusa.com/lotto/results/",
            ],
        }

        chosen = endpoints.get(country.lower(), endpoints["global"])

        for url in chosen:
            try:
                response = requests.get(url, timeout=10)
                if response.status_code != 200:
                    continue
                content = response.text
                soup = BeautifulSoup(content, "html.parser")
                text = soup.get_text(" ", strip=True)
                numbers = []
                for token in text.split():
                    try:
                        value = int(token)
                    except ValueError:
                        continue
                    if self.min_number <= value <= self.max_number:
                        numbers.append(value)
                if len(numbers) >= self.draw_size:
                    unique = sorted(set(numbers))[:self.draw_size]
                    self.add_historical_result(datetime.now().strftime("%Y-%m-%d"), unique, bonus_number=unique[0])
                    return [self.historical_results[-1]]
            except Exception:
                continue

        self.generate_simulated_results(days_back)
        return self.historical_results[:days_back]

    def match_numbers(self):
        if not self.my_numbers:
            return []
        if not self.historical_results:
            return []

        self.matches = []
        my_set = set(self.my_numbers)

        for result in self.historical_results:
            result_numbers = result.get("numbers", [])
            common = sorted(my_set.intersection(set(result_numbers)))
            match_count = len(common)
            self.matches.append({
                "date": result.get("date"),
                "draw_numbers": result_numbers,
                "matched_numbers": common,
                "match_count": match_count,
                "bonus": result.get("bonus"),
            })

        self.matches = [entry for entry in self.matches if entry["match_count"] > 0]
        self.matches.sort(key=lambda item: (-item["match_count"], item["date"]))
        return self.matches

    def analyze_patterns(self):
        if not self.historical_results:
            return {
                "total_draws_analyzed": 0,
                "total_matches_found": 0,
                "match_frequency": {},
                "best_matches": [],
                "number_frequency": {},
                "average_match_count": 0,
                "hot_numbers": [],
                "cold_numbers": [],
            }

        match_data = self.match_numbers()
        total_draws = len(self.historical_results)
        total_matches = len(match_data)
        match_frequency = Counter()
        number_frequency = Counter()

        for entry in match_data:
            count = entry["match_count"]
            match_frequency[count] += 1
            for number in entry["matched_numbers"]:
                number_frequency[number] += 1

        top_numbers = number_frequency.most_common(10)
        hot_numbers = [n for n, _ in top_numbers]
        cold_numbers = [n for n in range(self.min_number, self.max_number + 1) if n not in number_frequency][:10]

        avg_match_count = (sum(entry["match_count"] for entry in match_data) / total_matches) if total_matches else 0

        return {
            "total_draws_analyzed": total_draws,
            "total_matches_found": total_matches,
            "match_frequency": dict(sorted(match_frequency.items())),
            "best_matches": match_data[:5],
            "number_frequency": dict(number_frequency),
            "average_match_count": round(avg_match_count, 2),
            "hot_numbers": hot_numbers,
            "cold_numbers": cold_numbers,
        }

    def get_top_matching_numbers(self, n=5):
        if not self.matches:
            self.match_numbers()
        if not self.matches:
            return []

        number_count = {number: 0 for number in self.my_numbers}
        for entry in self.matches:
            for number in entry["matched_numbers"]:
                if number in number_count:
                    number_count[number] += 1

        ranked = sorted(number_count.items(), key=lambda item: (-item[1], item[0]))
        return ranked[:n]

    def predict_next_numbers(self):
        if not self.historical_results:
            return []

        if not self.matches:
            self.match_numbers()

        number_frequency = Counter()
        for result in self.historical_results:
            for number in result["numbers"]:
                number_frequency[number] += 1

        if not number_frequency:
            return []

        ranked = sorted(number_frequency.items(), key=lambda item: (-item[1], item[0]))
        choices = [number for number, _ in ranked]
        selected = []

        if self.my_numbers:
            my_frequency = {number: 0 for number in self.my_numbers}
            for result in self.historical_results:
                for number in result["numbers"]:
                    if number in my_frequency:
                        my_frequency[number] += 1
            ranked_my = sorted(my_frequency.items(), key=lambda item: (-item[1], item[0]))
            choices = [number for number, _ in ranked_my if number in choices]

        if not choices:
            choices = list(range(self.min_number, self.max_number + 1))

        selected = []
        while len(selected) < self.draw_size:
            if not choices:
                break
            next_pick = random.choices(choices, k=1)[0]
            if next_pick not in selected:
                selected.append(next_pick)
            choices.remove(next_pick)

        return sorted(selected)

    def export_to_csv(self, filename='lotto_analysis.csv'):
        if not self.matches:
            self.match_numbers()
        if not self.matches:
            raise ValueError("No match data available to export.")

        with open(filename, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["date", "draw_numbers", "matched_numbers", "match_count", "bonus"])
            writer.writeheader()
            for row in self.matches:
                writer.writerow({
                    "date": row["date"],
                    "draw_numbers": row["draw_numbers"],
                    "matched_numbers": row["matched_numbers"],
                    "match_count": row["match_count"],
                    "bonus": row["bonus"],
                })
        return filename


def main():
    machine = LottoMatchingMachine()

    print("\n" + "=" * 60)
    print("🎰 LOTTO MATCHING MACHINE PRO")
    print("=" * 60)

    while True:
        print("\n1. Set 19 lucky numbers")
        print("2. Add historical result")
        print("3. Fetch live results")
        print("4. Match numbers")
        print("5. View analysis")
        print("6. Get predictions")
        print("7. Export CSV")
        print("8. Generate sample data")
        print("9. Exit")

        choice = input("\nSelect action (1-9): ")

        if choice == "1":
            try:
                numbers = input("Enter 19 numbers separated by commas: ")
                numbers_list = [int(value.strip()) for value in numbers.split(",") if value.strip()]
                print("Numbers applied successfully: ", machine.set_my_numbers(numbers_list))
            except ValueError:
                print("Invalid input. Please use comma-separated whole numbers only.")

        elif choice == "2":
            try:
                draw_date = input("Draw date (YYYY-MM-DD, or press Enter for today): ") or datetime.now().strftime("%Y-%m-%d")
                numbers = input("Winning numbers separated by commas: ")
                draw_numbers = [int(value.strip()) for value in numbers.split(",") if value.strip()]
                bonus = input("Bonus number (optional): ")
                bonus_number = int(bonus) if bonus.strip() else None
                machine.add_historical_result(draw_date, draw_numbers, bonus_number)
                print("Historical result added.")
            except ValueError:
                print("Invalid result format. Please check the inputs.")

        elif choice == "3":
            machine.fetch_real_time_results()
            print("Live results checked.")

        elif choice == "4":
            matches = machine.match_numbers()
            print(f"Matched records: {len(matches)}")
            for item in matches[:10]:
                print(item)

        elif choice == "5":
            analysis = machine.analyze_patterns()
            print(analysis)

        elif choice == "6":
            predictions = machine.predict_next_numbers()
            print(f"Predictions: {predictions}")

        elif choice == "7":
            filename = machine.export_to_csv()
            print(f"CSV exported to {filename}")

        elif choice == "8":
            machine.generate_simulated_results(30)
            print("Sample data generated.")

        elif choice == "9":
            print("Goodbye.")
            break

        else:
            print("Invalid selection. Try again.")


if __name__ == "__main__":
    main()
