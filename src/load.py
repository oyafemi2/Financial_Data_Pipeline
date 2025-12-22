import pandas as pd
import json
import os
from datetime import datetime
import csv
from pathlib import Path

class DataLoader:
    def __init__(self, base_data_dir='data'):
        self.base_data_dir = Path(base_data_dir)
        self.create_directories()
        
    def create_directories(self):
        """Create necessary directories for data storage"""
        directories = ['raw', 'processed', 'archives', 'reports']
        for dir_name in directories:
            dir_path = self.base_data_dir / dir_name
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def generate_filename(self, data_type, category='raw'):
        """Generate timestamped filename"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{data_type}_{timestamp}.csv"
    
    def save_raw_data(self, df, data_type, symbol):
        """Save raw extracted data"""
        if df.empty:
            print(f"No data to save for {symbol}")
            return None
        
        filename = f"{data_type}_{symbol}_{datetime.now().strftime('%Y%m%d')}.csv"
        filepath = self.base_data_dir / 'raw' / filename
        
        # Save to CSV
        df.to_csv(filepath, index=False)
        print(f"Raw data saved: {filepath}")
        
        # Also save metadata
        self.save_metadata(data_type, symbol, filepath, len(df))
        
        return filepath
    
    def save_processed_data(self, df, data_type, symbol):
        """Save processed/transformed data"""
        if df.empty:
            return None
        
        filename = f"{data_type}_{symbol}_processed_{datetime.now().strftime('%Y%m%d')}.csv"
        filepath = self.base_data_dir / 'processed' / filename
        
        # Save processed data
        df.to_csv(filepath, index=False)
        print(f"Processed data saved: {filepath}")
        
        return filepath
    
    def save_metadata(self, data_type, symbol, filepath, record_count):
        """Save metadata about the data extraction"""
        metadata = {
            'data_type': data_type,
            'symbol': symbol,
            'filepath': str(filepath),
            'extraction_time': datetime.now().isoformat(),
            'record_count': record_count,
            'file_size_bytes': os.path.getsize(filepath) if os.path.exists(filepath) else 0
        }
        
        # Append to metadata log
        metadata_file = self.base_data_dir / 'metadata.json'
        
        metadata_list = []
        if metadata_file.exists():
            with open(metadata_file, 'r') as f:
                try:
                    metadata_list = json.load(f)
                except json.JSONDecodeError:
                    metadata_list = []
        
        metadata_list.append(metadata)
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata_list, f, indent=2)
    
    def archive_old_data(self, days_to_keep=7):
        """Archive data older than specified days"""
        raw_dir = self.base_data_dir / 'raw'
        archive_dir = self.base_data_dir / 'archives'
        
        current_time = datetime.now()
        
        for file_path in raw_dir.glob('*.csv'):
            file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
            if (current_time - file_time).days > days_to_keep:
                # Move to archive
                archive_path = archive_dir / file_path.name
                file_path.rename(archive_path)
                print(f"Archived: {file_path.name}")
    
    def generate_report(self):
        """Generate a summary report of data pipeline"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'data_summary': {}
        }
        
        # Count files in each directory
        for dir_name in ['raw', 'processed', 'archives']:
            dir_path = self.base_data_dir / dir_name
            csv_files = list(dir_path.glob('*.csv'))
            report['data_summary'][dir_name] = {
                'file_count': len(csv_files),
                'total_size_mb': sum(f.stat().st_size for f in csv_files) / (1024 * 1024)
            }
        
        # Read metadata for latest extraction
        metadata_file = self.base_data_dir / 'metadata.json'
        if metadata_file.exists():
            with open(metadata_file, 'r') as f:
                try:
                    metadata = json.load(f)
                    report['latest_extractions'] = metadata[-5:]  # Last 5 extractions
                except json.JSONDecodeError:
                    report['latest_extractions'] = []
        
        # Save report
        report_file = self.base_data_dir / 'reports' / f"report_{datetime.now().strftime('%Y%m%d')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Also create a markdown version for GitHub
        self.generate_markdown_report(report, report_file)
        
        return report
    
    def generate_markdown_report(self, report, report_file):
        """Generate a markdown version of the report"""
        md_file = self.base_data_dir / 'reports' / f"report_{datetime.now().strftime('%Y%m%d')}.md"
        
        with open(md_file, 'w') as f:
            f.write("# Data Pipeline Report\n\n")
            f.write(f"**Generated at:** {report['generated_at']}\n\n")
            
            f.write("## Data Summary\n")
            for dir_name, stats in report['data_summary'].items():
                f.write(f"- **{dir_name.capitalize()}:** {stats['file_count']} files, {stats['total_size_mb']:.2f} MB\n")
            
            f.write("\n## Latest Extractions\n")
            if 'latest_extractions' in report and report['latest_extractions']:
                f.write("| Data Type | Symbol | Records | Time |\n")
                f.write("|-----------|--------|---------|------|\n")
                for ext in report['latest_extractions']:
                    f.write(f"| {ext['data_type']} | {ext['symbol']} | {ext['record_count']} | {ext['extraction_time'][:19]} |\n")
            else:
                f.write("No recent extractions found.\n")
            
            f.write(f"\n*Full JSON report available at: `{report_file.name}`*")

if __name__ == "__main__":
    # Test the loader
    loader = DataLoader()
    
    from extract import FinancialDataExtractor
    from transform import DataTransformer
    
    extractor = FinancialDataExtractor()
    transformer = DataTransformer()
    
    # Test with stock data
    print("Testing data pipeline...")
    stock_data = extractor.get_stock_data('IBM')
    if not stock_data.empty:
        cleaned_stock = transformer.clean_stock_data(stock_data)
        raw_path = loader.save_raw_data(stock_data, 'stock', 'IBM')
        processed_path = loader.save_processed_data(cleaned_stock, 'stock', 'IBM')
        
        print(f"Raw data saved to: {raw_path}")
        print(f"Processed data saved to: {processed_path}")
    
    # Generate report
    report = loader.generate_report()
    print("\nReport generated successfully!")
