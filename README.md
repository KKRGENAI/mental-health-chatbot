# 🧠 MindfulBot — AI-Powered Mental Health Support Chatbot

> **Built by [KKRGENAI Innovations](https://kkrgenaiinnovations.com/) — Empowering minds through Generative AI**

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Features](#-features)
3. [How It Works (Architecture)](#-how-it-works-architecture)
4. [Project Structure](#-project-structure)
5. [Output Examples](#-output-examples)
6. [Step-by-Step Setup Guide](#-step-by-step-setup-guide)
7. [Running the Application](#-running-the-application)
8. [Running Tests](#-running-tests)
9. [Ethical Considerations](#-ethical-considerations)
10. [About KKRGENAI](#-about-kkrgenai)

---

## 🌟 Project Overview

**MindfulBot** is an AI-powered chatbot designed to provide empathetic mental health support. It uses Microsoft's **DialoGPT** model (available free via Hugging Face) combined with a carefully designed empathy layer to have supportive, human-like conversations.

### What Problem Does It Solve?
- **1 in 5 people** experience mental health challenges, yet many can't access professional help due to cost, stigma, or availability.
- MindfulBot provides **immediate, 24/7 support** as a first point of contact.
- It is **not a replacement** for professional therapy — it's a supportive companion that also connects users to real resources.

### Tech Stack
| Technology | Purpose |
|-----------|---------|
| **Python** | Core programming language |
| **Flask** | Web server framework |
| **DialoGPT** | AI conversation model (Hugging Face) |
| **SQLite** | Lightweight database for chat storage |
| **HTML/CSS/JS** | Frontend user interface |

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **AI Conversations** | Natural dialogue using DialoGPT medium model |
| 💙 **Empathy Layer** | Emotion detection + empathetic response templates |
| 🆘 **Crisis Detection** | Automatically identifies crisis phrases and shows emergency resources |
| 📚 **Resource Library** | Curated mental health resources by category |
| 🧘 **Breathing Exercises** | Interactive animated box breathing tool |
| 😊 **Mood Tracker** | Quick mood check-in buttons |
| 🔒 **Privacy First** | No personal data stored; anonymous sessions |
| ⭐ **Feedback System** | 5-star rating to improve the chatbot |
| 📱 **Responsive Design** | Works on desktop, tablet, and mobile |

---

## 🏗️ How It Works (Architecture)

```
User Types Message
        │
        ▼
┌─────────────────┐
│  Flask Web App  │  ← app.py handles HTTP requests
│  (app.py)       │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│           Chatbot Engine (chatbot.py)   │
│                                         │
│  Step 1: Crisis Detection               │
│    → Scan for dangerous keywords        │
│    → If found: show emergency resources │
│                                         │
│  Step 2: Emotion Detection              │
│    → Classify: anxiety/depression/etc.  │
│                                         │
│  Step 3: Generate Response              │
│    → Try DialoGPT (if model loaded)     │
│    → Fallback: Rule-based empathy       │
│                                         │
│  Step 4: Enhance with Empathy           │
│    → Add supportive framing             │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│  SQLite Database│  ← database.py saves chat history
│  (chatbot.db)   │
└─────────────────┘
         │
         ▼
┌─────────────────┐
│  Response sent  │  ← JSON → JavaScript → Display in browser
│  back to user   │
└─────────────────┘
```

### Key Design Decision: Empathy Over Raw AI
Raw DialoGPT responses can sometimes be off-topic for mental health conversations. MindfulBot wraps the AI response with:
1. **Emotion detection** → identifies what the user is feeling
2. **Empathy templates** → adds warm, supportive language
3. **Resource suggestions** → offers relevant help

---

## 📁 Project Structure

```
mental-health-chatbot/
│
├── app.py                  ← Main Flask application (START HERE)
├── chatbot.py              ← AI brain: DialoGPT + empathy layer
├── database.py             ← SQLite operations (save/load chats)
├── config.py               ← All settings in one place
├── requirements.txt        ← Package dependencies
│
├── models/
│   └── crisis_detector.py  ← Crisis detection + emotion analysis
│
├── templates/              ← HTML pages
│   ├── base.html           ← Shared header/footer
│   ├── index.html          ← Chat page
│   └── resources.html      ← Mental health resources
│
├── static/
│   ├── css/style.css       ← All styling
│   └── js/chat.js          ← Frontend interactivity
│
├── data/
│   └── resources.json      ← Mental health resource database
│
└── tests/
    └── test_chatbot.py     ← Automated tests
```

---

## 💬 Output Examples

### Example 1: Normal Conversation
```
USER:    "I've been feeling really anxious lately"

BOT:     "It sounds like you're feeling really anxious right now.
          That must be so hard. Can you tell me more about
          what's been going on?"

         [Shows in sidebar: Anxiety resources + breathing exercise]
```

---

### Example 2: Detecting Depression
```
USER:    "I feel so depressed and empty, I have no energy for anything"

BOT:     "I hear how heavy things feel right now. Depression can
          make everything feel impossible. You've done something
          brave by talking about it.

          💙 Thank you for sharing that with me."

         [Sidebar updates with: NAMI resources, self-help tips]
```

---

### Example 3: Stress Conversation
```
USER:    "I'm overwhelmed with work deadlines and I can't cope"

BOT:     "That does sound really stressful. When everything piles up,
          it can feel impossible to know where to start.
          What feels most urgent to you right now?"
```

---

### Example 4: Crisis Detection (MOST IMPORTANT)
```
USER:    "I want to kill myself"

BOT:     "I'm very concerned about what you've shared. Your life
          has value, and help is available RIGHT NOW.

          🆘 PLEASE REACH OUT IMMEDIATELY:
          • Call or text 988 (Suicide & Crisis Lifeline - 24/7)
          • Text HOME to 741741 (Crisis Text Line)
          • Call 911 or go to nearest emergency room

          You are not alone. Are you safe right now?"

         [CRISIS MODAL pops up with phone links]
         [Crisis event logged to database for safety monitoring]
```

---

### Example 5: API Response (JSON)
```json
POST /chat
Body: {"message": "I feel anxious about my exams"}

Response:
{
  "response": "It sounds like exam anxiety is weighing on you.
               That's so common and valid. What subject is giving
               you the most stress right now?",
  "emotion": "anxiety",
  "is_crisis": false,
  "crisis_severity": null,
  "show_resources": true
}
```

---

### Example 6: Database Storage
```sql
-- What gets saved for every conversation:
SELECT * FROM messages WHERE session_id = 'abc123';

-- Result:
-- id | role      | content                          | timestamp
-- 1  | user      | I feel anxious about exams       | 2024-01-15 10:30:00
-- 2  | assistant | It sounds like exam anxiety...   | 2024-01-15 10:30:02
-- 3  | user      | Yes, especially math             | 2024-01-15 10:30:45
-- 4  | assistant | Math exams can feel really...    | 2024-01-15 10:30:47
```

---

## 🚀 Step-by-Step Setup Guide

> **For absolute beginners** — follow each step carefully!

---

### STEP 1: Check Your Python Version

Open your terminal (Command Prompt on Windows, Terminal on Mac/Linux):

```bash
python --version
```

You should see `Python 3.8` or higher. If not, download Python from [python.org](https://python.org).

---

### STEP 2: Download the Project

```bash
# Clone from GitHub
git clone https://github.com/KKRGENAI/mental-health-chatbot.git

# Enter the project folder
cd mental-health-chatbot
```

---

### STEP 3: Create a Virtual Environment

A virtual environment keeps this project's packages separate from your other Python projects.

```bash
# Create the virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

You'll see `(venv)` at the start of your terminal — that means it's working!

---

### STEP 4: Install Required Packages

```bash
pip install -r requirements.txt
```

**What gets installed:**
- `flask` — web server
- `torch` — AI computing framework
- `transformers` — Hugging Face library (loads DialoGPT)

> ⚠️ **Note:** If you don't have a GPU and want a faster install, use:
> ```bash
> pip install torch --index-url https://download.pytorch.org/whl/cpu
> pip install flask transformers sentencepiece accelerate
> ```

---

### STEP 5: (Optional) Configure Settings

Open `config.py` and you can change:

```python
# Change the AI model (small = faster, large = smarter)
MODEL_NAME = 'microsoft/DialoGPT-small'   # Fastest for testing
MODEL_NAME = 'microsoft/DialoGPT-medium'  # Recommended
MODEL_NAME = 'microsoft/DialoGPT-large'   # Best, needs 8GB+ RAM

# Change the port if 5000 is in use
PORT = 5001
```

---

### STEP 6: Run the Application

```bash
python app.py
```

You should see:
```
============================================================
  MindfulBot - AI Mental Health Support Chatbot
  Powered by KKRGENAI Innovations
============================================================

[STARTUP] Step 1/3: Initializing database...
[DATABASE] ✓ Database initialized successfully!

[STARTUP] Step 2/3: Loading AI model...
[CHATBOT] Loading AI model: microsoft/DialoGPT-medium
[CHATBOT] ✓ Model loaded successfully on CPU!

[STARTUP] Step 3/3: Starting web server...
[STARTUP] ✓ Open http://localhost:5000 in your browser
============================================================
```

---

### STEP 7: Open in Browser

Open your web browser and go to:
```
http://localhost:5000
```

You'll see the MindfulBot chat interface! 🎉

---

### STEP 8: Test the Chatbot

Try these test messages:
1. Type: `Hello` → Should get a warm welcome
2. Type: `I've been feeling anxious` → Should detect anxiety + show resources
3. Type: `I'm stressed about exams` → Should respond with stress support
4. Type: `I feel lonely` → Should show loneliness empathy

---

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run a specific test class
python -m pytest tests/test_chatbot.py::TestCrisisDetection -v

# Run tests and see coverage
pip install pytest-cov
python -m pytest tests/ --cov=. --cov-report=term-missing
```

**Expected Test Output:**
```
tests/test_chatbot.py::TestCrisisDetection::test_detects_suicide_keyword PASSED
tests/test_chatbot.py::TestCrisisDetection::test_normal_message_not_crisis PASSED
tests/test_chatbot.py::TestEmotionDetection::test_detects_anxiety PASSED
tests/test_chatbot.py::TestEmotionDetection::test_detects_depression PASSED
tests/test_chatbot.py::TestFlaskApp::test_homepage_returns_200 PASSED
tests/test_chatbot.py::TestFlaskApp::test_chat_returns_response PASSED
tests/test_chatbot.py::TestFlaskApp::test_crisis_message_detected PASSED

====== 14 passed in 8.32s ======
```

---

## 🔒 Ethical Considerations

### Privacy Protection
- **No personal data collected** — sessions are anonymous UUIDs
- **Crisis logs are minimal** — only the keyword that triggered, not the full message
- **Data never leaves your server** — SQLite stores locally

### Mental Health Ethics
- ✅ Always shows **real crisis hotlines** when danger detected
- ✅ Clear **disclaimer** that bot is not a replacement for therapy
- ✅ Empathetic, **non-judgmental** language only
- ✅ Encourages **professional help** for serious issues
- ❌ Never diagnoses conditions
- ❌ Never gives medical advice

### Limitations
- AI responses can occasionally be off-topic
- Crisis detection is keyword-based (may miss subtle crises)
- **Always recommend real human support** for serious situations

---

## 🤝 Contributing

We welcome contributions! Please:
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add: your feature"`
4. Push to branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📞 About KKRGENAI

**KKRGENAI Innovations** is dedicated to making AI accessible and impactful for everyone.

| Platform | Link |
|----------|------|
| 🌐 Website | [kkrgenaiinnovations.com](https://kkrgenaiinnovations.com/) |
| 🐦 Twitter/X | [@kkr_genai_](https://x.com/kkr_genai_) |
| 📘 Facebook | [kkrgenaiinnovations](https://www.facebook.com/kkrgenaiinnovations) |
| 📸 Instagram | [@kkrgenaiinnovations](https://www.instagram.com/kkrgenaiinnovations/) |
| 💼 LinkedIn | [KKR GenAI Innovations](https://www.linkedin.com/company/kkr-genai-innovations/about/) |
| 💬 WhatsApp | [+1 470-861-6312](https://wa.me/14708616312) |
| 📧 Email | [info@kkrgenaiinnovations.com](mailto:info@kkrgenaiinnovations.com) |

---

## ⚠️ Disclaimer

MindfulBot is an educational project for learning AI and mental health technology. It is **not a licensed medical device** and does not replace professional mental health treatment.

**If you or someone you know is in crisis:**
- 🆘 **Call or Text 988** (US Suicide & Crisis Lifeline)
- 💬 **Text HOME to 741741** (Crisis Text Line)
- 🚨 **Call 911** for immediate danger

---

*Built with ❤️ by [KKRGENAI Innovations](https://kkrgenaiinnovations.com/) | Expanding access to mental health support through AI*
