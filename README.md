Face Recognition System 🧑‍🤝‍🧑📷

A simple desktop app that recognizes faces in real-time using your webcam. You can also get email alerts when someone is detected. Built with Python, Tkinter, and face_recognition.

✨ Features

🖼️ Real-Time Face Recognition – Detect faces using your webcam.

📂 Reference Images Training – Load images of known people.

📧 Email Alerts – Send Gmail alerts with detection logs (App Password required).

📋 Detection Log – Saves all detections with timestamps in face_recognition_log.json.

⏳ Progress Bar – See training and detection progress in the GUI.

💻 How to Use
1. Run the App
python src/main.py

2. Login (Optional)

Enter Gmail and App Password to send email alerts.

You can skip login if you don’t want emails.

3. Select Folder

Choose folder with reference images.

File names should include the person’s name (e.g., name.jpg).

One image per person is sufficient for recognition, but adding more images may improve accuracy in different lighting or angles.

4. Start Recognition

Real-time face detection starts.

Press Q to stop the camera.

✅ Green = recognized, ❌ Red = unknown.

5. Check Logs

All detections saved in face_recognition_log.json.

📂 File Structure
face-recognition-system/
│
├─ LICENSE                   # MIT License
├─ README.md                 # Project description
├─ requirements.txt          # Python dependencies
├─ face_recognition_log.json # Detection log
├─ settings.json             # Saved email & settings
└─ src/                      # Python source code
   ├─ main.py                # Start the app
   ├─ settings.py            # Save/load settings
   ├─ face_utils.py          # Face recognition helpers
   ├─ email_utils.py         # Email alert functions
   └─ logger.py              # Logging detected faces

🔒 Security

Never push your Gmail password to GitHub.

Use a .env file or environment variables for credentials.

📄 License

This project is licensed under the MIT License — see LICENSE
 for details.