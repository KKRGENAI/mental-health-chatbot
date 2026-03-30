# ============================================================
# chatbot.py - AI Chatbot Engine using DialoGPT
# ============================================================
# This is the BRAIN of the chatbot.
#
# HOW DialoGPT WORKS (Simple Explanation):
#   - DialoGPT is a language model trained on millions of Reddit
#     conversations to generate human-like responses.
#   - We give it the conversation history + new message → it
#     generates an appropriate reply.
#   - We combine DialoGPT with our empathy layer for mental
#     health-appropriate responses.
#
# FLOW:
#   User message → Crisis Check → Emotion Detection →
#   DialoGPT Response → Empathy Enhancement → Final Reply
# ============================================================

import torch
import random
from transformers import AutoModelForCausalLM, AutoTokenizer
from models.crisis_detector import (
    detect_crisis,
    detect_emotion,
    get_empathy_response,
    get_crisis_response,
    CLOSING_MESSAGES
)
from config import Config

# ============================================================
# Global model variables (loaded once, reused for all chats)
# ============================================================
tokenizer = None
model = None
model_loaded = False


def load_model():
    """
    Downloads and loads the DialoGPT model.
    This runs ONCE when the app starts.

    HOW IT WORKS:
    1. AutoTokenizer converts text → numbers the model understands
    2. AutoModelForCausalLM is the actual neural network
    3. We use CPU by default (GPU if available for speed)

    TIME: First run downloads ~350MB. Subsequent runs are instant.
    """
    global tokenizer, model, model_loaded

    print(f"[CHATBOT] Loading AI model: {Config.MODEL_NAME}")
    print("[CHATBOT] Please wait... (first run downloads model files)")

    try:
        # Load the tokenizer - converts words to numbers
        tokenizer = AutoTokenizer.from_pretrained(
            Config.MODEL_NAME,
            padding_side='left'
        )

        # Load the actual AI model
        model = AutoModelForCausalLM.from_pretrained(Config.MODEL_NAME)

        # Use GPU if available (much faster!), otherwise CPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = model.to(device)
        model.eval()  # Set to evaluation mode (not training)

        model_loaded = True
        print(f"[CHATBOT] ✓ Model loaded successfully on {device.upper()}!")
        return True

    except Exception as e:
        print(f"[CHATBOT] ✗ Error loading model: {e}")
        print("[CHATBOT] Falling back to rule-based responses...")
        model_loaded = False
        return False


def generate_dialogpt_response(user_message: str, history: list) -> str:
    """
    Generates a response using DialoGPT.

    PARAMETERS:
        user_message (str): What the user just said
        history (list): Previous messages [{role, content}, ...]

    RETURNS:
        str: AI-generated response

    HOW IT WORKS (Step by Step):
    1. Combine history + new message into one text
    2. Tokenize (convert text → numbers)
    3. Feed to model → get number sequence back
    4. Decode numbers → human-readable text

    EXAMPLE:
        history = [{'role': 'user', 'content': 'Hi'},
                   {'role': 'assistant', 'content': 'Hello!'}]
        response = generate_dialogpt_response("I feel sad", history)
        # Returns: "I'm sorry to hear that. What's been going on?"
    """
    global tokenizer, model

    if not model_loaded:
        return None

    try:
        # Build conversation input by chaining history + new message
        # DialoGPT uses special separator tokens between turns
        input_ids = None

        for turn in history[-Config.MAX_HISTORY_LENGTH:]:
            text = turn['content'] + tokenizer.eos_token
            ids = tokenizer.encode(text, return_tensors='pt')
            if input_ids is None:
                input_ids = ids
            else:
                input_ids = torch.cat([input_ids, ids], dim=-1)

        # Add the current user message
        new_input = tokenizer.encode(
            user_message + tokenizer.eos_token,
            return_tensors='pt'
        )
        if input_ids is not None:
            input_ids = torch.cat([input_ids, new_input], dim=-1)
        else:
            input_ids = new_input

        # Move to same device as model
        device = next(model.parameters()).device
        input_ids = input_ids.to(device)

        # Limit input length to avoid memory issues
        if input_ids.shape[-1] > 1000:
            input_ids = input_ids[:, -1000:]

        # Generate response
        with torch.no_grad():  # Don't calculate gradients (saves memory)
            output = model.generate(
                input_ids,
                max_length=input_ids.shape[-1] + Config.MAX_RESPONSE_LENGTH,
                pad_token_id=tokenizer.eos_token_id,
                do_sample=True,          # Random sampling for variety
                top_k=50,                # Consider top 50 words
                top_p=0.92,              # Nucleus sampling
                temperature=0.8,         # 0=deterministic, 1=creative
                no_repeat_ngram_size=3,  # Avoid repeating phrases
                early_stopping=True
            )

        # Extract only the new generated tokens (not the input)
        response_ids = output[:, input_ids.shape[-1]:]
        response = tokenizer.decode(
            response_ids[0],
            skip_special_tokens=True
        ).strip()

        return response if response else None

    except Exception as e:
        print(f"[CHATBOT] DialoGPT error: {e}")
        return None


def get_fallback_response(emotion: str) -> str:
    """
    Rule-based fallback when AI model isn't available.
    These are carefully crafted, empathetic responses.

    PARAMETERS:
        emotion (str): Detected emotional state

    RETURNS:
        str: A relevant empathetic response
    """
    fallback_responses = {
        'anxiety': [
            "It sounds like anxiety is really affecting you. Many people experience this - you're not alone. Would it help to try a quick breathing exercise? Breathe in for 4 counts, hold for 4, out for 4.",
            "When anxiety feels overwhelming, grounding techniques can help. Can you name 5 things you can see right now? This technique brings you back to the present moment.",
        ],
        'depression': [
            "What you're describing sounds really difficult. Depression can make everything feel impossible. You've done something brave by talking about it.",
            "I hear how heavy things feel right now. Would it help to talk about one small thing that's been bothering you most?",
        ],
        'stress': [
            "That does sound really stressful. When everything piles up, it can feel impossible to know where to start. What feels most urgent to you right now?",
            "Stress at these levels is hard on both mind and body. Have you been able to take any breaks today - even just 5 minutes?",
        ],
        'loneliness': [
            "Feeling lonely can be really painful. I'm genuinely glad you're talking with me. What does your typical day look like right now?",
            "Loneliness is one of the most human feelings there is. You deserve connection and support. Are there any communities or activities you've thought about joining?",
        ],
        'grief': [
            "Grief can feel like it comes in waves - sometimes calm, sometimes crushing. Whatever you're feeling right now is valid. Would you like to share about what you've lost?",
            "I'm so sorry for what you're going through. There's no 'right way' to grieve. I'm here to listen for as long as you need.",
        ],
        'general': [
            "Thank you for sharing that with me. I want you to know I'm here and listening. Can you tell me more about what you're going through?",
            "I hear you, and I want to understand better. What's been weighing on you the most lately?",
            "That sounds really tough. Your feelings are completely valid. Would you like to talk through what's been happening?",
        ]
    }

    responses = fallback_responses.get(emotion, fallback_responses['general'])
    return random.choice(responses)


def enhance_with_empathy(ai_response: str, emotion: str, message_count: int) -> str:
    """
    Adds empathetic elements to AI-generated responses.

    For mental health support, raw DialoGPT responses can sometimes
    feel cold or off-topic. This function checks and enhances them.

    PARAMETERS:
        ai_response (str): DialoGPT's raw response
        emotion (str): Detected emotion
        message_count (int): How many messages in this conversation

    RETURNS:
        str: Enhanced, empathetic response
    """
    if not ai_response or len(ai_response) < 10:
        # Response too short - use empathy response instead
        return get_empathy_response(emotion)

    # Add closing encouragement every 5 messages
    if message_count > 0 and message_count % 5 == 0:
        closing = random.choice(CLOSING_MESSAGES)
        return f"{ai_response}\n\n💙 *{closing}*"

    return ai_response


def chat(user_message: str, session_id: str, history: list, message_count: int) -> dict:
    """
    MAIN CHAT FUNCTION - Processes a user message and returns a response.

    This is what gets called every time a user sends a message.

    PARAMETERS:
        user_message (str): The user's message
        session_id (str): Current conversation session ID
        history (list): Previous messages in this conversation
        message_count (int): How many messages so far

    RETURNS:
        dict: {
            'response': 'The chatbot reply text',
            'is_crisis': True/False,
            'crisis_severity': 'high'/'medium'/None,
            'crisis_trigger': 'keyword'/None,
            'emotion': 'detected emotion',
            'show_resources': True/False
        }

    COMPLETE EXAMPLE:
        >>> history = []
        >>> result = chat("I've been feeling really anxious lately",
        ...               "sess_123", history, 0)
        >>> print(result['response'])
        "It sounds like you're feeling really anxious right now. That must
         be so hard. Can you tell me more about what's been going on?"
        >>> print(result['emotion'])
        "anxiety"
        >>> print(result['is_crisis'])
        False

    FLOW DIAGRAM:
        User Message
            ↓
        Crisis Detection  ─── YES ──→ Show Emergency Resources
            ↓ NO
        Emotion Detection
            ↓
        DialoGPT Response (or fallback)
            ↓
        Empathy Enhancement
            ↓
        Return Final Response
    """
    # ----------------------------------------------------------
    # STEP 1: Crisis Detection (HIGHEST PRIORITY)
    # ----------------------------------------------------------
    crisis_result = detect_crisis(user_message)

    if crisis_result['is_crisis']:
        # Return crisis response immediately - skip normal AI flow
        crisis_response = get_crisis_response(crisis_result['severity'])
        return {
            'response': crisis_response,
            'is_crisis': True,
            'crisis_severity': crisis_result['severity'],
            'crisis_trigger': crisis_result['trigger'],
            'emotion': 'crisis',
            'show_resources': True
        }

    # ----------------------------------------------------------
    # STEP 2: Detect Emotional State
    # ----------------------------------------------------------
    emotion = detect_emotion(user_message)

    # ----------------------------------------------------------
    # STEP 3: Handle greeting / first message
    # ----------------------------------------------------------
    greetings = ['hi', 'hello', 'hey', 'good morning', 'good evening',
                 'good afternoon', 'howdy', 'what\'s up', 'sup']

    if user_message.lower().strip() in greetings or message_count == 0:
        greeting_responses = [
            "Hello! I'm MindfulBot, a supportive AI companion. 💙 I'm here to listen and offer support. How are you feeling today?",
            "Hi there! I'm MindfulBot. I'm here to provide a safe, judgment-free space to talk. What's on your mind today?",
            "Welcome! I'm MindfulBot, and I'm here for you. 💙 How are you doing today? Feel free to share whatever's on your mind.",
        ]
        return {
            'response': random.choice(greeting_responses),
            'is_crisis': False,
            'crisis_severity': None,
            'crisis_trigger': None,
            'emotion': 'general',
            'show_resources': False
        }

    # ----------------------------------------------------------
    # STEP 4: Generate AI Response
    # ----------------------------------------------------------
    ai_response = None

    # Try DialoGPT first
    if model_loaded:
        ai_response = generate_dialogpt_response(user_message, history)

    # If DialoGPT failed or model not loaded, use empathy-based response
    if not ai_response:
        ai_response = get_fallback_response(emotion)

    # ----------------------------------------------------------
    # STEP 5: Enhance with Empathy Layer
    # ----------------------------------------------------------
    final_response = enhance_with_empathy(ai_response, emotion, message_count)

    # ----------------------------------------------------------
    # STEP 6: Decide whether to show resource sidebar
    # ----------------------------------------------------------
    show_resources = emotion in ['depression', 'anxiety', 'grief']

    return {
        'response': final_response,
        'is_crisis': False,
        'crisis_severity': None,
        'crisis_trigger': None,
        'emotion': emotion,
        'show_resources': show_resources
    }
