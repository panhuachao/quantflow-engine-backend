from flask import Blueprint, request, jsonify
from app import db
from models.backtest import BacktestReport
from models.strategy import Strategy
import uuid
from datetime import datetime
from services.backtest_service import run_backtest_async

backtest_bp = Blueprint('backtest', __name__)

@backtest_bp.route('/', methods=['GET'])
def get_backtests():
    """Get all backtest reports"""
    backtests = BacktestReport.query.all()
    return jsonify([backtest.to_dict() for backtest in backtests])

@backtest_bp.route('/<backtest_id>', methods=['GET'])
def get_backtest(backtest_id):
    """Get backtest report details"""
    backtest = BacktestReport.query.get(backtest_id)
    if not backtest:
        return jsonify({'error': 'Backtest not found'}), 404
    return jsonify(backtest.to_dict())

@backtest_bp.route('/', methods=['POST'])
def create_backtest():
    """Create and run a new backtest"""
    data = request.get_json()
    
    # Validate strategy exists
    strategy = Strategy.query.get(data['strategyId'])
    if not strategy:
        return jsonify({'error': 'Strategy not found'}), 404
    
    backtest = BacktestReport(
        id=f'bt-{uuid.uuid4().hex[:8]}',
        strategy_id=data['strategyId'],
        strategy_name=strategy.name,
        symbol=data['symbol'],
        interval=data['interval'],
        start_date=datetime.strptime(data['startDate'], '%Y-%m-%d').date(),
        end_date=datetime.strptime(data['endDate'], '%Y-%m-%d').date(),
        initial_cash=data.get('initialCash', 10000),
        status='pending'
    )
    
    db.session.add(backtest)
    db.session.commit()
    
    # Start backtest asynchronously
    try:
        run_backtest_async.delay(backtest.id)
    except Exception as e:
        backtest.status = 'failed'
        db.session.commit()
        return jsonify({'error': f'Failed to start backtest: {str(e)}'}), 500
    
    return jsonify(backtest.to_dict()), 201

@backtest_bp.route('/<backtest_id>', methods=['DELETE'])
def delete_backtest(backtest_id):
    """Delete a backtest report"""
    backtest = BacktestReport.query.get(backtest_id)
    if not backtest:
        return jsonify({'error': 'Backtest not found'}), 404
    
    db.session.delete(backtest)
    db.session.commit()
    return jsonify({'message': 'Backtest deleted'})

@backtest_bp.route('/<backtest_id>/status', methods=['GET'])
def get_backtest_status(backtest_id):
    """Get backtest execution status"""
    backtest = BacktestReport.query.get(backtest_id)
    if not backtest:
        return jsonify({'error': 'Backtest not found'}), 404
    
    return jsonify({
        'id': backtest.id,
        'status': backtest.status,
        'createdAt': backtest.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'completedAt': backtest.completed_at.strftime('%Y-%m-%d %H:%M:%S') if backtest.completed_at else None
    })

@backtest_bp.route('/<backtest_id>/report', methods=['GET'])
def get_backtest_report(backtest_id):
    """Get backtest report HTML"""
    backtest = BacktestReport.query.get(backtest_id)
    if not backtest:
        return jsonify({'error': 'Backtest not found'}), 404
    
    if backtest.status != 'completed':
        return jsonify({'error': 'Backtest not completed yet'}), 400
    
    return jsonify({
        'reportHtml': backtest.report_html,
        'metrics': {
            'finalValue': backtest.final_value,
            'returnPct': backtest.return_pct,
            'sharpeRatio': backtest.sharpe_ratio,
            'maxDrawdown': backtest.max_drawdown,
            'tradeCount': backtest.trade_count,
            'winRate': backtest.win_rate
        }
    })

@backtest_bp.route('/<backtest_id>/cancel', methods=['POST'])
def cancel_backtest(backtest_id):
    """Cancel a running backtest"""
    backtest = BacktestReport.query.get(backtest_id)
    if not backtest:
        return jsonify({'error': 'Backtest not found'}), 404
    
    if backtest.status != 'pending':
        return jsonify({'error': 'Can only cancel pending backtests'}), 400
    
    # TODO: Implement actual cancellation logic
    # This would involve stopping the Celery task
    
    backtest.status = 'failed'
    db.session.commit()
    
    return jsonify({'message': 'Backtest cancelled'})

@backtest_bp.route('/compare', methods=['POST'])
def compare_backtests():
    """Compare multiple backtest results"""
    data = request.get_json()
    backtest_ids = data.get('backtestIds', [])
    
    if len(backtest_ids) < 2:
        return jsonify({'error': 'At least 2 backtests required for comparison'}), 400
    
    backtests = BacktestReport.query.filter(BacktestReport.id.in_(backtest_ids)).all()
    
    if len(backtests) != len(backtest_ids):
        return jsonify({'error': 'Some backtests not found'}), 404
    
    comparison_data = []
    for backtest in backtests:
        comparison_data.append({
            'id': backtest.id,
            'strategyName': backtest.strategy_name,
            'symbol': backtest.symbol,
            'period': f"{backtest.start_date} to {backtest.end_date}",
            'returnPct': backtest.return_pct,
            'sharpeRatio': backtest.sharpe_ratio,
            'maxDrawdown': backtest.max_drawdown,
            'tradeCount': backtest.trade_count,
            'winRate': backtest.win_rate
        })
    
    return jsonify(comparison_data)
