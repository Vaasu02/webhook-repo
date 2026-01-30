# GitHub Webhook Receiver (webhook-repo)

A Flask application that receives GitHub webhook events (PUSH, PULL_REQUEST, MERGE), stores them in MongoDB, and displays them in a real-time UI.

## Features

- **Webhook Receiver**: Captures GitHub events (push, pull_request, merge)
- **MongoDB Storage**: Stores events with proper schema
- **Real-time UI**: Polls every 15 seconds for latest events
- **Clean Design**: Modern dark theme with color-coded event cards

## Setup

### Prerequisites

- Python 3.8+
- MongoDB (local or [MongoDB Atlas](https://www.mongodb.com/cloud/atlas))

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/webhook-repo.git
cd webhook-repo
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your MongoDB connection string
```

### 5. Run the Application

```bash
python run.py
```

The app will be available at `http://127.0.0.1:5000`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main UI page |
| `/webhook/receiver` | POST | GitHub webhook endpoint |
| `/api/events` | GET | Retrieve stored events |

## 📡 GitHub Webhook Configuration

1. Go to your **action-repo** on GitHub
2. Navigate to **Settings → Webhooks → Add webhook**
3. Configure:
   - **Payload URL**: `https://your-deployed-url.com/webhook/receiver`
   - **Content type**: `application/json`
   - **Events**: Select "Pushes" and "Pull requests"
4. Click **Add webhook**

## Local Testing with ngrok

For local development, use [ngrok](https://ngrok.com/) to expose your local server:

```bash
# Terminal 1: Run Flask app
python run.py

# Terminal 2: Run ngrok
ngrok http 5000
```

Use the ngrok URL (e.g., `https://abc123.ngrok.io/webhook/receiver`) in GitHub webhook settings.

## MongoDB Schema

| Field | Type | Description |
|-------|------|-------------|
| `request_id` | string | Commit hash or PR number |
| `author` | string | GitHub username |
| `action` | string | PUSH, PULL_REQUEST, or MERGE |
| `from_branch` | string | Source branch |
| `to_branch` | string | Target branch |
| `timestamp` | string | UTC datetime |

## Deployment

### Render.com

1. Create new Web Service on [render.com](https://render.com)
2. Connect your GitHub repository
3. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app`
4. Add environment variable: `MONGODB_URI`

## Project Structure

```
webhook-repo/
├── app/
│   ├── __init__.py         # Flask app factory
│   ├── extensions.py       # MongoDB setup
│   ├── webhook/
│   │   ├── __init__.py
│   │   └── routes.py       # Webhook receiver
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py       # API endpoints
│   ├── templates/
│   │   └── index.html      # UI template
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── main.js     # Polling logic
├── requirements.txt
├── run.py
├── .env.example
└── README.md
```

## Event Display Format

- **PUSH**: `"{author}" pushed to "{branch}" on {timestamp}`
- **PULL_REQUEST**: `"{author}" submitted a pull request from "{from}" to "{to}" on {timestamp}`
- **MERGE**: `"{author}" merged branch "{from}" to "{to}" on {timestamp}`