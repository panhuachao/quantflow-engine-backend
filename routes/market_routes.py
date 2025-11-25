from flask import Blueprint, request, jsonify
from services.market_service import get_market_data, get_historical_data, analyze_market_sentiment
import json

market_bp = Blueprint('market', __name__)

@market_bp.route('/data/<symbol>', methods=['GET'])
def get_symbol_data(symbol):
    """Get market data for a symbol"""
    count = request.args.get('count', 50, type=int)
    
    try:
        data = get_market_data(symbol, count)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': f'Failed to fetch market data: {str(e)}'}), 500

@market_bp.route('/historical/<symbol>', methods=['GET'])
def get_historical_symbol_data(symbol):
    """Get historical market data for a symbol"""
    interval = request.args.get('interval', '1d')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    try:
        data = get_historical_data(symbol, interval, start_date, end_date)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': f'Failed to fetch historical data: {str(e)}'}), 500

@market_bp.route('/sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze market sentiment using AI"""
    data = request.get_json()
    market_summary = data.get('summary', '')
    
    if not market_summary:
        return jsonify({'error': 'Market summary is required'}), 400
    
    try:
        sentiment = analyze_market_sentiment(market_summary)
        return jsonify({
            'sentiment': sentiment,
            'summary': market_summary
        })
    except Exception as e:
        return jsonify({'error': f'Failed to analyze sentiment: {str(e)}'}), 500

@market_bp.route('/symbols', methods=['GET'])
def get_available_symbols():
    """Get list of available trading symbols"""
    symbols = [
        {'symbol': 'BTC/USDT', 'name': 'Bitcoin', 'type': 'crypto'},
        {'symbol': 'ETH/USDT', 'name': 'Ethereum', 'type': 'crypto'},
        {'symbol': 'SPY', 'name': 'S&P 500 ETF', 'type': 'stock'},
        {'symbol': 'AAPL', 'name': 'Apple Inc.', 'type': 'stock'},
        {'symbol': 'EUR/USD', 'name': 'Euro/US Dollar', 'type': 'forex'},
        {'symbol': 'XAU/USD', 'name': 'Gold', 'type': 'commodity'}
    ]
    
    return jsonify(symbols)

@market_bp.route('/watchlist', methods=['GET'])
def get_watchlist():
    """Get user's market watchlist"""
    # TODO: Implement user-specific watchlist from database
    watchlist = [
        {'symbol': 'BTC/USDT', 'price': 42000, 'change': 2.5},
        {'symbol': 'ETH/USDT', 'price': 2250, 'change': -1.2},
        {'symbol': 'SPY', 'price': 440, 'change': 0.8}
    ]
    
    return jsonify(watchlist)

@market_bp.route('/news', methods=['GET'])
def get_market_news():
    """Get market news and analysis"""
    # TODO: Implement actual news API integration
    news = [
        {
            'title': 'Bitcoin Surges Past $42,000',
            'summary': 'BTC reaches new yearly high amid institutional adoption',
            'source': 'Crypto News',
            'timestamp': '2024-01-15T10:30:00Z',
            'sentiment': 'positive'
        },
        {
            'title': 'Fed Rate Decision Expected',
            'summary': 'Markets await Federal Reserve interest rate announcement',
            'source': 'Financial Times',
            'timestamp': '2024-01-15T09:15:00Z',
            'sentiment': 'neutral'
        }
    ]
    
    return jsonify(news)

@market_bp.route('/indicators/<symbol>', methods=['GET'])
def get_technical_indicators(symbol):
    """Get technical indicators for a symbol"""
    # TODO: Implement actual technical analysis
    indicators = {
        'symbol': symbol,
        'indicators': {
            'rsi': 65.2,
            'macd': 12.5,
            'bollinger_bands': {
                'upper': 42500,
                'middle': 42000,
                'lower': 41500
            },
            'volume': 25000000,
            'volatility': 0.023
        },
        'signals': {
            'trend': 'bullish',
            'strength': 'medium',
            'recommendation': 'hold'
        }
    }
    
    return jsonify(indicators)
