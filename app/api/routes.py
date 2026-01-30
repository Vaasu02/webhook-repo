from flask import Blueprint, jsonify, render_template
from app.extensions import mongo

api = Blueprint('API', __name__)


@api.route('/')
def index():
    """Serve the main UI page."""
    return render_template('index.html')


@api.route('/api/events', methods=['GET'])
def get_events():
    """
    Retrieve recent webhook events from MongoDB.
    Returns events sorted by timestamp (newest first).
    Limited to 50 events for performance.
    """
    try:
        collection = mongo.db.events
        
        # Get events sorted by timestamp descending, limit to 50
        events = list(collection.find({}, {'_id': 0}).sort('timestamp', -1).limit(50))
        
        return jsonify(events), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
