from app import db
from datetime import datetime
import json

class Strategy(db.Model):
    __tablename__ = 'strategies'
    
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    code = db.Column(db.Text, nullable=False)
    language = db.Column(db.Enum('python'), default='python')
    framework = db.Column(db.Enum('backtrader'), default='backtrader')
    tags = db.Column(db.Text)  # JSON array of tags
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    backtests = db.relationship('BacktestReport', backref='strategy', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'code': self.code,
            'language': self.language,
            'framework': self.framework,
            'updatedAt': self.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'tags': json.loads(self.tags) if self.tags else []
        }
