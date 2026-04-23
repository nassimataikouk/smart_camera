import cv2
import time
import numpy as np

class VideoCamera(object):
    def __init__(self, flip=False):
        # Utilise la webcam par défaut du PC (index 0)
        self.vs = cv2.VideoCapture(0)
        self.flip = flip
        # On laisse 2 secondes à la caméra pour s'initialiser
        time.sleep(2.0)

    def __del__(self):
        # Libère proprement la caméra quand on arrête le programme
        if self.vs.isOpened():
            self.vs.release()

    def flip_if_needed(self, frame):
        # Si flip=True dans main.py, l'image sera retournée
        if self.flip:
            return np.flip(frame, 0)
        return frame

    def get_frame(self):
        """ Renvoie uniquement l'image brute (pour le flux vidéo simple) """
        ret, frame = self.vs.read()
        if not ret:
            return None
            
        frame = self.flip_if_needed(frame)
        # Encode l'image en format JPG pour l'affichage web
        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()

    def get_object(self, classifier):
        """ Détecte des objets (visages) et dessine des rectangles verts """
        found_objects = False
        ret, frame = self.vs.read()
        
        if not ret:
            return (None, False)

        frame = self.flip_if_needed(frame)
        # On crée une version grise pour faciliter la détection par OpenCV
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Algorithme de détection
        objects = classifier.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )

        if len(objects) > 0:
            found_objects = True

        # Dessiner les rectangles verts autour des visages détectés
        for (x, y, w, h) in objects:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Encoder l'image finale avec les carrés verts
        ret, jpeg = cv2.imencode('.jpg', frame)
        return (jpeg.tobytes(), found_objects)