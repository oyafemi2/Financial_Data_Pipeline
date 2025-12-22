import requests
import pandas as pd
import time
from datetime import datetime, timedelta
import os

class FinancialDataExtractor:
    def __init__(self):
        self.base_urls = {
            'stocks': 'https://www.alphavantage.co/query',
            'crypto': 'https://api.coingecko.com/api/v3',
            'forex': 'https://www.alphavantage.co/query'
        }
    
    def get_stock_data(self, symbol='IBM'):
        """Extract daily stock data from Alpha Vantage"""
        # For demo, we'll use a free API key (you should use environment variables for real projects)
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'apikey': 'demo'  # Using demo key for now
        }
        
        try:
            response = requests.get(self.base_urls['stocks'], params=params)
            data = response.json()
            
            if 'Time Series (Daily)' in data:
                df = pd.DataFrame.from_dict(data['Time Series (Daily)'], orient='index')
                df = df.reset_index().rename(columns={'index': 'date'})
                df['symbol'] = symbol
                df['extracted_at'] = datetime.now()
                return df
            else:
                print(f"Error fetching stock data: {data}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error extracting stock data: {e}")
            return pd.DataFrame()
    
    def get_crypto_data(self, coin_id='bitcoin'):
        """Extract cryptocurrency data from CoinGecko"""
        try:
            url = f"{self.base_urls['crypto']}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': '30',
                'interval': 'daily'
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'prices' in data:
                prices = data['prices']
                df = pd.DataFrame(prices, columns=['timestamp', 'price'])
                df['date'] = pd.to_datetime(df['timestamp'], unit='ms').dt.date
                df['coin_id'] = coin_id
                df['extracted_at'] = datetime.now()
                return df
            else:
                print(f"Error fetching crypto data: {data}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error extracting crypto data: {e}")
            return pd.DataFrame()

if __name__ == "__main__":
    extractor = FinancialDataExtractor()
    
    # Test extraction
    stock_data = extractor.get_stock_data('IBM')
    crypto_data = extractor.get_crypto_data('bitcoin')
    
    print(f"Stock data samples: {len(stock_data)}")
    print(f"Crypto data samples: {len(crypto_data)}")
