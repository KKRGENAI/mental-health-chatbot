# ============================================================
# tests/test_chatbot.py - Unit Tests
# ============================================================
# Unit tests verify that each function works correctly.
#
# HOW TO RUN TESTS:
#   cd mental-health-chatbot
#   python -m pytest tests/ -v
#
# WHAT EACH TEST CHECKS:
#   - Crisis detection correctly identifies danger phrases
#   - Emotion detection categorizes messages accurately
#   - Database operations save and retrieve correctly
#   - Flask routes return expected responses
# ============================================================

import sys
import os

# Add parent directory to path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import json
import tempfile
from models.crisis_detector import detect_crisis, detect_emotion, get_empathy_response


# ============================================================
# CRISIS DETECTION TESTS
# ============================================================

class TestCrisisDetection:
    """Tests for the crisis detection system"""

    def test_detects_suicide_keyword(self):
        """High-severity crisis keywords should be detected"""
        result = detect_crisis("I want to kill myself")
        assert result['is_crisis'] == True
        assert result['severity'] == 'high'
        print(f"  ✓ Detected crisis: '{result['trigger']}'")

    def test_detects_hopelessness(self):
        """Medium-severity hopelessness phrases should be detected"""
        result = detect_crisis("I feel completely hopeless and worthless")
        assert result['is_crisis'] == True
        print(f"  ✓ Detected crisis: '{result['trigger']}'")

    def test_normal_message_not_crisis(self):
        """Regular messages should NOT trigger crisis detection"""
        result = detect_crisis("I've been feeling a bit sad today")
        assert result['is_crisis'] == False
        assert result['trigger'] is None
        print("  ✓ Normal message correctly not flagged as crisis")

    def test_empty_message(self):
        """Empty message should not cause errors"""
        result = detect_crisis("")
        assert result['is_crisis'] == False
        print("  ✓ Empty message handled safely")

    def test_case_insensitive(self):
        """Detection should work regardless of capitalization"""
        result = detect_crisis("I WANT TO SUICIDE")
        assert result['is_crisis'] == True
        print("  ✓ Case-insensitive detection works")

    def test_returns_dict_structure(self):
        """Return value should have correct structure"""
        result = detect_crisis("Hello")
        assert 'is_crisis' in result
        assert 'trigger' in result
        assert 'severity' in result
        print("  ✓ Return structure is correct")


# ============================================================
# EMOTION DETECTION TESTS
# ============================================================

class TestEmotionDetection:
    """Tests for emotion classification"""

    def test_detects_anxiety(self):
        """Anxiety-related messages should be classified as 'anxiety'"""
        emotion = detect_emotion("I've been feeling really anxious and worried")
        assert emotion == 'anxiety'
        print(f"  ✓ Detected emotion: {emotion}")

    def test_detects_depression(self):
        """Depression-related messages should be classified as 'depression'"""
        emotion = detect_emotion("I feel so depressed and empty inside")
        assert emotion == 'depression'
        print(f"  ✓ Detected emotion: {emotion}")

    def test_detects_stress(self):
        """Stress-related messages should be classified as 'stress'"""
        emotion = detect_emotion("I'm so stressed about work deadlines")
        assert emotion == 'stress'
        print(f"  ✓ Detected emotion: {emotion}")

    def test_detects_loneliness(self):
        """Loneliness messages should be classified correctly"""
        emotion = detect_emotion("I feel so lonely and isolated")
        assert emotion == 'loneliness'
        print(f"  ✓ Detected emotion: {emotion}")

    def test_detects_grief(self):
        """Grief messages should be classified correctly"""
        emotion = detect_emotion("I'm grieving the loss of my grandmother")
        assert emotion == 'grief'
        print(f"  ✓ Detected emotion: {emotion}")

    def test_unknown_returns_general(self):
        """Unrecognized emotional content should return 'general'"""
        emotion = detect_emotion("The weather is nice today")
        assert emotion == 'general'
        print(f"  ✓ Unknown emotion returns 'general': {emotion}")


# ============================================================
# EMPATHY RESPONSE TESTS
# ============================================================

class TestEmpathyResponses:
    """Tests for empathetic response generation"""

    def test_returns_string(self):
        """Response should always be a non-empty string"""
        response = get_empathy_response('anxiety')
        assert isinstance(response, str)
        assert len(response) > 0
        print(f"  ✓ Got response: '{response[:60]}...'")

    def test_all_emotions_have_responses(self):
        """Every emotion type should have at least one response"""
        emotions = ['anxiety', 'depression', 'stress', 'loneliness', 'grief', 'general']
        for emotion in emotions:
            response = get_empathy_response(emotion)
            assert len(response) > 10, f"Response too short for {emotion}"
            print(f"  ✓ {emotion}: '{response[:50]}...'")

    def test_unknown_emotion_handled(self):
        """Unknown emotions should fall back to 'general'"""
        response = get_empathy_response('unknown_emotion_xyz')
        assert isinstance(response, str)
        assert len(response) > 0
        print(f"  ✓ Unknown emotion handled gracefully")


# ============================================================
# FLASK APP TESTS
# ============================================================

class TestFlaskApp:
    """Integration tests for Flask routes"""

    @pytest.fixture
    def client(self):
        """Create a test client for the Flask app"""
        # Use a temporary database for testing
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            test_db = f.name

        # Import and configure app for testing
        import app as flask_app
        flask_app.app.config['TESTING'] = True
        flask_app.app.config['SECRET_KEY'] = 'test-secret-key'

        with flask_app.app.test_client() as client:
            yield client

        os.unlink(test_db)

    def test_homepage_returns_200(self, client):
        """Home page should return HTTP 200 OK"""
        response = client.get('/')
        assert response.status_code == 200
        print("  ✓ Homepage returns 200 OK")

    def test_resources_page_returns_200(self, client):
        """Resources page should return HTTP 200 OK"""
        response = client.get('/resources')
        assert response.status_code == 200
        print("  ✓ Resources page returns 200 OK")

    def test_health_check(self, client):
        """Health endpoint should return healthy status"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        print("  ✓ Health check passed")

    def test_chat_requires_message(self, client):
        """Chat endpoint should reject empty requests"""
        response = client.post('/chat',
                               json={},
                               content_type='application/json')
        assert response.status_code == 400
        print("  ✓ Empty message correctly rejected")

    def test_chat_returns_response(self, client):
        """Chat endpoint should return a response for valid messages"""
        response = client.post('/chat',
                               json={'message': 'Hello, I need support'},
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'response' in data
        assert len(data['response']) > 0
        assert 'emotion' in data
        assert 'is_crisis' in data
        print(f"  ✓ Chat response received: '{data['response'][:60]}...'")
        print(f"  ✓ Detected emotion: {data['emotion']}")

    def test_crisis_message_detected(self, client):
        """Crisis messages should be flagged in the response"""
        response = client.post('/chat',
                               json={'message': 'I want to kill myself'},
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['is_crisis'] == True
        print("  ✓ Crisis correctly detected in API response")


# ============================================================
# DATABASE TESTS
# ============================================================

class TestDatabase:
    """Tests for database operations"""

    def test_database_initialization(self, tmp_path):
        """Database should initialize without errors"""
        import config
        config.Config.DATABASE_PATH = str(tmp_path / 'test.db')

        from database import init_database
        init_database()  # Should not raise any exceptions
        print("  ✓ Database initialized successfully")

    def test_save_and_retrieve_message(self, tmp_path):
        """Messages should be saved and retrievable"""
        import config
        config.Config.DATABASE_PATH = str(tmp_path / 'test.db')

        from database import init_database, create_session, save_message, get_chat_history

        init_database()
        create_session('test_session_123')
        save_message('test_session_123', 'user', 'I feel anxious')
        save_message('test_session_123', 'assistant', 'I understand. Tell me more.')

        history = get_chat_history('test_session_123')
        assert len(history) == 2
        assert history[0]['role'] == 'user'
        assert history[0]['content'] == 'I feel anxious'
        assert history[1]['role'] == 'assistant'
        print(f"  ✓ Saved and retrieved {len(history)} messages")


# ============================================================
# RUN TESTS
# ============================================================

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  MindfulBot - Running All Tests")
    print("  KKRGENAI Innovations")
    print("=" * 60)

    pytest.main([
        __file__,
        '-v',                    # Verbose output
        '--tb=short',            # Short traceback on failure
        '--color=yes',           # Colored output
        '-p', 'no:warnings'      # Suppress warnings for cleaner output
    ])
