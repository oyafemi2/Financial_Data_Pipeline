import pandas as pd
import os
from pathlib import Path
from datetime import datetime, timedelta

def test_data_files_exist():
    """Test that data files are being created"""
    data_dir = Path('data/processed')
    
    # Check if directory exists
    assert data_dir.exists(), "Processed data directory does not exist"
    
    # Check for recent CSV files (last 2 days)
    recent_files = []
    for file in data_dir.glob('*.csv'):
        file_time = datetime.fromtimestamp(file.stat().st_mtime)
        if datetime.now() - file_time < timedelta(days=2):
            recent_files.append(file)
    
    assert len(recent_files) > 0, f"No recent data files found in {data_dir}"
    print(f"Found {len(recent_files)} recent data files")

def test_csv_structure():
    """Test that CSV files have expected structure"""
    data_dir = Path('data/processed')
    
    for file in data_dir.glob('*stock*.csv'):
        if datetime.now() - datetime.fromtimestamp(file.stat().st_mtime) < timedelta(days=2):
            df = pd.read_csv(file)
            
            # Check required columns for stock data
            required_columns = ['date', 'symbol', 'close_price']
            for col in required_columns:
                assert col in df.columns, f"Missing column {col} in {file.name}"
            
            # Check data quality
            assert not df['close_price'].isnull().all(), f"All close prices are null in {file.name}"
            assert len(df) > 0, f"Empty dataframe in {file.name}"
            
            print(f"✓ {file.name}: {len(df)} records, {len(df.columns)} columns")

def test_metadata_file():
    """Test that metadata file exists and is valid JSON"""
    metadata_file = Path('data/metadata.json')
    
    assert metadata_file.exists(), "Metadata file does not exist"
    
    import json
    with open(metadata_file, 'r') as f:
        metadata = json.load(f)
    
    assert isinstance(metadata, list), "Metadata should be a list"
    
    if len(metadata) > 0:
        latest = metadata[-1]
        assert 'data_type' in latest, "Missing data_type in metadata"
        assert 'extraction_time' in latest, "Missing extraction_time in metadata"
    
    print(f"Metadata file valid: {len(metadata)} records")

if __name__ == "__main__":
    test_data_files_exist()
    test_csv_structure()
    test_metadata_file()
    print("All data quality tests passed! ✅")
