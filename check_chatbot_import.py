import sys
import os
sys.path.append(os.getcwd())

print("Starting import test...")
try:
    import chatbot_window
    print("Members of chatbot_window:")
    for m in dir(chatbot_window):
        if not m.startswith('__'):
            print(f" - {m}")
    
    if hasattr(chatbot_window, 'PersonalAIChatbot'):
        print("\nSUCCESS: PersonalAIChatbot found!")
    else:
        print("\nFAILURE: PersonalAIChatbot NOT found in chatbot_window module.")
        
except Exception as e:
    print(f"\nERROR during import: {e}")
    import traceback
    traceback.print_exc()
