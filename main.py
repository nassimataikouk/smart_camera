import cv2
import os
import time
import threading
from mail import sendEmail 
from flask import Flask, render_template, Response, send_from_directory
from camera import VideoCamera
from flask_basicauth import BasicAuth

# --- PARAMÈTRES ---
PHOTO_INTERVAL = 1    # 1 photo par seconde
EMAIL_INTERVAL = 60   # 1 email par minute (pour éviter le spam)
VIDEO_STOP_DELAY = 5  # Arrête la vidéo 5 sec après le dernier visage vu

# Variables d'état
last_photo_time = 0
last_email_time = 0
last_face_seen_time = 0
is_recording = False
video_writer = None

video_camera = VideoCamera(flip=False)
# Utilisation du chemin intégré d'OpenCV pour les cascades
import cv2
haarcascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
object_classifier = cv2.CascadeClassifier(haarcascade_path)

if object_classifier.empty():
    print(f"!!! Erreur: Impossible de charger le modèle de détection à {haarcascade_path}")

app = Flask(__name__)
app.config['BASIC_AUTH_USERNAME'] = 'admin'
app.config['BASIC_AUTH_PASSWORD'] = '1234'
app.config['BASIC_AUTH_FORCE'] = False # Désactivé pour la démo, à réactiver en prod
basic_auth = BasicAuth(app)

# --- LOGIQUE DE SURVEILLANCE AVANCÉE ---
def check_for_objects():
    global last_photo_time, last_email_time, last_face_seen_time, is_recording, video_writer
    
    print(">>> Surveillance intelligente lancée...")
    
    while True:
        try:
            # On récupère l'image et l'info de détection
            # On utilise camera.vs.read() directement pour avoir l'image brute pour l'enregistrement
            ret, frame = video_camera.vs.read()
            if not ret: continue

            # Détection de visages
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = object_classifier.detectMultiScale(gray, 1.1, 5)
            found_obj = len(faces) > 0

            current_time = time.time()

            if found_obj:
                last_face_seen_time = current_time
                
                # 1. PHOTOS (Toutes les secondes)
                if (current_time - last_photo_time) > PHOTO_INTERVAL:
                    last_photo_time = current_time
                    timestamp = time.strftime("%H%M%S")
                    photo_path = f"captures/photo_{timestamp}.jpg"
                    cv2.imwrite(photo_path, frame)
                    print(f"Photo capturée : {photo_path}")

                    # 2. EMAIL (Toutes les 60 secondes)
                    if (current_time - last_email_time) > EMAIL_INTERVAL:
                        last_email_time = current_time
                        _, img_encoded = cv2.imencode('.jpg', frame)
                        threading.Thread(target=sendEmail, args=(img_encoded.tobytes(),)).start()

                # 3. VIDÉO CONTINUE
                if not is_recording:
                    # On commence une nouvelle vidéo
                    is_recording = True
                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    video_path = f"video/alerte_{timestamp}.mp4"
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    #ghadi nmodifier hade ster
                    # video_writer = cv2.VideoWriter(video_path, fourcc, 20.0, (640, 480))
                    #bhada
                    fps = video_camera.vs.get(cv2.CAP_PROP_FPS)
                    if fps == 0:
                         fps = 10  # fallback
                    video_writer = cv2.VideoWriter(video_path, fourcc, fps, (640, 480))
                    print(f"Démarrage enregistrement vidéo : {video_path}")

                # On écrit l'image dans le fichier en cours
                if video_writer:
                    frame_res = cv2.resize(frame, (640, 480))
                    video_writer.write(frame_res)

            else:
                # Si plus de visage, on vérifie si on doit arrêter la vidéo
                if is_recording and (current_time - last_face_seen_time) > VIDEO_STOP_DELAY:
                    is_recording = False
                    if video_writer:
                        video_writer.release()
                        video_writer = None
                    print("Fin de l'enregistrement (plus de mouvement).")

        except Exception as e:
            print(f"Erreur surveillance : {e}")
        
        time.sleep(0.5) # Fréquence de 20 images/sec

# --- ROUTES FLASK ---

@app.route('/')
def index():
    images = os.listdir('captures')
    images.sort(reverse=True)
    videos = os.listdir('video')
    videos.sort(reverse=True)
    
    # Statistiques simulées pour le côté professionnel
    stats = {
        "uptime": "99.9%",
        "total_captures": len(images),
        "total_videos": len(videos),
        "last_detection": images[0] if images else "Aucune"
    }
    
    return render_template('index.html', images=images, videos=videos, stats=stats)

@app.route('/video_feed')
def video_feed():
    def gen(camera):
        while True:
            frame, found = camera.get_object(object_classifier)
            if frame:
                yield (b'--frame\r\n'b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')
    return Response(gen(video_camera), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/captures/<filename>')
def display_image(filename): return send_from_directory('captures', filename)

@app.route('/video_storage/<filename>')
def display_video(filename): return send_from_directory('video', filename)

if __name__ == '__main__':
    if not os.path.exists('captures'): os.makedirs('captures')
    if not os.path.exists('video'): os.makedirs('video')
    
    t = threading.Thread(target=check_for_objects)
    t.daemon = True
    t.start()
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)