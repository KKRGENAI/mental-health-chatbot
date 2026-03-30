# ============================================================
# models/crisis_detector.py - Crisis Detection System
# ============================================================
# This module scans messages for signs of crisis (e.g., thoughts
# of self-harm or suicide) and triggers the safety protocol.
#
# HOW IT WORKS:
#   1. Check message text for crisis keywords
#   2. If found → return True + which keyword triggered
#   3. Main app then shows emergency resources
#
# ETHICAL NOTE:
#   This is a keyword-based system - simple but effective for
#   catching obvious crises. Real systems use more sophisticated
#   NLP models. Always ensure human oversight for crisis cases.
# ============================================================

import re
from config import Config


# ============================================================
# Empathetic responses for different emotional states
# These are used when DialoGPT response needs enhancement
# ============================================================

EMPATHY_RESPONSES = {
    'anxiety': [
        "It sounds like you're feeling really anxious right now. That must be so hard. Can you tell me more about what's been going on?",
        "Anxiety can feel overwhelming. You're not alone in this. What's been weighing on your mind lately?",
        "I hear that anxiety is affecting you. Take a slow breath with me. What triggered these feelings today?"
    ],
    'depression': [
        "I'm really sorry you're going through this. Depression can make everything feel so heavy. I'm here to listen.",
        "Thank you for sharing something so personal. What you're feeling is valid. Would you like to talk about what's been happening?",
        "It takes courage to talk about these feelings. I want you to know I'm here with you. What's been the hardest part lately?"
    ],
    'stress': [
        "That sounds incredibly stressful. It's okay to feel overwhelmed sometimes. What's been putting the most pressure on you?",
        "I can hear how stressed you are. Let's slow down together. What's one thing that's feeling really unmanageable right now?",
        "Stress can build up in ways we don't notice until it's too much. I'm glad you're talking about it. What's going on?"
    ],
    'loneliness': [
        "Feeling alone can be one of the most painful experiences. I'm here and I genuinely want to listen. What's making you feel this way?",
        "Loneliness is really hard. You reached out, and that matters. Can you tell me more about what's been happening in your life?",
        "I hear you - feeling disconnected from others is painful. What does your daily life look like lately?"
    ],
    'grief': [
        "I'm so sorry for your loss. Grief doesn't follow rules or a timeline. I'm here to sit with you in this difficult time.",
        "Losing someone or something important is one of the hardest things we go through. Would you like to share about them?",
        "Grief can feel like waves - sometimes calm, sometimes overwhelming. What are you experiencing right now?"
    ],
    'general': [
        "Thank you for sharing that with me. I'm here to listen without judgment. Can you tell me more?",
        "I hear you. Your feelings are valid and important. What would feel most helpful to talk about right now?",
        "I'm glad you reached out. Sometimes just talking can help. What's been on your mind?"
    ]
}

# ============================================================
# Positive closing messages
# ============================================================
CLOSING_MESSAGES = [
    "Remember, seeking help is a sign of strength, not weakness. You're doing the right thing by talking about your feelings.",
    "You don't have to face this alone. I'm here whenever you need to talk.",
    "Small steps forward still count as progress. Be gentle with yourself today.",
    "You matter, and your mental health matters. Thank you for taking this step to talk."
]


def detect_crisis(message: str) -> dict:
    """
    Scans a message for crisis indicators.

    PARAMETERS:
        message (str): The user's message to scan

    RETURNS:
        dict: {
            'is_crisis': True/False,
            'trigger': 'keyword that matched' or None,
            'severity': 'high'/'medium'/None
        }

    EXAMPLE:
        result = detect_crisis("I want to hurt myself")
        # Returns: {'is_crisis': True, 'trigger': 'hurt myself', 'severity': 'high'}

        result = detect_crisis("I feel a bit sad today")
        # Returns: {'is_crisis': False, 'trigger': None, 'severity': None}
    """
    message_lower = message.lower().strip()

    # High severity: direct statements about self-harm/suicide
    high_severity = [
        'suicide', 'kill myself', 'end my life', 'want to die',
        'take my own life', 'suicidal', 'overdose on', 'hurt myself',
        'cut myself', 'hang myself', 'no reason to live'
    ]

    # Medium severity: expressions of hopelessness
    medium_severity = [
        'self harm', 'cant go on', "can't go on", 'hopeless',
        'worthless', 'better off dead', 'wish i was dead',
        'dont want to be here', "don't want to be here",
        'life is not worth', 'nothing to live for'
    ]

    # Check high severity first
    for keyword in high_severity:
        if keyword in message_lower:
            return {
                'is_crisis': True,
                'trigger': keyword,
                'severity': 'high'
            }

    # Check medium severity
    for keyword in medium_severity:
        if keyword in message_lower:
            return {
                'is_crisis': True,
                'trigger': keyword,
                'severity': 'medium'
            }

    # Also check config keywords as fallback
    for keyword in Config.CRISIS_KEYWORDS:
        if keyword.lower() in message_lower:
            return {
                'is_crisis': True,
                'trigger': keyword,
                'severity': 'medium'
            }

    return {'is_crisis': False, 'trigger': None, 'severity': None}


def detect_emotion(message: str) -> str:
    """
    Detects the primary emotion in a message.

    PARAMETERS:
        message (str): User's message

    RETURNS:
        str: Detected emotion category

    EXAMPLE:
        emotion = detect_emotion("I can't stop worrying about everything")
        # Returns: 'anxiety'
    """
    message_lower = message.lower()

    emotion_keywords = {
        'anxiety': ['anxious', 'anxiety', 'worried', 'worrying', 'panic', 'nervous',
                   'scared', 'fear', 'overwhelmed', 'racing thoughts', 'cant breathe',
                   "can't breathe", 'heart racing'],

        'depression': ['depressed', 'depression', 'hopeless', 'empty', 'numb',
                      'no energy', 'tired all the time', 'no motivation', 'sad',
                      'crying', 'cant get up', "can't get up", 'worthless'],

        'stress': ['stressed', 'stress', 'pressure', 'too much', 'overwhelmed',
                  'deadline', 'work', 'school', 'exams', 'job', 'money',
                  'can\'t cope', 'burning out'],

        'loneliness': ['lonely', 'alone', 'isolated', 'no friends', 'no one cares',
                      'nobody', 'no one understands', 'disconnected', 'left out'],

        'grief': ['lost', 'loss', 'died', 'death', 'grieving', 'grief', 'miss them',
                 'passed away', 'mourning', 'heartbroken', 'breakup', 'divorce']
    }

    for emotion, keywords in emotion_keywords.items():
        for keyword in keywords:
            if keyword in message_lower:
                return emotion

    return 'general'


def get_empathy_response(emotion: str) -> str:
    """
    Returns an empathetic response for the detected emotion.

    PARAMETERS:
        emotion (str): Detected emotion from detect_emotion()

    RETURNS:
        str: An empathetic response message

    EXAMPLE:
        response = get_empathy_response('anxiety')
        # Returns one of the anxiety empathy responses
    """
    import random
    responses = EMPATHY_RESPONSES.get(emotion, EMPATHY_RESPONSES['general'])
    return random.choice(responses)


def get_crisis_response(severity: str) -> str:
    """
    Returns appropriate crisis response based on severity.

    PARAMETERS:
        severity (str): 'high' or 'medium'

    RETURNS:
        str: Crisis response message with resources
    """
    if severity == 'high':
        return """I'm very concerned about what you've shared. Your life has value, and help is available RIGHT NOW.

🆘 **PLEASE REACH OUT IMMEDIATELY:**
• **Call or text 988** (Suicide & Crisis Lifeline - available 24/7)
• **Text HOME to 741741** (Crisis Text Line)
• **Call 911** or go to your nearest emergency room
• **International Association for Suicide Prevention:** https://www.iasp.info/resources/Crisis_Centres/

You are not alone. Trained counselors are ready to help you right now.
Are you safe right now? Would you like to talk more?"""
    else:
        return """I hear that you're going through a really difficult time. I want you to know that support is available.

💙 **Free Support Resources:**
• **988 Suicide & Crisis Lifeline** - Call or text 988 (24/7)
• **Crisis Text Line** - Text HOME to 741741
• **NAMI Helpline** - 1-800-950-6264 (Mon-Fri, 10am-10pm ET)

Would you like to talk more about what you're going through?
Remember: Reaching out is a brave and important step."""
