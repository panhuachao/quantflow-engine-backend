import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def get_market_data(symbol, count=50):
    """
    Get market data for a symbol
    TODO: Integrate with actual market data API (Binance, Alpha Vantage, etc.)
    """
    # Mock data for demonstration
    base_price = 42000 if 'BTC' in symbol else 2250 if 'ETH' in symbol else 440
    
    data = []
    current_time = datetime.now()
    
    for i in range(count):
        timestamp = current_time - timedelta(minutes=i)
        price = base_price + np.random.normal(0, base_price * 0.01)
        volume = np.random.randint(1000, 10000)
        
        data.append({
            'time': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'open': price - np.random.normal(0, base_price * 0.005),
            'high': price + abs(np.random.normal(0, base_price * 0.005)),
            'low': price - abs(np.random.normal(0, base_price * 0.005)),
            'close': price,
            'volume': volume
        })
    
    return {
        'symbol': symbol,
        'data': data,
        'current_price': data[0]['close'],
        'change': ((data[0]['close'] - data[-1]['close']) / data[-1]['close']) * 100
    }

def get_historical_data(symbol, interval='1d', start_date=None, end_date=None):
    """
    Get historical market data
    TODO: Integrate with actual historical data API
    """
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    # Mock historical data
    base_price = 42000 if 'BTC' in symbol else 2250 if 'ETH' in symbol else 440
    data = []
    
    current_date = datetime.strptime(start_date, '%Y-%m-%d')
    end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
    
    while current_date <= end_date_obj:
        price = base_price + np.random.normal(0, base_price * 0.02)
        volume = np.random.randint(10000, 100000)
        
        data.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'open': price - np.random.normal(0, base_price * 0.01),
            'high': price + abs(np.random.normal(0, base_price * 0.01)),
            'low': price - abs(np.random.normal(0, base_price * 0.01)),
            'close': price,
            'volume': volume
        })
        
        current_date += timedelta(days=1)
    
    return {
        'symbol': symbol,
        'interval': interval,
        'start_date': start_date,
        'end_date': end_date,
        'data': data
    }

def analyze_market_sentiment(market_summary):
    """
    Analyze market sentiment using AI
    TODO: Integrate with actual AI service (OpenAI, Gemini, etc.)
    """
    # Mock sentiment analysis
    positive_keywords = ['bullish', 'surge', 'gain', 'positive', 'growth', 'recovery']
    negative_keywords = ['bearish', 'drop', 'loss', 'negative', 'decline', 'crash']
    
    summary_lower = market_summary.lower()
    
    positive_count = sum(1 for keyword in positive_keywords if keyword in summary_lower)
    negative_count = sum(1 for keyword in negative_keywords if keyword in summary_lower)
    
    if positive_count > negative_count:
        return 'bullish'
    elif negative_count > positive_count:
        return 'bearish'
    else:
        return 'neutral'

def calculate_technical_indicators(data):
    """
    Calculate technical indicators from price data
    """
    df = pd.DataFrame(data)
    
    # Simple Moving Average
    df['sma_20'] = df['close'].rolling(window=20).mean()
    
    # RSI
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))
    
    # MACD
    exp1 = df['close'].ewm(span=12).mean()
    exp2 = df['close'].ewm(span=26).mean()
    df['macd'] = exp1 - exp2
    df['macd_signal'] = df['macd'].ewm(span=9).mean()
    
    return df.to_dict('records')
