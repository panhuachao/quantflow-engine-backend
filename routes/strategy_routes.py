from flask import Blueprint, request, jsonify
from app import db
from models.strategy import Strategy
import uuid
import json
from services.gemini_service import generate_strategy_code

strategy_bp = Blueprint('strategy', __name__)

@strategy_bp.route('/', methods=['GET'])
def get_strategies():
    """Get all strategies"""
    strategies = Strategy.query.all()
    return jsonify([strategy.to_dict() for strategy in strategies])

@strategy_bp.route('/<strategy_id>', methods=['GET'])
def get_strategy(strategy_id):
    """Get strategy details"""
    strategy = Strategy.query.get(strategy_id)
    if not strategy:
        return jsonify({'error': 'Strategy not found'}), 404
    return jsonify(strategy.to_dict())

@strategy_bp.route('/', methods=['POST'])
def create_strategy():
    """Create a new strategy"""
    data = request.get_json()
    
    strategy = Strategy(
        id=f'strat-{uuid.uuid4().hex[:8]}',
        name=data.get('name', 'New Strategy'),
        description=data.get('description', ''),
        code=data.get('code', '# Write your strategy code here'),
        tags=json.dumps(data.get('tags', []))
    )
    
    db.session.add(strategy)
    db.session.commit()
    
    return jsonify(strategy.to_dict()), 201

@strategy_bp.route('/<strategy_id>', methods=['PUT'])
def update_strategy(strategy_id):
    """Update strategy"""
    strategy = Strategy.query.get(strategy_id)
    if not strategy:
        return jsonify({'error': 'Strategy not found'}), 404
    
    data = request.get_json()
    strategy.name = data.get('name', strategy.name)
    strategy.description = data.get('description', strategy.description)
    strategy.code = data.get('code', strategy.code)
    strategy.tags = json.dumps(data.get('tags', json.loads(strategy.tags) if strategy.tags else []))
    
    db.session.commit()
    return jsonify(strategy.to_dict())

@strategy_bp.route('/<strategy_id>', methods=['DELETE'])
def delete_strategy(strategy_id):
    """Delete a strategy"""
    strategy = Strategy.query.get(strategy_id)
    if not strategy:
        return jsonify({'error': 'Strategy not found'}), 404
    
    db.session.delete(strategy)
    db.session.commit()
    return jsonify({'message': 'Strategy deleted'})

@strategy_bp.route('/generate', methods=['POST'])
def generate_strategy():
    """Generate strategy code using AI"""
    data = request.get_json()
    description = data.get('description', '')
    
    if not description:
        return jsonify({'error': 'Strategy description is required'}), 400
    
    try:
        generated_code = generate_strategy_code(description)
        return jsonify({
            'code': generated_code,
            'description': description
        })
    except Exception as e:
        return jsonify({'error': f'Failed to generate strategy: {str(e)}'}), 500

@strategy_bp.route('/<strategy_id>/validate', methods=['POST'])
def validate_strategy(strategy_id):
    """Validate strategy code syntax"""
    strategy = Strategy.query.get(strategy_id)
    if not strategy:
        return jsonify({'error': 'Strategy not found'}), 404
    
    # TODO: Implement actual code validation
    # This would involve checking Python syntax and backtrader compatibility
    
    return jsonify({
        'valid': True,
        'warnings': [],
        'errors': []
    })

@strategy_bp.route('/<strategy_id>/clone', methods=['POST'])
def clone_strategy(strategy_id):
    """Clone a strategy"""
    original = Strategy.query.get(strategy_id)
    if not original:
        return jsonify({'error': 'Strategy not found'}), 404
    
    cloned = Strategy(
        id=f'strat-{uuid.uuid4().hex[:8]}',
        name=f'{original.name} (Copy)',
        description=original.description,
        code=original.code,
        language=original.language,
        framework=original.framework,
        tags=original.tags
    )
    
    db.session.add(cloned)
    db.session.commit()
    
    return jsonify(cloned.to_dict()), 201
