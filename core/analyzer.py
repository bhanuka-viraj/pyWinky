import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime
from core.llm import llm

class DataAnalyzer:
    def __init__(self, filepath):
        self.filepath = filepath
        self.df = None
        self.output_dir = "output"

    def load_data(self):
        """Loads CSV and performs basic cleaning."""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"File not found: {self.filepath}")
        
        print(f"Loading data from {self.filepath}...")
        self.df = pd.read_csv(self.filepath)
        
        # Deduplicate
        initial_count = len(self.df)
        self.df.drop_duplicates(subset=['Name'], keep='first', inplace=True)
        print(f"Loaded {len(self.df)} records (removed {initial_count - len(self.df)} duplicates).")
        
        # Fill missing
        self.df['Phone'] = self.df['Phone'].fillna('Missing')
        self.df['Website'] = self.df['Website'].fillna('Missing')
        
        return self.df

    def enrich_data(self):
        """Uses AI model to classify businesses based on name."""
        print("Enriching data with AI categorization (this may take a moment)...")
        categories = []
        
        # Batch processing might be too complex for a simple loop, so we do row by row for now
        # Limiting to top 5 for demo speed
        
        df_subset = self.df.head(5).copy()
        
        for index, row in df_subset.iterrows():
            name = row['Name']
            prompt = (
                f"Categorize the business '{name}' into a short 1-2 word niche (e.g., 'Italian Restaurant', 'Gym', 'Hotel', 'Law Firm'). "
                "Return ONLY the category name, nothing else."
            )
            category = llm.ask_qwen(prompt, system_prompt="You are a data classifier.")
            row_cat = category.strip().replace('"', '').replace("'", "")
            categories.append(row_cat)
            print(f"Classified '{name}' -> {row_cat}")
            
        # Match length for assignment or join. Simpler to just assign to the subset and update.
        # For this demo, we'll just keep the subset or fill the rest with 'Unclassified'
        self.df['Category'] = 'Unclassified'
        self.df.loc[df_subset.index, 'Category'] = categories
        return self.df

    def visualize(self):
        """Generates dashboard plots."""
        if self.df is None:
            print("No data loaded.")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plot_filename = os.path.join(self.output_dir, f"dashboard_{timestamp}.png")
        
        # Setup Grid
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'Lead Analysis Dashboard - {os.path.basename(self.filepath)}', fontsize=16)

        # 1. Contact Availability (Pie)
        has_phone = (self.df['Phone'] != 'Missing').sum()
        no_phone = (self.df['Phone'] == 'Missing').sum()
        axes[0, 0].pie([has_phone, no_phone], labels=['Phone Available', 'Missing'], autopct='%1.1f%%', colors=['#66b3ff', '#ff9999'])
        axes[0, 0].set_title('Phone Number Availability')

        # 2. Website Availability (Pie)
        has_site = (self.df['Website'] != 'Missing').sum()
        no_site = (self.df['Website'] == 'Missing').sum()
        axes[0, 1].pie([has_site, no_site], labels=['Website Available', 'Missing'], autopct='%1.1f%%', colors=['#99ff99', '#ffcc99'])
        axes[0, 1].set_title('Website Availability')

        # 3. Top Keywords in Names (Bar)
        # Simple extraction
        all_words = " ".join(self.df['Name'].astype(str)).lower().split()
        # Filter common stopwords roughly
        stopwords = set(['the', 'and', 'inc', 'llc', '-', '&', 'of', 'in', 'at'])
        filtered_words = [w for w in all_words if w not in stopwords and len(w) > 2]
        from collections import Counter
        common_words = Counter(filtered_words).most_common(10)
        
        if common_words:
            words, counts = zip(*common_words)
            sns.barplot(x=list(counts), y=list(words), ax=axes[1, 0], palette='viridis')
            axes[1, 0].set_title('Top 10 Branding Keywords')
        else:
            axes[1, 0].text(0.5, 0.5, 'Not enough data', ha='center')

        # 4. Niche Distribution (if enriched)
        if 'Category' in self.df.columns:
            top_cats = self.df['Category'].value_counts().head(5)
            sns.barplot(x=top_cats.values, y=top_cats.index, ax=axes[1, 1], palette='rocket')
            axes[1, 1].set_title('Top 5 Business Niches (AI Classified)')
        else:
             axes[1, 1].text(0.5, 0.5, 'Enrichment skipped', ha='center')

        plt.tight_layout()
        plt.savefig(plot_filename)
        print(f"Dashboard saved to {plot_filename}")
        plt.close()

