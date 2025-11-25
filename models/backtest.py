from app import db
from datetime import datetime
import json

class BacktestReport(db.Model):
    __tablename__ = 'backtest_reports'
    
    id = db.Column(db.String(50), primary_key=True)
    strategy_id = db.Column(db.String(50), db.ForeignKey('strategies.id'), nullable=False)
    strategy_name = db.Column(db.String(200), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    interval = db.Column(db.String(10), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    initial_cash = db.Column(db.Float, nullable=False)
    final_value = db.Column(db.Float)
    return_pct = db.Column(db.Float)
    sharpe_ratio = db.Column(db.Float)
    max_drawdown = db.Column(db.Float)
    trade_count = db.Column(db.Integer)
    win_rate = db.Column(db.Float)
    status = db.Column(db.Enum('pending', 'completed', 'failed'), default='pending')
    report_html = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'strategyId': self.strategy_id,
            'strategyName': self.strategy_name,
            'symbol': self.symbol,
            'interval': self.interval,
            'startDate': self.start_date.strftime('%Y-%m-%d'),
            'endDate': self.end_date.strftime('%Y-%m-%d'),
            'initialCash': self.initial_cash,
            'finalValue': self.final_value,
            'returnPct': self.return_pct,
            'sharpeRatio': self.sharpe_ratio,
            'maxDrawdown': self.max_drawdown,
            'tradeCount': self.trade_count,
            'winRate': self.win_rate,
            'status': self.status,
            'reportHtml': self.report_html,
            'createdAt': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'completedAt': self.completed_at.strftime('%Y-%m-%d %H:%M:%S') if self.completed_at else None
        }
