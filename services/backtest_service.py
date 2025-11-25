import backtrader as bt
import pandas as pd
import numpy as np
from datetime import datetime
import tempfile
import os
import sys
from celery import Celery
from app import db
from models.backtest import BacktestReport

# Initialize Celery for async tasks
celery_app = Celery('backtest_tasks')
celery_app.conf.broker_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
celery_app.conf.result_backend = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

@celery_app.task(bind=True)
def run_backtest_async(self, backtest_id):
    """Run backtest asynchronously using Celery"""
    try:
        backtest = BacktestReport.query.get(backtest_id)
        if not backtest:
            return {'status': 'failed', 'error': 'Backtest not found'}
        
        # Update status to running
        backtest.status = 'running'
        db.session.commit()
        
        # Run the backtest
        result = run_backtest(backtest)
        
        # Update backtest with results
        backtest.status = 'completed'
        backtest.final_value = result['final_value']
        backtest.return_pct = result['return_pct']
        backtest.sharpe_ratio = result['sharpe_ratio']
        backtest.max_drawdown = result['max_drawdown']
        backtest.trade_count = result['trade_count']
        backtest.win_rate = result['win_rate']
        backtest.report_html = generate_report_html(result)
        backtest.completed_at = datetime.now()
        
        db.session.commit()
        
        return {'status': 'completed', 'backtest_id': backtest_id}
    
    except Exception as e:
        # Update status to failed
        backtest.status = 'failed'
        db.session.commit()
        return {'status': 'failed', 'error': str(e)}

def run_backtest(backtest):
    """Run backtest using backtrader"""
    try:
        # Create cerebro instance
        cerebro = bt.Cerebro()
        
        # Add strategy
        strategy_code = compile_strategy_code(backtest.strategy_code)
        cerebro.addstrategy(strategy_code)
        
        # Add data
        data = get_market_data_for_backtest(
            backtest.symbol,
            backtest.start_date,
            backtest.end_date,
            backtest.interval
        )
        cerebro.adddata(data)
        
        # Set broker parameters
        cerebro.broker.setcash(backtest.initial_cash)
        cerebro.broker.setcommission(commission=0.001)  # 0.1% commission
        
        # Add analyzers
        cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
        
        # Run backtest
        results = cerebro.run()
        strat = results[0]
        
        # Extract results
        final_value = cerebro.broker.getvalue()
        initial_cash = backtest.initial_cash
        return_pct = (final_value - initial_cash) / initial_cash * 100
        
        # Get analyzer results
        sharpe_ratio = strat.analyzers.sharpe.get_analysis().get('sharperatio', 0)
        max_drawdown = strat.analyzers.drawdown.get_analysis().get('max', {}).get('drawdown', 0)
        
        trade_analysis = strat.analyzers.trades.get_analysis()
        total_trades = trade_analysis.get('total', {}).get('total', 0)
        winning_trades = trade_analysis.get('won', {}).get('total', 0)
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'final_value': final_value,
            'return_pct': return_pct,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'trade_count': total_trades,
            'win_rate': win_rate,
            'equity_curve': get_equity_curve(strat)
        }
    
    except Exception as e:
        raise Exception(f"Backtest execution failed: {str(e)}")

def compile_strategy_code(strategy_code):
    """Compile strategy code into executable class"""
    try:
        # Create a temporary module to execute the strategy code
        exec_globals = {'bt': bt}
        exec(strategy_code, exec_globals)
        
        # Find the strategy class (assuming it's the first class defined)
        for name, obj in exec_globals.items():
            if isinstance(obj, type) and issubclass(obj, bt.Strategy) and obj != bt.Strategy:
                return obj
        
        raise Exception("No valid strategy class found in the code")
    
    except Exception as e:
        raise Exception(f"Strategy compilation failed: {str(e)}")

def get_market_data_for_backtest(symbol, start_date, end_date, interval):
    """Get market data for backtesting"""
    # TODO: Integrate with actual market data source
    # For now, generate mock data
    
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    base_price = 42000 if 'BTC' in symbol else 2250 if 'ETH' in symbol else 440
    
    data = []
    for date in dates:
        price = base_price + np.random.normal(0, base_price * 0.02)
        data.append({
            'datetime': date,
            'open': price - np.random.normal(0, base_price * 0.01),
            'high': price + abs(np.random.normal(0, base_price * 0.01)),
            'low': price - abs(np.random.normal(0, base_price * 0.01)),
            'close': price,
            'volume': np.random.randint(10000, 100000),
            'openinterest': 0
        })
    
    df = pd.DataFrame(data)
    df.set_index('datetime', inplace=True)
    
    return bt.feeds.PandasData(dataname=df)

def get_equity_curve(strategy):
    """Extract equity curve from strategy"""
    # This would extract the portfolio value over time
    # For now, return mock data
    return [10000, 10500, 10200, 10800, 11500, 11200, 11800]

def generate_report_html(results):
    """Generate HTML report for backtest results"""
    return f"""
    <html>
    <head>
        <title>Backtest Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .metric {{ margin: 10px 0; }}
            .positive {{ color: green; }}
            .negative {{ color: red; }}
        </style>
    </head>
    <body>
        <h1>Backtest Results</h1>
        <div class="metric">
            <strong>Final Portfolio Value:</strong> ${results['final_value']:,.2f}
        </div>
        <div class="metric">
            <strong>Return:</strong> 
            <span class="{ 'positive' if results['return_pct'] > 0 else 'negative' }">
                {results['return_pct']:.2f}%
            </span>
        </div>
        <div class="metric">
            <strong>Sharpe Ratio:</strong> {results['sharpe_ratio']:.2f}
        </div>
        <div class="metric">
            <strong>Max Drawdown:</strong> {results['max_drawdown']:.2f}%
        </div>
        <div class="metric">
            <strong>Total Trades:</strong> {results['trade_count']}
        </div>
        <div class="metric">
            <strong>Win Rate:</strong> {results['win_rate']:.2f}%
        </div>
    </body>
    </html>
    """
