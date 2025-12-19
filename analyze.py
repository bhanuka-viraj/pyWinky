import argparse
import os
import glob
from core.analyzer import DataAnalyzer

def get_latest_csv(directory="output"):
    """Finds the most recently created CSV file in the directory."""
    files = glob.glob(os.path.join(directory, "*.csv"))
    if not files:
        return None
    return max(files, key=os.path.getctime)

def main():
    parser = argparse.ArgumentParser(description="Analyze scraped lead data.")
    parser.add_argument("--file", type=str, help="Path to specific CSV file to analyze")
    args = parser.parse_args()

    filepath = args.file
    
    # Auto-discovery
    if not filepath:
        print("No file specified. Hunting for the latest CSV in output/...")
        filepath = get_latest_csv()
        
    if not filepath:
        print("Error: No CSV files found to analyze.")
        return

    print(f"Target locked: {filepath}")
    
    # Execute Pipeline
    try:
        analyzer = DataAnalyzer(filepath)
        analyzer.load_data()
        analyzer.enrich_data()
        analyzer.visualize()
        print("Analysis complete. Check output/ directory for the dashboard.")
    except Exception as e:
        print(f"Analysis Failed: {e}")

if __name__ == "__main__":
    main()
