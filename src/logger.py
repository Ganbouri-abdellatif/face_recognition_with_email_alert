import json
import os
from datetime import datetime

def save_log(detected_people, detection_log, log_dir="../data/logs"):
    os.makedirs(log_dir, exist_ok=True)  # Create folder if it doesn't exist
    file_path = os.path.join(log_dir, 'face_recognition_log.json')

    log_data = {
        'session_start': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'detected_people': list(detected_people),
        'total_detections': len(detection_log),
        'detection_log': detection_log
    }

    with open(file_path, 'w') as f:
        json.dump(log_data, f, indent=2)

    print(f"Detection log saved to {file_path}")
    return file_path  # Return path for email attachment
