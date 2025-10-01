import os
import json

SETTINGS_FILE = "settings.json"

def load_settings():
    #Load email and other settings from settings.json.
    #Returns a dictionary with keys: 'email' and 'send_email'.
  
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Failed to load settings: {e}")
    return {"email": "", "send_email": False}

def save_settings(email, send_email):
    #Save email and send_email flag to settings.json.
  
    settings = {
        "email": email,
        "send_email": send_email
    }
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
    except Exception as e:
        print(f"Failed to save settings: {e}")
