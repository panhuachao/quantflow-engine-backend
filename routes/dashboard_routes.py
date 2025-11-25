from flask import Blueprint, request, jsonify
from app import db
from models.dashboard import Dashboard, DashboardWidget
import uuid
import json

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/', methods=['GET'])
def get_dashboards():
    """Get all dashboards (metadata only)"""
    dashboards = Dashboard.query.all()
    return jsonify([dashboard.to_meta_dict() for dashboard in dashboards])

@dashboard_bp.route('/<dashboard_id>', methods=['GET'])
def get_dashboard(dashboard_id):
    """Get dashboard details with widgets"""
    dashboard = Dashboard.query.get(dashboard_id)
    if not dashboard:
        return jsonify({'error': 'Dashboard not found'}), 404
    return jsonify(dashboard.to_dict())

@dashboard_bp.route('/', methods=['POST'])
def create_dashboard():
    """Create a new dashboard"""
    data = request.get_json()
    
    dashboard = Dashboard(
        id=f'db-{uuid.uuid4().hex[:8]}',
        name=data.get('name', 'New Dashboard'),
        description=data.get('description', 'Custom market view'),
        thumbnail_color=data.get('thumbnailColor', 'bg-slate-800')
    )
    
    db.session.add(dashboard)
    db.session.commit()
    
    return jsonify(dashboard.to_meta_dict()), 201

@dashboard_bp.route('/<dashboard_id>', methods=['PUT'])
def update_dashboard(dashboard_id):
    """Update dashboard metadata"""
    dashboard = Dashboard.query.get(dashboard_id)
    if not dashboard:
        return jsonify({'error': 'Dashboard not found'}), 404
    
    data = request.get_json()
    dashboard.name = data.get('name', dashboard.name)
    dashboard.description = data.get('description', dashboard.description)
    dashboard.thumbnail_color = data.get('thumbnailColor', dashboard.thumbnail_color)
    
    db.session.commit()
    return jsonify(dashboard.to_meta_dict())

@dashboard_bp.route('/<dashboard_id>', methods=['DELETE'])
def delete_dashboard(dashboard_id):
    """Delete a dashboard"""
    dashboard = Dashboard.query.get(dashboard_id)
    if not dashboard:
        return jsonify({'error': 'Dashboard not found'}), 404
    
    db.session.delete(dashboard)
    db.session.commit()
    return jsonify({'message': 'Dashboard deleted'})

@dashboard_bp.route('/<dashboard_id>/widgets', methods=['POST'])
def add_widget(dashboard_id):
    """Add a widget to dashboard"""
    dashboard = Dashboard.query.get(dashboard_id)
    if not dashboard:
        return jsonify({'error': 'Dashboard not found'}), 404
    
    data = request.get_json()
    widget = DashboardWidget(
        id=f'widget-{uuid.uuid4().hex[:8]}',
        dashboard_id=dashboard_id,
        title=data.get('title', 'New Widget'),
        widget_type=data['type'],
        data_source_id=data.get('dataSourceId'),
        script=data.get('script'),
        col_span=data.get('colSpan', 1),
        config=json.dumps(data.get('config', {}))
    )
    
    db.session.add(widget)
    db.session.commit()
    return jsonify(widget.to_dict()), 201

@dashboard_bp.route('/<dashboard_id>/widgets/<widget_id>', methods=['PUT'])
def update_widget(dashboard_id, widget_id):
    """Update widget configuration"""
    widget = DashboardWidget.query.filter_by(id=widget_id, dashboard_id=dashboard_id).first()
    if not widget:
        return jsonify({'error': 'Widget not found'}), 404
    
    data = request.get_json()
    if 'title' in data:
        widget.title = data['title']
    if 'type' in data:
        widget.widget_type = data['type']
    if 'dataSourceId' in data:
        widget.data_source_id = data['dataSourceId']
    if 'script' in data:
        widget.script = data['script']
    if 'colSpan' in data:
        widget.col_span = data['colSpan']
    if 'config' in data:
        widget.config = json.dumps(data['config'])
    
    db.session.commit()
    return jsonify(widget.to_dict())

@dashboard_bp.route('/<dashboard_id>/widgets/<widget_id>', methods=['DELETE'])
def delete_widget(dashboard_id, widget_id):
    """Delete a widget from dashboard"""
    widget = DashboardWidget.query.filter_by(id=widget_id, dashboard_id=dashboard_id).first()
    if not widget:
        return jsonify({'error': 'Widget not found'}), 404
    
    db.session.delete(widget)
    db.session.commit()
    return jsonify({'message': 'Widget deleted'})

@dashboard_bp.route('/<dashboard_id>/widgets/<widget_id>/data', methods=['GET'])
def get_widget_data(dashboard_id, widget_id):
    """Get widget data (placeholder for actual data fetching)"""
    widget = DashboardWidget.query.filter_by(id=widget_id, dashboard_id=dashboard_id).first()
    if not widget:
        return jsonify({'error': 'Widget not found'}), 404
    
    # TODO: Implement actual data fetching based on widget type and data source
    # This would involve executing scripts, querying databases, or calling APIs
    
    # Mock data for demonstration
    if widget.widget_type == 'STAT':
        data = {
            'value': 12345.67,
            'change': 2.34,
            'changePct': 0.019,
            'label': 'Portfolio Value'
        }
    elif widget.widget_type == 'LINE':
        data = {
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May'],
            'datasets': [{
                'label': 'Performance',
                'data': [100, 120, 110, 130, 125],
                'borderColor': '#3b82f6'
            }]
        }
    elif widget.widget_type == 'CANDLE':
        data = {
            'symbol': 'BTC/USDT',
            'data': [
                {'time': '2024-01-01', 'open': 42000, 'high': 42500, 'low': 41800, 'close': 42200},
                {'time': '2024-01-02', 'open': 42200, 'high': 42800, 'low': 42000, 'close': 42600},
                {'time': '2024-01-03', 'open': 42600, 'high': 43000, 'low': 42400, 'close': 42800}
            ]
        }
    else:
        data = {'message': 'No data available for this widget type'}
    
    return jsonify(data)

@dashboard_bp.route('/<dashboard_id>/clone', methods=['POST'])
def clone_dashboard(dashboard_id):
    """Clone a dashboard with all widgets"""
    original = Dashboard.query.get(dashboard_id)
    if not original:
        return jsonify({'error': 'Dashboard not found'}), 404
    
    cloned = Dashboard(
        id=f'db-{uuid.uuid4().hex[:8]}',
        name=f'{original.name} (Copy)',
        description=original.description,
        thumbnail_color=original.thumbnail_color
    )
    
    db.session.add(cloned)
    db.session.flush()  # Get the new dashboard ID
    
    # Clone widgets
    for widget in original.widgets:
        cloned_widget = DashboardWidget(
            id=f'widget-{uuid.uuid4().hex[:8]}',
            dashboard_id=cloned.id,
            title=widget.title,
            widget_type=widget.widget_type,
            data_source_id=widget.data_source_id,
            script=widget.script,
            col_span=widget.col_span,
            config=widget.config
        )
        db.session.add(cloned_widget)
    
    db.session.commit()
    return jsonify(cloned.to_dict()), 201
