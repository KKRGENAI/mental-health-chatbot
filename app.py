# ============================================================
# app.py - Main Flask Web Application
# ============================================================
# Flask is a lightweight Python web framework that lets us
# create a web server with just a few lines of code.
#
# WHAT THIS FILE DOES:
#   - Creates the web server
#   - Defines URL routes (which URL shows which page)
#   - Handles chat messages from the frontend
#   - Connects the chatbot to the database
#
# HOW TO RUN:
#   python app.py
#   Then open: http://localhost:5000
# ============================================================

import uuid
import json
import os
from flask import (
    Flask, render_template, request, jsonify,
    session, redirect, url_for
)
from config import Config
from database import (
    init_database, create_session, save_message,
    get_chat_history, log_crisis, save_feedback, get_statistics
)
from chatbot import load_model, chat

# ============================================================
# Initialize Flask App
# ============================================================
app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# ============================================================
# Load mental health resources from JSON file
# ============================================================
RESOURCES_PATH = os.path.join(os.path.dirname(__file__), 'data', 'resources.json')
with open(RESOURCES_PATH, 'r') as f:
    RESOURCES_DATA = json.load(f)


# ============================================================
# ROUTES - Each function handles a specific URL
# ============================================================

@app.route('/')
def index():
    """
    HOME PAGE - Main chat interface

    URL: http://localhost:5000/
    METHOD: GET

    HOW IT WORKS:
    1. If user doesn't have a session, create one
    2. Generate unique session ID (like a conversation ID)
    3. Render the chat page
    """
    # Create a new session if user doesn't have one
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session['message_count'] = 0
        create_session(session['session_id'])

    return render_template('index.html', config=Config)


@app.route('/chat', methods=['POST'])
def chat_endpoint():
    """
    CHAT API ENDPOINT - Processes chat messages

    URL: http://localhost:5000/chat
    METHOD: POST
    INPUT (JSON): {"message": "I feel anxious today"}
    OUTPUT (JSON): {"response": "...", "emotion": "...", ...}

    This is called by the JavaScript in the browser every time
    the user sends a message.

    EXAMPLE API CALL (using fetch in JavaScript):
        fetch('/chat', {
            method: 'POST',
            body: JSON.stringify({message: "Hello"}),
            headers: {'Content-Type': 'application/json'}
        })
        .then(res => res.json())
        .then(data => console.log(data.response))
    """
    # Get the user's message from the request
    data = request.get_json()

    if not data or 'message' not in data:
        return jsonify({'error': 'No message provided'}), 400

    user_message = data['message'].strip()

    if not user_message:
        return jsonify({'error': 'Empty message'}), 400

    if len(user_message) > 1000:
        return jsonify({'error': 'Message too long (max 1000 characters)'}), 400

    # Ensure session exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session['message_count'] = 0
        create_session(session['session_id'])

    session_id = session['session_id']
    message_count = session.get('message_count', 0)

    # Get conversation history from database
    history = get_chat_history(session_id, limit=Config.MAX_HISTORY_LENGTH * 2)

    # Save user message to database
    save_message(session_id, 'user', user_message)

    # Get chatbot response
    result = chat(user_message, session_id, history, message_count)

    # Save bot response to database
    save_message(session_id, 'assistant', result['response'])

    # Log crisis if detected (privacy-safe)
    if result['is_crisis'] and result['crisis_trigger']:
        log_crisis(session_id, result['crisis_trigger'])

    # Update message count
    session['message_count'] = message_count + 1

    # Return response to frontend
    return jsonify({
        'response': result['response'],
        'emotion': result['emotion'],
        'is_crisis': result['is_crisis'],
        'crisis_severity': result['crisis_severity'],
        'show_resources': result['show_resources']
    })


@app.route('/resources')
def resources():
    """
    RESOURCES PAGE - Mental health resources and information

    URL: http://localhost:5000/resources
    METHOD: GET
    """
    return render_template(
        'resources.html',
        resources=RESOURCES_DATA,
        config=Config
    )


@app.route('/new-chat', methods=['POST'])
def new_chat():
    """
    START NEW CONVERSATION - Clears current session

    URL: http://localhost:5000/new-chat
    METHOD: POST
    """
    # Create fresh session
    session['session_id'] = str(uuid.uuid4())
    session['message_count'] = 0
    create_session(session['session_id'])

    return jsonify({'status': 'ok', 'message': 'New conversation started'})


@app.route('/feedback', methods=['POST'])
def submit_feedback():
    """
    SUBMIT FEEDBACK - Rate the chatbot helpfulness

    URL: http://localhost:5000/feedback
    METHOD: POST
    INPUT (JSON): {"rating": 4, "comment": "Very helpful!"}
    """
    data = request.get_json()
    if not data or 'rating' not in data:
        return jsonify({'error': 'Rating required'}), 400

    rating = int(data.get('rating', 3))
    comment = data.get('comment', '')

    if not 1 <= rating <= 5:
        return jsonify({'error': 'Rating must be 1-5'}), 400

    session_id = session.get('session_id', 'anonymous')
    save_feedback(session_id, rating, comment)

    return jsonify({'status': 'ok', 'message': 'Thank you for your feedback!'})


@app.route('/api/stats')
def get_stats():
    """
    USAGE STATISTICS - Anonymized usage data (admin use)

    URL: http://localhost:5000/api/stats
    METHOD: GET
    OUTPUT (JSON): {"total_sessions": 42, "total_messages": 318, ...}
    """
    stats = get_statistics()
    return jsonify(stats)


@app.route('/health')
def health_check():
    """
    HEALTH CHECK - Verify the server is running

    URL: http://localhost:5000/health
    METHOD: GET
    """
    return jsonify({'status': 'healthy', 'service': 'MindfulBot by KKRGENAI'})


# ============================================================
# Error Handlers
# ============================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('index.html', config=Config), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error. Please try again.'}), 500


# ============================================================
# APPLICATION STARTUP
# ============================================================

if __name__ == '__main__':
    print("=" * 60)
    print("  MindfulBot - AI Mental Health Support Chatbot")
    print("  Powered by KKRGENAI Innovations")
    print("  Website: https://kkrgenaiinnovations.com/")
    print("=" * 60)

    # Step 1: Initialize database
    print("\n[STARTUP] Step 1/3: Initializing database...")
    init_database()

    # Step 2: Load AI model
    print("\n[STARTUP] Step 2/3: Loading AI model...")
    load_model()

    # Step 3: Start web server
    print(f"\n[STARTUP] Step 3/3: Starting web server...")
    print(f"[STARTUP] ✓ Open http://localhost:{Config.PORT} in your browser")
    print("=" * 60)

    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
