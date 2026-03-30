// ============================================================
// chat.js - Frontend JavaScript for MindfulBot
// ============================================================
// This file handles all the interactive behavior in the browser:
//   - Sending messages when user clicks Send
//   - Displaying bot responses
//   - Running the breathing exercise animation
//   - Showing/hiding the crisis modal
//   - Updating the resource sidebar
//
// HOW JAVASCRIPT TALKS TO THE SERVER:
//   We use the Fetch API to send POST requests to /chat
//   and display the JSON response in the chat window.
//   This happens without refreshing the page (AJAX)!
// ============================================================

// ============================================================
// CONSTANTS - Configuration values
// ============================================================
const CHAT_URL = '/chat';
const NEW_CHAT_URL = '/new-chat';
const FEEDBACK_URL = '/feedback';
const MAX_CHARS = 1000;

// ============================================================
// Resources data (matches what's in resources.json)
// Shown in the right sidebar based on detected emotion
// ============================================================
const EMOTION_RESOURCES = {
    anxiety: {
        title: '😰 Managing Anxiety',
        tips: [
            'Try box breathing: 4 counts in, hold 4, out 4, hold 4',
            'Ground yourself: Name 5 things you can see',
            'Limit caffeine which can worsen anxiety'
        ],
        links: [
            { name: 'Anxiety & Depression Association', url: 'https://adaa.org/' },
            { name: 'Calm App - Meditation', url: 'https://www.calm.com/' }
        ]
    },
    depression: {
        title: '💙 Coping with Depression',
        tips: [
            'Set one small, achievable goal for today',
            'Try to get outside for 15 minutes of sunlight',
            'Connect with one person you trust today'
        ],
        links: [
            { name: 'NAMI Mental Health Resources', url: 'https://www.nami.org/' },
            { name: 'MoodGym - CBT Program', url: 'https://moodgym.com.au/' }
        ]
    },
    stress: {
        title: '🧘 Stress Relief',
        tips: [
            'Work for 25 min, then take a 5-min break (Pomodoro)',
            'Write down your worries to clear your mind',
            'Take 3 deep belly breaths right now'
        ],
        links: [
            { name: 'Headspace - Meditation', url: 'https://www.headspace.com/' },
            { name: 'Stress Management Guide', url: 'https://www.mindtools.com/' }
        ]
    },
    loneliness: {
        title: '💕 Building Connection',
        tips: [
            'Reach out to one person today - even a text counts',
            'Join an online community around your interests',
            'Volunteering connects you with others and builds purpose'
        ],
        links: [
            { name: 'BetterHelp - Online Therapy', url: 'https://www.betterhelp.com/' },
            { name: 'Find a Support Group', url: 'https://www.nami.org/Support-Education/Support-Groups' }
        ]
    },
    grief: {
        title: '🕊️ Processing Grief',
        tips: [
            'Grief has no timeline - be gentle with yourself',
            'Share memories of your loved one with others',
            'Consider joining a grief support group'
        ],
        links: [
            { name: 'GriefShare Support Groups', url: 'https://www.griefshare.org/' },
            { name: 'What\'s Your Grief', url: 'https://whatsyourgrief.com/' }
        ]
    }
};


// ============================================================
// INITIALIZATION - Runs when page loads
// ============================================================
document.addEventListener('DOMContentLoaded', function() {
    setupInput();
    setupStarRating();
    setupMoodButtons();
    scrollToBottom();
});


// ============================================================
// INPUT SETUP
// ============================================================
function setupInput() {
    const input = document.getElementById('messageInput');
    const charCount = document.getElementById('charCount');

    // Auto-resize textarea as user types
    input.addEventListener('input', function() {
        charCount.textContent = `${this.value.length}/${MAX_CHARS}`;

        // Change color when approaching limit
        charCount.style.color = this.value.length > 900 ? '#E74C3C' : '#7F8C8D';

        // Auto-resize
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });

    // Send on Enter (but allow Shift+Enter for new line)
    input.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault(); // Prevent newline
            sendMessage();
        }
    });
}


// ============================================================
// SEND MESSAGE
// The main function that sends user messages to the server
// ============================================================
async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();

    // Don't send empty messages
    if (!message) return;

    // Clear input and reset size
    input.value = '';
    input.style.height = 'auto';
    document.getElementById('charCount').textContent = '0/1000';

    // Display user's message in chat
    appendMessage('user', message);

    // Show typing indicator (tells user the bot is "thinking")
    showTypingIndicator();

    // Disable send button to prevent double-sending
    const sendBtn = document.getElementById('sendBtn');
    sendBtn.disabled = true;

    try {
        // -------------------------------------------------------
        // SEND MESSAGE TO SERVER (using Fetch API)
        //
        // fetch() sends an HTTP request to the server.
        // We use POST method with JSON body.
        //
        // WHAT HAPPENS NEXT:
        // 1. Server receives message at /chat endpoint
        // 2. Chatbot processes it
        // 3. Server returns JSON response
        // 4. We display the response in the chat
        // -------------------------------------------------------
        const response = await fetch(CHAT_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });

        // Check if server responded OK (status 200)
        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        // Parse the JSON response
        const data = await response.json();

        // Hide typing indicator
        hideTypingIndicator();

        // Display bot's response
        const messageClass = data.is_crisis ? 'crisis-message' : '';
        appendMessage('bot', data.response, messageClass);

        // Handle crisis situation
        if (data.is_crisis) {
            showCrisisModal();
        }

        // Update resource sidebar based on emotion
        if (data.show_resources && data.emotion && EMOTION_RESOURCES[data.emotion]) {
            updateResourceSidebar(data.emotion);
        }

        // Scroll to show new message
        scrollToBottom();

    } catch (error) {
        hideTypingIndicator();
        console.error('Chat error:', error);
        appendMessage('bot', 'I apologize - I had trouble responding. Please try again. If you\'re in crisis, please call 988.');
    } finally {
        // Re-enable send button
        sendBtn.disabled = false;
        input.focus(); // Return focus to input
    }
}


// ============================================================
// SEND SUGGESTION (when user clicks a suggestion button)
// ============================================================
function sendSuggestion(button) {
    const message = button.textContent;
    document.getElementById('messageInput').value = message;
    sendMessage();
}


// ============================================================
// APPEND MESSAGE TO CHAT
// Creates a new message bubble and adds it to the chat
// ============================================================
function appendMessage(sender, text, extraClass = '') {
    const chatMessages = document.getElementById('chatMessages');

    // Create message container
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${sender === 'user' ? 'user-message' : 'bot-message'} ${extraClass}`;

    // Get current time
    const time = new Date().toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });

    // Convert markdown-style formatting to HTML
    const formattedText = formatMessage(text);

    // Build message HTML
    msgDiv.innerHTML = `
        <div class="message-avatar">${sender === 'user' ? '👤' : '🧠'}</div>
        <div class="message-content">
            <div class="message-bubble">${formattedText}</div>
            <div class="message-time">${time}</div>
        </div>
    `;

    // Add to chat
    chatMessages.appendChild(msgDiv);
    scrollToBottom();
}


// ============================================================
// FORMAT MESSAGE
// Converts simple markdown to HTML for better display
// ============================================================
function formatMessage(text) {
    // Escape HTML to prevent XSS attacks
    const escaped = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

    return escaped
        // **bold** → <strong>
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        // *italic* → <em>
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        // Newlines → paragraph breaks
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>')
        // Bullet points: • item → styled list
        .replace(/^• (.+)$/gm, '<li style="margin-left:16px;list-style:disc">$1</li>')
        // Emojis followed by bold: 🆘 **text:**
        .replace(/([\u{1F300}-\u{1FFFF}])/gu, '$1')
        // Wrap in paragraph tags
        .replace(/^(?!<)/, '<p>')
        .replace(/(?<!>)$/, '</p>');
}


// ============================================================
// TYPING INDICATOR
// Shows animated dots while bot is generating response
// ============================================================
function showTypingIndicator() {
    document.getElementById('typingIndicator').style.display = 'flex';
    scrollToBottom();
}

function hideTypingIndicator() {
    document.getElementById('typingIndicator').style.display = 'none';
}


// ============================================================
// SCROLL TO BOTTOM
// Keeps newest messages visible
// ============================================================
function scrollToBottom() {
    const chat = document.getElementById('chatMessages');
    setTimeout(() => {
        chat.scrollTop = chat.scrollHeight;
    }, 50);
}


// ============================================================
// CRISIS MODAL
// ============================================================
function showCrisisModal() {
    document.getElementById('crisisModal').style.display = 'flex';
}

function closeCrisisModal() {
    document.getElementById('crisisModal').style.display = 'none';
}

// Close modal if clicking outside of it
document.addEventListener('click', function(e) {
    const modal = document.getElementById('crisisModal');
    if (e.target === modal) {
        closeCrisisModal();
    }
});


// ============================================================
// NEW CHAT BUTTON
// ============================================================
document.getElementById('newChatBtn').addEventListener('click', async function() {
    if (!confirm('Start a new conversation? Current chat will be cleared from view.')) {
        return;
    }

    try {
        await fetch(NEW_CHAT_URL, { method: 'POST' });

        // Clear messages from view (keep welcome message)
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = `
            <div class="message bot-message welcome-message">
                <div class="message-avatar">🧠</div>
                <div class="message-content">
                    <div class="message-bubble">
                        <p>Hello again! I'm <strong>MindfulBot</strong>. 💙 How are you feeling right now?</p>
                    </div>
                    <div class="message-suggestions">
                        <button class="suggestion-btn" onclick="sendSuggestion(this)">I've been feeling anxious lately</button>
                        <button class="suggestion-btn" onclick="sendSuggestion(this)">I'm struggling with sleep</button>
                        <button class="suggestion-btn" onclick="sendSuggestion(this)">I just need someone to talk to</button>
                    </div>
                </div>
            </div>
        `;
    } catch (error) {
        console.error('Error starting new chat:', error);
    }
});


// ============================================================
// UPDATE RESOURCE SIDEBAR
// Shows relevant resources based on detected emotion
// ============================================================
function updateResourceSidebar(emotion) {
    const container = document.getElementById('dynamicResources');
    const resources = EMOTION_RESOURCES[emotion];

    if (!resources) return;

    let html = `
        <div class="dynamic-resource-card" style="border-left: 3px solid var(--primary)">
            <h4>${resources.title}</h4>
            <ul style="padding-left: 12px; margin: 8px 0;">
    `;

    resources.tips.forEach(tip => {
        html += `<li style="font-size:0.8rem; margin-bottom:4px; color:#7F8C8D">• ${tip}</li>`;
    });

    html += `</ul>`;

    resources.links.forEach(link => {
        html += `<a href="${link.url}" target="_blank" rel="noopener">
                    📚 ${link.name} <i class="fas fa-external-link-alt" style="font-size:0.65rem"></i>
                 </a>`;
    });

    html += `</div>`;
    container.innerHTML = html;
}


// ============================================================
// BREATHING EXERCISE
// Animated box breathing exercise (4-4-4-4 pattern)
// ============================================================
let breathingActive = false;
let breathingTimer = null;
const breathingSteps = [
    { text: 'Breathe In...', class: 'inhale', duration: 4000 },
    { text: 'Hold...', class: 'hold', duration: 4000 },
    { text: 'Breathe Out...', class: 'exhale', duration: 4000 },
    { text: 'Hold...', class: 'hold', duration: 4000 }
];
let breathingStep = 0;

function toggleBreathing() {
    if (breathingActive) {
        // Stop
        breathingActive = false;
        clearTimeout(breathingTimer);
        document.getElementById('breathBtn').textContent = 'Begin Exercise';
        document.getElementById('breathText').textContent = 'Start';
        const circle = document.getElementById('breathingCircle');
        circle.className = 'breathing-circle';
        breathingStep = 0;
    } else {
        // Start
        breathingActive = true;
        document.getElementById('breathBtn').textContent = 'Stop Exercise';
        runBreathingStep();
    }
}

function runBreathingStep() {
    if (!breathingActive) return;

    const step = breathingSteps[breathingStep % breathingSteps.length];
    const circle = document.getElementById('breathingCircle');
    const text = document.getElementById('breathText');

    // Update display
    circle.className = `breathing-circle ${step.class}`;
    text.textContent = step.text;

    // Schedule next step
    breathingTimer = setTimeout(() => {
        breathingStep++;
        runBreathingStep();
    }, step.duration);
}


// ============================================================
// STAR RATING (Feedback)
// ============================================================
function setupStarRating() {
    const stars = document.querySelectorAll('.star');

    stars.forEach((star, index) => {
        star.addEventListener('click', async function() {
            const rating = parseInt(this.dataset.rating);

            // Visual feedback - highlight selected stars
            stars.forEach((s, i) => {
                s.classList.toggle('active', i <= index);
            });

            // Send rating to server
            try {
                await fetch(FEEDBACK_URL, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ rating: rating })
                });

                document.getElementById('feedbackMsg').style.display = 'block';
                setTimeout(() => {
                    document.getElementById('feedbackMsg').style.display = 'none';
                }, 3000);
            } catch (error) {
                console.error('Feedback error:', error);
            }
        });

        // Hover effect
        star.addEventListener('mouseenter', function() {
            const rating = parseInt(this.dataset.rating);
            stars.forEach((s, i) => {
                s.style.filter = i < rating ? 'grayscale(0)' : 'grayscale(1)';
            });
        });

        star.addEventListener('mouseleave', function() {
            stars.forEach(s => {
                s.style.filter = s.classList.contains('active') ? 'grayscale(0)' : 'grayscale(1)';
            });
        });
    });
}


// ============================================================
// MOOD BUTTONS
// ============================================================
function setupMoodButtons() {
    document.querySelectorAll('.mood-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            // Deselect all
            document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('selected'));

            // Select clicked
            this.classList.add('selected');

            const mood = this.dataset.mood;
            const moodMessages = {
                great: "That's wonderful to hear! What's been making you feel great today?",
                okay: "Okay is okay! Sometimes that's enough. What's on your mind?",
                sad: "I'm sorry you're feeling sad. Would you like to talk about it?",
                anxious: "Anxiety can be so overwhelming. I'm here to listen. What's worrying you?",
                angry: "It's valid to feel angry. I'm here without judgment. What happened?"
            };

            if (moodMessages[mood]) {
                // Pre-fill the input with a starting message
                const input = document.getElementById('messageInput');
                const moodEmojis = {great:'😊', okay:'😐', sad:'😢', anxious:'😰', angry:'😠'};
                input.value = `I'm feeling ${mood} ${moodEmojis[mood]} today.`;
                input.focus();
            }
        });
    });
}
