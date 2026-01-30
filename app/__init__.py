from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from app.webhook.routes import webhook
from app.api.routes import api
from app.extensions import init_extensions

# Load environment variables
load_dotenv()


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__, 
                static_folder='static',
                template_folder='templates')
    
    # Enable CORS for API access
    CORS(app)
    
    # Initialize extensions (MongoDB)
    init_extensions(app)
    
    # Register blueprints
    app.register_blueprint(webhook)
    app.register_blueprint(api)
    
    return app
