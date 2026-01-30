from flask import Blueprint, request, jsonify
from datetime import datetime
from app.extensions import mongo

webhook = Blueprint('Webhook', __name__, url_prefix='/webhook')


def parse_push_event(payload):
    """Parse GitHub push event payload and extract required fields."""
    # Extract commit hash (use head_commit or first commit)
    head_commit = payload.get('head_commit', {})
    commits = payload.get('commits', [])
    
    if head_commit:
        request_id = head_commit.get('id', '')[:7]  # Short hash
        timestamp = head_commit.get('timestamp', '')
    elif commits:
        request_id = commits[0].get('id', '')[:7]
        timestamp = commits[0].get('timestamp', '')
    else:
        request_id = payload.get('after', '')[:7]
        timestamp = datetime.utcnow().isoformat() + 'Z'
    
    # Extract author (from pusher or commit author)
    pusher = payload.get('pusher', {})
    author = pusher.get('name', 'Unknown')
    
    # Extract branch from ref (remove 'refs/heads/' prefix)
    ref = payload.get('ref', '')
    branch = ref.replace('refs/heads/', '') if ref.startswith('refs/heads/') else ref
    
    return {
        'request_id': request_id,
        'author': author,
        'action': 'PUSH',
        'from_branch': branch,  # For push, from and to are the same
        'to_branch': branch,
        'timestamp': timestamp
    }


def parse_pull_request_event(payload):
    """Parse GitHub pull request event payload and extract required fields."""
    action = payload.get('action', '')
    pr = payload.get('pull_request', {})
    
    # Determine if this is a MERGE or PULL_REQUEST
    if action == 'closed' and pr.get('merged', False):
        # This is a MERGE event
        merged_by = pr.get('merged_by', {})
        author = merged_by.get('login', 'Unknown')
        timestamp = pr.get('merged_at', datetime.utcnow().isoformat() + 'Z')
        event_action = 'MERGE'
        request_id = str(pr.get('number', ''))
    elif action == 'opened':
        # This is a new PULL_REQUEST
        user = pr.get('user', {})
        author = user.get('login', 'Unknown')
        timestamp = pr.get('created_at', datetime.utcnow().isoformat() + 'Z')
        event_action = 'PULL_REQUEST'
        request_id = str(pr.get('number', ''))
    else:
        # Ignore other PR actions (edited, assigned, etc.)
        return None
    
    # Extract branches
    head = pr.get('head', {})
    base = pr.get('base', {})
    from_branch = head.get('ref', '')
    to_branch = base.get('ref', '')
    
    return {
        'request_id': request_id,
        'author': author,
        'action': event_action,
        'from_branch': from_branch,
        'to_branch': to_branch,
        'timestamp': timestamp
    }


@webhook.route('/receiver', methods=['POST'])
def receiver():
    """
    Receive GitHub webhook events and store them in MongoDB.
    
    Handles:
    - push: When code is pushed to the repository
    - pull_request: When a PR is opened or merged
    """
    try:
        payload = request.get_json()
        
        if not payload:
            return jsonify({'error': 'No payload received'}), 400
        
        # Get the event type from GitHub headers
        event_type = request.headers.get('X-GitHub-Event', '')
        
        # Parse based on event type
        if event_type == 'push':
            event_data = parse_push_event(payload)
        elif event_type == 'pull_request':
            event_data = parse_pull_request_event(payload)
            if event_data is None:
                # Ignore non-relevant PR actions
                return jsonify({'message': 'Event ignored'}), 200
        elif event_type == 'ping':
            # GitHub sends a ping event when webhook is first configured
            return jsonify({'message': 'Pong! Webhook configured successfully'}), 200
        else:
            return jsonify({'message': f'Event type {event_type} not handled'}), 200
        
        # Store in MongoDB
        collection = mongo.db.events
        result = collection.insert_one(event_data)
        
        return jsonify({
            'message': 'Event received and stored',
            'id': str(result.inserted_id),
            'action': event_data['action']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
