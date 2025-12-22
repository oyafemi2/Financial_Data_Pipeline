#!/usr/bin/env python3
"""
Main orchestration script for the financial data pipeline.
Run this to execute the complete ETL process.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.extract import FinancialDataExtractor
from src.transform import DataTransformer
from src.load import DataLoader
from datetime import datetime

def main():
    print("🚀 Starting Financial Data Pipeline")
    print(f"Execution time: {datetime.now().isoformat()}")
    print("-" * 50)
    
    # Initialize components
    extractor = FinancialDataExtractor()
    transformer = DataTransformer()
    loader = DataLoader()
    
    # Define what to extract
    stock_symbols = ['IBM', 'AAPL', 'MSFT']
    crypto_coins = ['bitcoin', 'ethereum']
    
    all_processed_files = []
    
    # Extract and process stocks
    print("\n📈 Processing Stocks...")
    for symbol in stock_symbols:
        try:
            print(f"  Extracting {symbol}...")
            raw_stock = extractor.get_stock_data(symbol)
            
            if not raw_stock.empty:
                processed_stock = transformer.clean_stock_data(raw_stock)
                
                # Save data
                raw_path = loader.save_raw_data(raw_stock, 'stock', symbol)
                processed_path = loader.save_processed_data(processed_stock, 'stock', symbol)
                
                if processed_path:
                    all_processed_files.append(processed_path)
                    print(f"    ✓ {symbol}: {len(processed_stock)} records processed")
                else:
                    print(f"    ✗ {symbol}: Failed to save data")
            else:
                print(f"    ✗ {symbol}: No data retrieved")
                
        except Exception as e:
            print(f"    ✗ Error processing {symbol}: {e}")
    
    # Extract and process cryptocurrencies
    print("\n💰 Processing Cryptocurrencies...")
    for coin in crypto_coins:
        try:
            print(f"  Extracting {coin}...")
            raw_crypto = extractor.get_crypto_data(coin)
            
            if not raw_crypto.empty:
                processed_crypto = transformer.clean_crypto_data(raw_crypto)
                
                # Save data
                raw_path = loader.save_raw_data(raw_crypto, 'crypto', coin)
                processed_path = loader.save_processed_data(processed_crypto, 'crypto', coin)
                
                if processed_path:
                    all_processed_files.append(processed_path)
                    print(f"    ✓ {coin}: {len(processed_crypto)} records processed")
                else:
                    print(f"    ✗ {coin}: Failed to save data")
            else:
                print(f"    ✗ {coin}: No data retrieved")
                
        except Exception as e:
            print(f"    ✗ Error processing {coin}: {e}")
    
    # Archive old data
    print("\n🗄️  Archiving old data...")
    loader.archive_old_data(days_to_keep=3)
    
    # Generate report
    print("\n📊 Generating pipeline report...")
    report = loader.generate_report()
    
    print("\n" + "=" * 50)
    print("✅ Pipeline Execution Complete!")
    print(f"Processed files: {len(all_processed_files)}")
    print(f"Total raw data size: {report['data_summary']['raw']['total_size_mb']:.2f} MB")
    print(f"Data saved in: data/ directory")
    print("=" * 50)

if __name__ == "__main__":
    main()
