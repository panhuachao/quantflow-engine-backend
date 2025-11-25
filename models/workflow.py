from app import db
from datetime import datetime
import json

class Workflow(db.Model):
    __tablename__ = 'workflows'
    
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.Enum('active', 'draft', 'archived'), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    nodes = db.relationship('WorkflowNode', backref='workflow', cascade='all, delete-orphan')
    connections = db.relationship('WorkflowConnection', backref='workflow', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'nodesCount': len(self.nodes),
            'nodes': [node.to_dict() for node in self.nodes],
            'connections': [conn.to_dict() for conn in self.connections]
        }
    
    def to_meta_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'nodesCount': len(self.nodes)
        }

class WorkflowNode(db.Model):
    __tablename__ = 'workflow_nodes'
    
    id = db.Column(db.String(50), primary_key=True)
    workflow_id = db.Column(db.String(50), db.ForeignKey('workflows.id'), nullable=False)
    node_type = db.Column(db.Enum(
        'SOURCE', 'DATA_COLLECT', 'TRANSFORM', 'SCRIPT', 'STRATEGY', 
        'FILTER', 'EXECUTION', 'STORAGE', 'TIMER', 'DATABASE_QUERY', 'HTTP_REQUEST'
    ), nullable=False)
    label = db.Column(db.String(200), nullable=False)
    x = db.Column(db.Float, default=0)
    y = db.Column(db.Float, default=0)
    config = db.Column(db.Text)  # JSON configuration
    status = db.Column(db.Enum('idle', 'running', 'error', 'success'), default='idle')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.node_type,
            'label': self.label,
            'x': self.x,
            'y': self.y,
            'config': json.loads(self.config) if self.config else {},
            'status': self.status
        }

class WorkflowConnection(db.Model):
    __tablename__ = 'workflow_connections'
    
    id = db.Column(db.String(50), primary_key=True)
    workflow_id = db.Column(db.String(50), db.ForeignKey('workflows.id'), nullable=False)
    source_id = db.Column(db.String(50), nullable=False)
    target_id = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'sourceId': self.source_id,
            'targetId': self.target_id
        }
