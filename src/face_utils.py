import os
import cv2
import face_recognition
from datetime import datetime

def encode_faces(folder_path, update_progress):
    #Load images from folder and return encodings and names.
    
    images, names = [], []
    files = os.listdir(folder_path)
    total = len(files)
    processed = 0

    for cl in files:
        if cl.lower().endswith(('.jpg', '.jpeg', '.png')):
            img_path = os.path.join(folder_path, cl)
            img = face_recognition.load_image_file(img_path)
            enc = face_recognition.face_encodings(img)
            if enc:
                images.append(enc[0])
                names.append(os.path.splitext(cl)[0].split("_")[0])
        processed += 1
        update_progress(processed, total)
    return images, names

def start_recognition(known_encodings, known_names, detected_people, detection_log, recognition_active_flag):
    #Start real-time face recognition using webcam.
    
    recognition_active_flag[0] = True
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot access webcam!")
        return

    while recognition_active_flag[0]:
        ret, frame = cap.read()
        if not ret:
            break
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_locations(rgb_frame)
        encodings = face_recognition.face_encodings(rgb_frame, faces)

        for encoding, (top, right, bottom, left) in zip(encodings, faces):
            matches = face_recognition.compare_faces(known_encodings, encoding, tolerance=0.5)
            name = "Unknown"
            if True in matches:
                idx = matches.index(True)
                name = known_names[idx]
                if name not in detected_people:
                    detected_people.add(name)
                    detection_log.append({
                        'name': name,
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })

            top, right, bottom, left = top*4, right*4, bottom*4, left*4
            color = (0,255,0) if name!="Unknown" else (0,0,255)
            cv2.rectangle(frame, (left,top),(right,bottom), color, 2)
            cv2.putText(frame, name, (left, top-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow("Face Recognition - Press Q to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
