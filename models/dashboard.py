from app import db
from datetime import datetime
import json

class Dashboard(db.Model):
    __tablename__ = 'dashboards'
    
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    thumbnail_color = db.Column(db.String(20), default='bg-slate-800')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    widgets = db.relationship('DashboardWidget', backref='dashboard', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'widgetCount': len(self.widgets),
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'thumbnailColor': self.thumbnail_color,
            'widgets': [widget.to_dict() for widget in self.widgets]
        }
    
    def to_meta_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'widgetCount': len(self.widgets),
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'thumbnailColor': self.thumbnail_color
        }

class DashboardWidget(db.Model):
    __tablename__ = 'dashboard_widgets'
    
    id = db.Column(db.String(50), primary_key=True)
    dashboard_id = db.Column(db.String(50), db.ForeignKey('dashboards.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    widget_type = db.Column(db.Enum('STAT', 'LINE', 'BAR', 'PIE', 'CANDLE'), nullable=False)
    data_source_id = db.Column(db.String(50))
    script = db.Column(db.Text)  # SQL or JS script
    col_span = db.Column(db.Integer, default=1)
    config = db.Column(db.Text)  # JSON configuration
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'type': self.widget_type,
            'dataSourceId': self.data_source_id,
            'script': self.script,
            'colSpan': self.col_span,
            'config': json.loads(self.config) if self.config else {}
        }
