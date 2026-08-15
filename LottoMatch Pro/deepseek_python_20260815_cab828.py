import random
import pandas as pd
from datetime import datetime, timedelta
import json
import os
from collections import Counter
import requests
from bs4 import BeautifulSoup
import time

class LottoMatchingMachine:
    def __init__(self):
        self.my_numbers = []
        self.historical_results = []
        self.matches = []
        self.data_file = 'lotto_data.json'
        self.load_data()
        
    def load_data(self):
        """Load saved data from file"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                self.my_numbers = data.get('my_numbers', [])
                self.historical_results = data.get('historical_results', [])
                
    def save_data(self):
        """Save data to file"""
        data = {
            'my_numbers': self.my_numbers,
            'historical_results': self.historical_results
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
            
    def set_my_numbers(self, numbers):
        """Set your 19 lucky numbers"""
        if len(numbers) != 19:
            print("Please provide exactly 19 numbers")
            return False
        self.my_numbers = sorted(numbers)
        self.save_data()
        print(f"✅ Your 19 numbers set: {self.my_numbers}")
        return True
        
    def add_historical_result(self, draw_date, winning_numbers, bonus_number=None):
        """Add a historical lottery result"""
        result = {
            'date': draw_date,
            'numbers': sorted(winning_numbers),
            'bonus': bonus_number
        }
        self.historical_results.append(result)
        self.save_data()
        print(f"✅ Added result for {draw_date}")
        
    def fetch_real_time_results(self, country='us', days_back=30):
        """
        Fetch real-time lottery results from the web
        Note: You'll need to adjust this based on actual lottery websites
        """
        print("🌐 Fetching real-time lottery results...")
        
        # Example for US Powerball - you'll need to modify based on your lottery
        try:
            # This is a placeholder - you'll need to implement actual web scraping
            # based on your specific lottery website
            url = "https://www.powerball.com/api/v1/estimates"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                # Process the data based on the API response structure
                # This is just an example
                print("✅ Real-time data fetched successfully")
            else:
                print("⚠️ Could not fetch real-time data, using simulated data")
                self.generate_simulated_results(days_back)
        except:
            print("⚠️ Error fetching real-time data, using simulated data")
            self.generate_simulated_results(days_back)
            
    def generate_simulated_results(self, days_back=30):
        """Generate simulated results for testing"""
        print("🔄 Generating simulated results...")
        for i in range(days_back):
            draw_date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            # Generate random 6 numbers between 1-49 (adjust based on your lottery)
            numbers = sorted(random.sample(range(1, 50), 6))
            bonus = random.randint(1, 49)
            self.add_historical_result(draw_date, numbers, bonus)
            
    def match_numbers(self):
        """Match your numbers against historical results"""
        if not self.my_numbers:
            print("❌ Please set your numbers first!")
            return None
            
        if not self.historical_results:
            print("❌ No historical results available!")
            return None
            
        self.matches = []
        my_set = set(self.my_numbers)
        
        for result in self.historical_results:
            result_set = set(result['numbers'])
            matched_numbers = list(my_set.intersection(result_set))
            match_count = len(matched_numbers)
            
            match_info = {
                'date': result['date'],
                'draw_numbers': result['numbers'],
                'matched_numbers': matched_numbers,
                'match_count': match_count,
                'bonus': result.get('bonus')
            }
            
            if match_count > 0:
                self.matches.append(match_info)
                
        # Sort by match count (highest first)
        self.matches.sort(key=lambda x: x['match_count'], reverse=True)
        return self.matches
        
    def analyze_patterns(self):
        """Analyze patterns in your matches"""
        if not self.matches:
            print("❌ No matches to analyze. Run match_numbers() first.")
            return None
            
        analysis = {
            'total_draws_analyzed': len(self.historical_results),
            'total_matches_found': len(self.matches),
            'match_frequency': {},
            'best_matches': [],
            'number_frequency': Counter(),
            'average_match_count': 0
        }
        
        # Count match frequencies
        for match in self.matches:
            count = match['match_count']
            analysis['match_frequency'][count] = analysis['match_frequency'].get(count, 0) + 1
            # Track which numbers appear most in matches
            for num in match['matched_numbers']:
                analysis['number_frequency'][num] += 1
                
        # Find best matches
        if self.matches:
            max_matches = self.matches[0]['match_count']
            analysis['best_matches'] = [m for m in self.matches if m['match_count'] == max_matches]
            
            # Calculate average
            total = sum(m['match_count'] for m in self.matches)
            analysis['average_match_count'] = total / len(self.matches)
            
        return analysis
        
    def get_top_matching_numbers(self, n=5):
        """Get the top N numbers that appear most frequently in matches"""
        if not self.my_numbers:
            return []
            
        # Count how many times each of your numbers appears in matches
        number_count = {num: 0 for num in self.my_numbers}
        
        for match in self.matches:
            for num in match['matched_numbers']:
                if num in number_count:
                    number_count[num] += 1
                    
        # Sort by frequency
        sorted_numbers = sorted(number_count.items(), key=lambda x: x[1], reverse=True)
        return sorted_numbers[:n]
        
    def predict_next_numbers(self):
        """Generate predictions based on historical patterns"""
        if not self.matches:
            print("❌ No data for prediction. Run match_numbers() first.")
            return None
            
        analysis = self.analyze_patterns()
        
        # Get most frequent numbers from your set
        top_numbers = self.get_top_matching_numbers(10)
        predicted = []
        
        if top_numbers:
            # Weighted selection based on frequency
            numbers = [num for num, count in top_numbers]
            weights = [count for num, count in top_numbers]
            
            # Generate 6 predictions
            for _ in range(6):
                if numbers:
                    # Use weighted random selection
                    chosen = random.choices(numbers, weights=weights, k=1)[0]
                    predicted.append(chosen)
                    # Remove chosen to avoid duplicates
                    idx = numbers.index(chosen)
                    numbers.pop(idx)
                    weights.pop(idx)
                    
        return sorted(predicted)
        
    def display_results(self):
        """Display match results in a nice format"""
        if not self.matches:
            print("No matches found or no data available.")
            return
            
        print("\n" + "="*60)
        print("🎯 LOTTO MATCH RESULTS")
        print("="*60)
        
        # Display top matches
        print(f"\n📊 Total Historical Draws: {len(self.historical_results)}")
        print(f"🎯 Total Matches Found: {len(self.matches)}")
        
        # Best matches
        if self.matches:
            best = self.matches[0]
            print(f"\n🏆 BEST MATCH: {best['match_count']} numbers matched")
            print(f"   Date: {best['date']}")
            print(f"   Draw: {best['draw_numbers']}")
            print(f"   Your numbers matched: {best['matched_numbers']}")
            
        # Show all matches
        print("\n📈 ALL MATCHES:")
        print("-" * 50)
        for i, match in enumerate(self.matches[:10], 1):  # Show top 10
            stars = "⭐" * match['match_count']
            print(f"{i}. {match['date']} - {match['match_count']} matches {stars}")
            print(f"   Matched: {match['matched_numbers']}")
            print(f"   Draw: {match['draw_numbers']}")
            print()
            
    def display_analysis(self):
        """Display pattern analysis"""
        analysis = self.analyze_patterns()
        if not analysis:
            return
            
        print("\n" + "="*60)
        print("📊 PATTERN ANALYSIS")
        print("="*60)
        
        print(f"\n📈 Total Draws Analyzed: {analysis['total_draws_analyzed']}")
        print(f"🎯 Total Matches Found: {analysis['total_matches_found']}")
        print(f"📊 Average Match Count: {analysis['average_match_count']:.2f}")
        
        print("\n🎯 Match Frequency:")
        for count, freq in sorted(analysis['match_frequency'].items(), reverse=True):
            print(f"   {count} matches: {freq} times")
            
        print("\n🔢 Most Frequent Numbers in Matches:")
        for num, freq in analysis['number_frequency'].most_common(10):
            print(f"   Number {num}: {freq} times")
            
    def export_to_csv(self, filename='lotto_analysis.csv'):
        """Export match data to CSV"""
        if not self.matches:
            print("No data to export")
            return
            
        df = pd.DataFrame(self.matches)
        df.to_csv(filename, index=False)
        print(f"✅ Data exported to {filename}")

# Interactive CLI Application
def main():
    machine = LottoMatchingMachine()
    
    print("\n" + "="*60)
    print("🎰 LOTTO MATCHING MACHINE 🎰")
    print("="*60)
    
    while True:
        print("\n📋 MENU:")
        print("1. Set your 19 numbers")
        print("2. Add historical result manually")
        print("3. Fetch real-time results")
        print("4. Run matching")
        print("5. View matches")
        print("6. View analysis")
        print("7. Get predictions")
        print("8. Export data")
        print("9. Generate sample data (for testing)")
        print("10. Exit")
        
        choice = input("\nSelect option (1-10): ")
        
        if choice == '1':
            try:
                numbers = input("Enter 19 numbers separated by commas: ")
                num_list = [int(x.strip()) for x in numbers.split(',')]
                machine.set_my_numbers(num_list)
            except ValueError:
                print("❌ Invalid input. Please enter numbers separated by commas.")
                
        elif choice == '2':
            try:
                date = input("Enter draw date (YYYY-MM-DD): ")
                numbers = input("Enter winning numbers separated by commas: ")
                num_list = [int(x.strip()) for x in numbers.split(',')]
                bonus = input("Enter bonus number (optional, press Enter to skip): ")
                bonus = int(bonus) if bonus else None
                machine.add_historical_result(date, num_list, bonus)
            except ValueError:
                print("❌ Invalid input. Please try again.")
                
        elif choice == '3':
            machine.fetch_real_time_results()
            
        elif choice == '4':
            matches = machine.match_numbers()
            if matches:
                print(f"✅ Found {len(matches)} matches!")
                
        elif choice == '5':
            machine.display_results()
            
        elif choice == '6':
            machine.display_analysis()
            
        elif choice == '7':
            predictions = machine.predict_next_numbers()
            if predictions:
                print(f"\n🔮 Predicted numbers: {predictions}")
                
        elif choice == '8':
            machine.export_to_csv()
            
        elif choice == '9':
            print("Generating sample data for testing...")
            machine.generate_simulated_results(100)
            print("✅ Sample data generated!")
            
        elif choice == '10':
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()