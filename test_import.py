import os
import sys
sys.path.append(os.getcwd())

try:
    from chatbot_window import SimulatedMainWindow, PersonalAIChatbot
    print("Import successful!")
    app = SimulatedMainWindow()
    print("Class instantiation successful!")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")
