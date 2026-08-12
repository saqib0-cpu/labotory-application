import os
import sys

# IDE Support: Ensure local directory is in search path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import json
import threading
import random
import pickle
from datetime import datetime
try:
    from PyQt5.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
        QTextEdit, QLineEdit, QScrollArea, QFrame, QSizePolicy, QMessageBox,
        QGraphicsDropShadowEffect, QApplication, QMainWindow, QSplitter,
        QListWidget, QGroupBox, QFormLayout, QComboBox, QSpinBox, QDoubleSpinBox,
        QDateEdit, QDialog, QProgressBar, QStackedWidget
    )
except ImportError:
    from typing import Any
    QWidget = QVBoxLayout = QHBoxLayout = QLabel = QPushButton = Any
    QTextEdit = QLineEdit = QScrollArea = QFrame = QSizePolicy = QMessageBox = Any
    QGraphicsDropShadowEffect = QApplication = QMainWindow = QSplitter = Any
    QListWidget = QGroupBox = QFormLayout = QComboBox = QSpinBox = QDoubleSpinBox = Any
    QDateEdit = QDialog = QProgressBar = QStackedWidget = Any

from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve, QRect, QPoint, QUrl
from PyQt5.QtGui import QFont, QColor, QPixmap, QPainter, QPainterPath, QLinearGradient, QBrush, QPen, QRadialGradient, QIcon
from PyQt5.QtMultimedia import QSound

try:
    import pyttsx3
    HAS_TTS = True
except ImportError:
    HAS_TTS = False

# Modern gradient colors
COLORS = {
    'primary': '#6C63FF',
    'secondary': '#4CAF50',
    'accent': '#FF6B6B',
    'dark': '#2C3E50',
    'light': '#ECF0F1',
    'gradient_start': '#667eea',
    'gradient_end': '#764ba2',
    'message_user': '#667eea',
    'message_bot': '#2D3748'
}

class AnimatedButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(150)
        
    def enterEvent(self, event):
        self.animation.stop()
        self.animation.setEndValue(QRect(self.x() - 2, self.y() - 2, self.width() + 4, self.height() + 4))
        self.animation.start()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        self.animation.stop()
        self.animation.setEndValue(QRect(self.x() + 2, self.y() + 2, self.width() - 4, self.height() - 4))
        self.animation.start()
        super().leaveEvent(event)

class GradientWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.gradient_start = COLORS['gradient_start']
        self.gradient_end = COLORS['gradient_end']
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(self.gradient_start))
        gradient.setColorAt(1, QColor(self.gradient_end))
        painter.fillRect(self.rect(), gradient)

class ModernChatBubble(QFrame):
    def __init__(self, text, is_user=False, timestamp=None):
        super().__init__()
        self.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
            }
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(12)
        
        # Avatar
        avatar = QLabel()
        avatar.setFixedSize(45, 45)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setFont(QFont("Segoe UI", 18))
        
        # Message container
        msg_container = QFrame()
        msg_container.setObjectName("msg_container")
        
        # Message text
        msg_label = QLabel(text)
        msg_label.setWordWrap(True)
        msg_label.setFont(QFont("Segoe UI", 11))
        msg_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        
        # Timestamp
        if timestamp is None:
            timestamp = datetime.now().strftime("%I:%M %p")
        time_label = QLabel(timestamp)
        time_label.setFont(QFont("Segoe UI", 8))
        time_label.setStyleSheet("color: #9CA3AF; padding-top: 5px;")
        
        msg_layout = QVBoxLayout(msg_container)
        msg_layout.setContentsMargins(15, 10, 15, 10)
        msg_layout.setSpacing(5)
        msg_layout.addWidget(msg_label)
        msg_layout.addWidget(time_label)
        
        if is_user:
            avatar.setText("👤")
            avatar.setStyleSheet("""
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #667eea,stop:1 #764ba2);
                color: white;
                border-radius: 22px;
            """)
            msg_container.setStyleSheet("""
                QFrame#msg_container {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #667eea,stop:1 #764ba2);
                    border-radius: 20px;
                    border-top-right-radius: 5px;
                }
                QLabel {
                    color: white;
                }
            """)
            layout.addStretch()
            layout.addWidget(msg_container)
            layout.addWidget(avatar)
        else:
            avatar.setText("🤖")
            avatar.setStyleSheet("""
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #4CAF50,stop:1 #45a049);
                color: white;
                border-radius: 22px;
            """)
            msg_container.setStyleSheet("""
                QFrame#msg_container {
                    background: #2D3748;
                    border-radius: 20px;
                    border-top-left-radius: 5px;
                }
                QLabel {
                    color: #E5E5E5;
                }
            """)
            layout.addWidget(avatar)
            layout.addWidget(msg_container)
            layout.addStretch()
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 50))
        self.setGraphicsEffect(shadow)

class TypingIndicator(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(50)
        self.dots = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_dots)
        self.timer.start(500)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw bubble
        painter.setBrush(QColor(45, 55, 72))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, 80, 40, 20, 20)
        
        # Draw dots
        dot_positions = [20, 35, 50]
        for i, pos in enumerate(dot_positions):
            alpha = 255 if i <= self.dots % 3 else 100
            painter.setBrush(QColor(102, 126, 234, alpha))
            painter.drawEllipse(pos, 15, 8, 8)
            
    def update_dots(self):
        self.dots += 1
        self.update()

class MLIntentClassifier:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.load_models()
        
    def load_models(self):
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.svm import LinearSVC
            
            if os.path.exists("intent_model.pkl") and os.path.exists("intent_vectorizer.pkl"):
                with open("intent_model.pkl", "rb") as f:
                    self.model = pickle.load(f)
                with open("intent_vectorizer.pkl", "rb") as f:
                    self.vectorizer = pickle.load(f)
                return True
            return False
        except Exception as e:
            print(f"Error loading models: {e}")
            return False
            
    def predict_intent(self, text):
        if self.model and self.vectorizer:
            try:
                X = self.vectorizer.transform([text])
                intent = self.model.predict(X)[0]
                confidence = self.model.decision_function(X)[0].max()
                return intent, confidence
            except Exception as e:
                print(f"Prediction error: {e}")
                return None, 0
        return None, 0

class PersonalAIAssistant:
    def __init__(self):
        self.user_name = "Friend"
        self.conversation_history = []
        self.ml_classifier = MLIntentClassifier()
        
        # Context-based responses for lab system
        self.lab_context = {
            "patient": "To add a patient, click on 'Patients' button, then 'Add New Patient'. Fill in the details and save.",
            "test": "You can add tests by going to 'Tests' section, clicking 'Add New Test', and entering test parameters.",
            "receipt": "Generate receipts by going to 'Receipts' and clicking 'Generate Receipt'. Select patient and tests.",
            "backup": "Create backups in the 'Backup' section. Click 'Create Backup' to save your data.",
            "invoice": "Invoices are automatically generated with receipts. You can find them in the receipts section.",
            "refund": "To process a refund, go to Receipts, find the transaction, and click 'Refund'."
        }
        
    def get_response(self, user_input):
        input_lower = user_input.lower()
        
        # Check ML intent first
        intent, confidence = self.ml_classifier.predict_intent(user_input)
        
        if intent and confidence > 0.3:
            # Map ML intent to lab context responses
            intent_map = {
                'refund': 'refund',
                'cancel_order': 'refund',
                'payment_issue': 'invoice',
                'shipping_delivery': 'receipt',
                'invoice': 'invoice',
                'customer_support': 'help'
            }
            
            mapped_key = intent_map.get(intent.lower(), None)
            if mapped_key and mapped_key in self.lab_context:
                return f"🔍 **Based on your query about {intent}:**\n\n{self.lab_context[mapped_key]}\n\nWould you like me to guide you through this process?"
        
        # Personal conversation handling
        if any(word in input_lower for word in ["hi", "hello", "hey", "greetings"]):
            return self._greet_user()
        elif any(word in input_lower for word in ["how are you", "how do you do"]):
            return self._how_are_you()
        elif any(word in input_lower for word in ["your name", "who are you"]):
            return self._introduce_self()
        elif any(word in input_lower for word in ["thank", "thanks"]):
            return self._thank_response()
        elif "help" in input_lower:
            return self._offer_help()
        elif "guide me" in input_lower:
            return self._handle_guide(user_input)
        elif "joke" in input_lower:
            return self._tell_joke()
        elif "quote" in input_lower:
            return self._give_quote()
        elif "fact" in input_lower:
            return self._share_fact()
        elif "my name" in input_lower:
            return self._remember_name(user_input)
        else:
            return self._general_response(user_input)
    
    def _greet_user(self):
        greetings = [
            f"✨ Hey {self.user_name}! So glad to see you! What can I do for you today?",
            f"🌟 Hello {self.user_name}! Ready to make some progress? I'm here to help!",
            f"💫 Welcome back {self.user_name}! How can I assist you today?"
        ]
        return random.choice(greetings)
    
    def _how_are_you(self):
        responses = [
            "I'm absolutely fantastic! 🚀 Thanks for asking! Ready to help you achieve your goals!",
            "Better than ever! 💪 The energy is high and I'm ready to assist! How about you?",
            "Living my best digital life! 🌟 What's on your mind today?"
        ]
        return random.choice(responses)
    
    def _introduce_self(self):
        return """🤖 **I'm Nova AI - Your Intelligent Assistant!**

I combine advanced machine learning with natural conversation to help you:
• 🎯 Navigate the lab system with guided tours
• 💬 Chat naturally about anything
• 📊 Analyze your queries using ML
• 🔍 Provide instant solutions
• ✨ Make your work faster and smarter

How can I assist you today?"""
    
    def _thank_response(self):
        responses = [
            "You're most welcome! 😊 Always happy to help a valued user!",
            "My pleasure! 🙌 Let me know if you need anything else!",
            "Anytime! 🌟 That's what I'm here for!"
        ]
        return random.choice(responses)
    
    def _offer_help(self):
        return """🎯 **How Can I Help You Today?**

I can assist you with:
• 📝 Adding Patients- Quick guided tour
• 🧪 Managing Tests - Step-by-step guidance  
• 💰 Creating Receipts** - Automated process
• 💾 Data Backup** - Safe and secure
• ❓ Questions** - Ask me anything!

Just tell me what you need, like "guide me to add a patient" or "help with receipts"!"""
    
    def _handle_guide(self, user_input):
        if "patient" in user_input:
            return "🎯 **Guided Tour: Adding a Patient**\n\nI'll show you exactly where to click. Look for the glowing highlight on your screen!\n\nStep 1: Click the 'Patients' button\nStep 2: Click 'Add New Patient'\nStep 3: Fill in patient details\n\nReady to begin?"
        elif "test" in user_input:
            return "🎯 **Guided Tour: Adding a Test**\n\nFollow the visual guide that will appear on screen:\n\nStep 1: Navigate to 'Tests'\nStep 2: Click 'Add New Test'\nStep 3: Enter test parameters\n\nShall we start?"
        elif "receipt" in user_input:
            return "🎯 **Guided Tour: Creating Receipts**\n\nI'll highlight the buttons you need:\n\nStep 1: Go to 'Receipts'\nStep 2: Click 'Generate Receipt'\nStep 3: Select patient and tests\n\nReady for the tour?"
        elif "backup" in user_input:
            return "🎯 **Guided Tour: Data Backup**\n\nFollow these steps:\n\nStep 1: Click 'Backup' section\nStep 2: Click 'Create Backup'\nStep 3: Choose backup location\n\nLet's start?"
        else:
            return self._offer_help()
    
    def _tell_joke(self):
        jokes = [
            "Why do programmers prefer dark mode? 💻 Because light attracts bugs! 🐛",
            "What did the computer say to the printer? 'This output is so beautiful, it must be art!' 🎨",
            "Why was the AI so good at dating? It had great algorithms! 💕",
            "What do you call a fake noodle? An impasta! 🍝"
        ]
        return random.choice(jokes)
    
    def _give_quote(self):
        quotes = [
            "🚀 'The future belongs to those who believe in the beauty of their dreams.' - Eleanor Roosevelt",
            "💡 'Innovation distinguishes between a leader and a follower.' - Steve Jobs",
            "🌟 'The only way to do great work is to love what you do.' - Steve Jobs",
            "🎯 'Success is not final, failure is not fatal: it is the courage to continue that counts.' - Winston Churchill"
        ]
        return random.choice(quotes)
    
    def _share_fact(self):
        facts = [
            "🤖 Did you know? The first AI program was written in 1951 by Christopher Strachey!",
            "💡 The term 'Artificial Intelligence' was coined in 1956 at Dartmouth College!",
            "🌐 The world's first chatbot, ELIZA, was created in 1966 at MIT!",
            "⚡ Modern AI can process billions of calculations per second!"
        ]
        return random.choice(facts)
    
    def _remember_name(self, user_input):
        words = user_input.split()
        for i, word in enumerate(words):
            if word.lower() in ["name", "call"] and i + 1 < len(words):
                potential_name = words[i + 1]
                if len(potential_name) > 1:
                    self.user_name = potential_name
                    return f"🎉 Wonderful! I'll remember you as {self.user_name}. Great to properly meet you!"
        return f"I'd love to know your name! Just say 'My name is [your name]' and I'll remember it. For now, I'll call you {self.user_name}! 🌟"
    
    def _general_response(self, user_input):
        responses = [
            f"That's interesting, {self.user_name}! 🤔 Tell me more about what you're thinking.",
            f"I'm all ears! 💬 What else would you like to explore or discuss?",
            f"Great question! 🎯 Let me think about that. Is there anything specific you need help with?",
            f"I love where this conversation is going! 🌟 What's on your mind today?"
        ]
        return random.choice(responses)

class PersonalAIChatbot(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.assistant = PersonalAIAssistant()
        self.voice_enabled = HAS_TTS
        self.voice_engine = None
        
        # Initialize voice if available
        if HAS_TTS:
            self.init_voice()
        
        self.setup_ui()
        self.apply_styles()
        
    def init_voice(self):
        try:
            self.voice_engine = pyttsx3.init()
            if self.voice_engine:
                self.voice_engine.setProperty('rate', 170)
                self.voice_engine.setProperty('volume', 0.9)
        except:
            self.voice_enabled = False
    
    def setup_ui(self):
        # Main container
        main_container = QWidget()
        main_layout = QVBoxLayout(main_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header with gradient
        header = GradientWidget()
        header.setFixedHeight(100)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title section
        title_widget = QWidget()
        title_layout = QVBoxLayout(title_widget)
        title_layout.setSpacing(5)
        
        title = QLabel("Nova AI")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: white;")
        
        subtitle = QLabel("Intelligent Assistant • Powered by ML")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        
        # Status indicator
        self.status_widget = QWidget()
        status_layout = QHBoxLayout(self.status_widget)
        status_layout.setContentsMargins(0, 0, 0, 0)
        
        self.status_dot = QLabel()
        self.status_dot.setFixedSize(10, 10)
        self.status_dot.setStyleSheet("""
            background-color: #4CAF50;
            border-radius: 5px;
        """)
        
        self.status_text = QLabel("Online • Ready")
        self.status_text.setFont(QFont("Segoe UI", 10))
        self.status_text.setStyleSheet("color: white;")
        
        status_layout.addWidget(self.status_dot)
        status_layout.addWidget(self.status_text)
        
        # Voice toggle button
        self.voice_btn = AnimatedButton("🔊 Voice ON" if self.voice_enabled else "🔇 Voice OFF")
        self.voice_btn.setFixedSize(120, 40)
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border-radius: 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """)
        self.voice_btn.clicked.connect(self.toggle_voice)
        
        header_layout.addWidget(title_widget)
        header_layout.addStretch()
        header_layout.addWidget(self.status_widget)
        header_layout.addWidget(self.voice_btn)
        
        # Chat area
        self.chat_area = QScrollArea()
        self.chat_area.setWidgetResizable(True)
        self.chat_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #1A202C;
            }
            QScrollBar:vertical {
                border: none;
                background: #2D3748;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #4A5568;
                border-radius: 4px;
            }
        """)
        
        chat_container = QWidget()
        self.chat_layout = QVBoxLayout(chat_container)
        self.chat_layout.setAlignment(Qt.AlignTop)
        self.chat_layout.setContentsMargins(20, 20, 20, 20)
        self.chat_layout.setSpacing(15)
        
        # Welcome message
        welcome_text = """✨ **Welcome to Nova AI!** ✨

I'm your intelligent assistant powered by machine learning. I can help you:

• 🎯 **Navigate the Lab System** - Ask for guided tours
• 💬 **Have Natural Conversations** - Chat about anything
• 🔍 **Analyze Your Queries** - Using advanced ML
• 📚 **Learn New Things** - Ask for facts and quotes
• 🚀 **Boost Productivity** - Quick solutions to problems

**Try saying:**
• "Guide me to add a patient"
• "Tell me a joke"
• "Help with receipts"
• "What can you do?"

Let's make your work smarter! 🌟"""
        
        self.add_message(welcome_text, is_user=False)
        
        self.chat_area.setWidget(chat_container)
        
        # Typing indicator
        self.typing_indicator = TypingIndicator()
        self.typing_indicator.hide()
        
        # Input area
        input_container = QWidget()
        input_container.setStyleSheet("""
            QWidget {
                background-color: #1A202C;
                border-top: 1px solid #2D3748;
            }
        """)
        input_container.setFixedHeight(80)
        
        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(20, 15, 20, 15)
        input_layout.setSpacing(15)
        
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Type your message here...")
        self.input_box.setFont(QFont("Segoe UI", 11))
        self.input_box.setStyleSheet("""
            QLineEdit {
                background-color: #2D3748;
                color: #E5E5E5;
                border: 2px solid #4A5568;
                border-radius: 25px;
                padding: 12px 20px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #667eea;
            }
        """)
        self.input_box.returnPressed.connect(self.send_message)
        
        send_btn = AnimatedButton("Send")
        send_btn.setFixedSize(100, 45)
        send_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #667eea,stop:1 #764ba2);
                color: white;
                border-radius: 22px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #764ba2,stop:1 #667eea);
            }
        """)
        send_btn.clicked.connect(self.send_message)
        
        input_layout.addWidget(self.input_box)
        input_layout.addWidget(send_btn)
        
        # Add all to main layout
        main_layout.addWidget(header)
        main_layout.addWidget(self.chat_area, 1)
        main_layout.addWidget(self.typing_indicator)
        main_layout.addWidget(input_container)
        
        self.setLayout(main_layout)
    
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
        """)
    
    def add_message(self, text, is_user=False, timestamp=None):
        msg_widget = ModernChatBubble(text, is_user, timestamp)
        self.chat_layout.addWidget(msg_widget)
        
        # Scroll to bottom
        QTimer.singleShot(100, lambda: self.chat_area.verticalScrollBar().setValue(
            self.chat_area.verticalScrollBar().maximum()
        ))
        
        # Voice output for AI messages
        if not is_user and self.voice_enabled and HAS_TTS and self.voice_engine:
            self.speak_text(text)
    
    def speak_text(self, text):
        def speak():
            try:
                if self.voice_engine:
                    self.voice_engine.say(text)
                    self.voice_engine.runAndWait()
            except:
                pass
        
        thread = threading.Thread(target=speak)
        thread.daemon = True
        thread.start()
    
    def toggle_voice(self):
        self.voice_enabled = not self.voice_enabled
        if self.voice_enabled:
            self.voice_btn.setText("🔊 Voice ON")
            self.status_text.setText("Online • Voice ON")
        else:
            self.voice_btn.setText("🔇 Voice OFF")
            self.status_text.setText("Online • Voice OFF")
    
    def show_typing(self):
        self.typing_indicator.show()
        self.chat_area.verticalScrollBar().setValue(
            self.chat_area.verticalScrollBar().maximum()
        )
    
    def hide_typing(self):
        self.typing_indicator.hide()
    
    def send_message(self):
        text = self.input_box.text().strip()
        if not text:
            return
        
        self.input_box.clear()
        self.add_message(text, is_user=True)
        
        # Show typing indicator
        self.show_typing()
        
        # Get AI response
        QTimer.singleShot(500, lambda: self.process_message(text))
    
    def process_message(self, text):
        self.hide_typing()
        
        # Get response from AI assistant
        response = self.assistant.get_response(text)
        
        # Check if it's a guide request and trigger visual guide
        if "guide me to" in text.lower():
            self.start_guided_tour(text.lower())
        
        self.add_message(response, is_user=False)
    
    def start_guided_tour(self, text):
        """Trigger visual guide in main window"""
        if hasattr(self.main_window, 'start_guide'):
            self.main_window.start_guide(text)

class SimulatedMainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("""
            QWidget {
                background-color: #1A202C;
            }
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #667eea,stop:1 #764ba2);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #764ba2,stop:1 #667eea);
            }
            QListWidget {
                background-color: #2D3748;
                color: #E5E5E5;
                border: 1px solid #4A5568;
                border-radius: 10px;
                padding: 5px;
            }
            QLineEdit, QComboBox {
                background-color: #2D3748;
                color: #E5E5E5;
                border: 1px solid #4A5568;
                border-radius: 8px;
                padding: 8px;
            }
            QLabel {
                color: #E5E5E5;
            }
            QGroupBox {
                color: #E5E5E5;
                border: 2px solid #4A5568;
                border-radius: 10px;
                margin-top: 10px;
                font-weight: bold;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        title = QLabel("My-Lab2 Laboratory System")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #667eea; padding: 10px;")
        layout.addWidget(title)
        
        # Main buttons group
        buttons_group = QGroupBox("Main Operations")
        buttons_layout = QVBoxLayout(buttons_group)
        
        self.patients_btn = QPushButton("👥 Patient Management")
        self.tests_btn = QPushButton("🧪 Test Management")
        self.receipt_btn = QPushButton("💰 Receipt & Billing")
        self.backup_btn = QPushButton("💾 Backup & Restore")
        
        buttons_layout.addWidget(self.patients_btn)
        buttons_layout.addWidget(self.tests_btn)
        buttons_layout.addWidget(self.receipt_btn)
        buttons_layout.addWidget(self.backup_btn)
        
        layout.addWidget(buttons_group)
        
        # Action buttons group
        actions_group = QGroupBox("Quick Actions")
        actions_layout = QVBoxLayout(actions_group)
        
        self.add_patient_btn = QPushButton("➕ Add New Patient")
        self.add_test_btn = QPushButton("➕ Add New Test")
        self.generate_btn = QPushButton("📄 Generate Receipt")
        self.create_backup_btn = QPushButton("💾 Create Backup")
        
        actions_layout.addWidget(self.add_patient_btn)
        actions_layout.addWidget(self.add_test_btn)
        actions_layout.addWidget(self.generate_btn)
        actions_layout.addWidget(self.create_backup_btn)
        
        layout.addWidget(actions_group)
        layout.addStretch()
    
    def start_guide(self, text):
        """Placeholder for guided tour - will be implemented with actual highlighting"""
        # This would trigger visual guides in a real implementation
        pass

class CircularGuide(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.target_widget = None
        self.guide_text = ""
        self.animation_angle = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(50)
        
    def set_target(self, widget, text):
        if not widget:
            return
        self.target_widget = widget
        self.guide_text = text
        
        widget_geometry = widget.geometry()
        widget_pos = widget.mapToGlobal(widget_geometry.topLeft())
        
        x = widget_pos.x() - 40
        y = widget_pos.y() - 40
        width = widget_geometry.width() + 80
        height = widget_geometry.height() + 80
        
        self.setGeometry(x, y, width, height)
        self.show()
        self.raise_()
        
    def paintEvent(self, event):
        if not self.target_widget:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(self.width(), self.height()) // 2
        
        # Gradient fill
        gradient = QRadialGradient(center_x, center_y, radius)
        gradient.setColorAt(0, QColor(102, 126, 234, 50))
        gradient.setColorAt(0.7, QColor(102, 126, 234, 100))
        gradient.setColorAt(1, QColor(102, 126, 234, 200))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)
        
        # Animated border
        dash_length = 20
        gap_length = 15
        total = dash_length + gap_length
        offset = (self.animation_angle * total) / 360
        
        pen = QPen(QColor(102, 126, 234), 3)
        pen.setDashPattern([dash_length, gap_length])
        pen.setDashOffset(offset)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(center_x - radius + 5, center_y - radius + 5, 
                           (radius - 5) * 2, (radius - 5) * 2)
        
        if self.guide_text:
            painter.setPen(QPen(QColor(255, 255, 255)))
            font = painter.font()
            font.setPointSize(11)
            font.setBold(True)
            painter.setFont(font)
            
            text_rect = QRect(center_x - 120, center_y + radius - 35, 240, 70)
            painter.setBrush(QColor(0, 0, 0, 200))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(text_rect, 15, 15)
            
            painter.setPen(QPen(QColor(102, 126, 234)))
            painter.drawText(text_rect, Qt.AlignCenter, self.guide_text)
            
    def update_animation(self):
        self.animation_angle = (self.animation_angle + 5) % 360
        self.update()
        
    def hide_guide(self):
        self.hide()
        self.target_widget = None

class MainApplication(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Nova AI - Intelligent Lab Assistant")
        self.setGeometry(100, 100, 1400, 800)
        
        # Set window icon and style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1A202C;
            }
            QSplitter::handle {
                background-color: #2D3748;
                width: 2px;
            }
            QSplitter::handle:hover {
                background-color: #667eea;
            }
        """)
        
        # Create main window and AI assistant
        self.main_window = SimulatedMainWindow()
        self.ai_assistant = PersonalAIChatbot(self.main_window)
        self.guide = CircularGuide(self)
        
        # Create splitter
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.main_window)
        splitter.addWidget(self.ai_assistant)
        splitter.setSizes([800, 600])
        splitter.setHandleWidth(2)
        
        self.setCentralWidget(splitter)
        
        # Connect guide functionality
        self.main_window.patients_btn.clicked.connect(lambda: self.show_guide_message("Patients"))
        self.main_window.tests_btn.clicked.connect(lambda: self.show_guide_message("Tests"))
        self.main_window.receipt_btn.clicked.connect(lambda: self.show_guide_message("Receipts"))
        self.main_window.backup_btn.clicked.connect(lambda: self.show_guide_message("Backup"))
    
    def show_guide_message(self, section):
        self.ai_assistant.add_message(f"🎯 You clicked on {section}. Need help with {section}? Just say 'guide me to {section.lower()}'!", is_user=False)

def train_model():
    """Train the ML model if needed"""
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.svm import LinearSVC
    
    dataset_path = r"C:\Users\ahmad laptop\Downloads\archive\Bitext_Sample_Customer_Service_Training_Dataset\Training\Bitext_Sample_Customer_Service_Training_Dataset.xlsx"
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        return False
    
    try:
        print("Loading dataset...")
        df = pd.read_excel(dataset_path)
        
        # Find text and intent columns
        text_col = None
        intent_col = None
        
        for col in df.columns:
            col_lower = col.lower()
            if 'utterance' in col_lower or 'text' in col_lower or 'sentence' in col_lower:
                text_col = col
            if 'intent' in col_lower or 'label' in col_lower or 'category' in col_lower:
                intent_col = col
        
        if not text_col:
            text_col = df.columns[0]
        if not intent_col:
            intent_col = df.columns[1]
        
        print(f"Using text: {text_col}, intent: {intent_col}")
        
        # Prepare data
        df = df.dropna(subset=[text_col, intent_col])
        texts = df[text_col].astype(str)
        labels = df[intent_col].astype(str)
        
        print(f"Training on {len(texts)} examples...")
        
        # Train model
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=15000)
        X = vectorizer.fit_transform(texts)
        
        clf = LinearSVC(dual=False, max_iter=1000)
        clf.fit(X, labels)
        
        # Save models
        with open("intent_model.pkl", "wb") as f:
            pickle.dump(clf, f)
        with open("intent_vectorizer.pkl", "wb") as f:
            pickle.dump(vectorizer, f)
        
        print("✅ Model trained successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Training error: {e}")
        return False

if __name__ == '__main__':
    import sys
    
    # Check if we need to train the model
    if not os.path.exists("intent_model.pkl") or not os.path.exists("intent_vectorizer.pkl"):
        print("Training ML model for the first time...")
        train_model()
    
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    window = MainApplication()
    window.show()
    
    sys.exit(app.exec_())