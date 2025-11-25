from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Import models
from models.workflow import Workflow, WorkflowNode, WorkflowConnection
from models.strategy import Strategy
from models.backtest import BacktestReport
from models.dashboard import Dashboard, DashboardWidget

# Import routes
from routes.workflow_routes import workflow_bp
from routes.strategy_routes import strategy_bp
from routes.backtest_routes import backtest_bp
from routes.dashboard_routes import dashboard_bp
from routes.market_routes import market_bp

# Register blueprints
app.register_blueprint(workflow_bp, url_prefix='/api/workflows')
app.register_blueprint(strategy_bp, url_prefix='/api/strategies')
app.register_blueprint(backtest_bp, url_prefix='/api/backtests')
app.register_blueprint(dashboard_bp, url_prefix='/api/dashboards')
app.register_blueprint(market_bp, url_prefix='/api/market')

@app.route('/')
def hello():
    return {'message': 'QuantFlow AI Backend API', 'version': '1.0.0'}

@app.route('/api/health')
def health_check():
    return {'status': 'healthy', 'database': 'connected'}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
