import mediapipe as mp
import pickle
import math
import cv2
import pygame

with open('best_mlp.pkl', "rb") as f:
    MODEL = pickle.load(f)

with open('letters.pkl', "rb") as f:
    letters = pickle.load(f)


class WebcamCapture:

    def __init__(self, gui):
        self.gui = gui
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        self.FINGERTIP_IDS = [4, 8, 12, 16, 20]

        self.cap = None
        self.hands = None
        self.camera_active = False



    def camera_on(self):
        "turning the camera on"

        if self.camera_active:
            return

        self.cap = cv2.VideoCapture(0)

        self.hands = self.mp_hands.Hands(
            static_image_mode = False,
            max_num_hands =  1,
            min_detection_confidence = 0.7,
            min_tracking_confidence = 0.5,
        )
        self.camera_active = True



    def camera_off(self):
        "turning the camera off"

        if not self.camera_active:  #camera already off do nothing
            return

        self.hands.close()  #stopping the detector
        self.hands = None

        self.cap.release()  #turning the camera off
        self.cap = None

        cv2.destroyAllWindows()  #close any window
        self.camera_active = False



    def capture_sign_letter(self):
        "reading the frame"

        if not self.camera_active:
            return None

        ok, frame = self.cap.read()
        if not ok:
            return None
        #flipping the frame
        frame = cv2.flip(frame, 1)  #flip left - right

        frame_rgb = cv2.cvtColor(frame, cv2.    COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)

        current_prediction = None
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            features = self.extract_68_features(hand_landmarks)
            number = MODEL.predict([features])[0]
            current_prediction = letters[number]

        #seeing yourself
        if results.multi_hand_landmarks:
            self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

        # cv2.imshow('debug', frame)
        # cv2.waitKey(1)
        
        print(current_prediction)
        return None





    def extract_68_features(self, hand_landmarkers) -> list:
        "Same preprocessing as task 6"
        point = hand_landmarkers.landmark
        wrist = point[0]

        xs = [p.x - wrist.x for p in point]
        ys = [p.y - wrist.y for p in point]
        zs = [p.z - wrist.z for p in point]

        palm = math.sqrt(xs[9]**2 + ys[9]**2 + zs[9]**2)
        xs = [x / palm for x in xs]
        ys = [y / palm for y in ys]
        zs = [z / palm for z in zs]

        tips = [math.sqrt(xs[t]**2 + ys[t]**2 + zs[t]**2) for t in self.FINGERTIP_IDS]

        features = []

        for i in range(21):
            features.append(xs[i])
            features.append(ys[i])
            features.append(zs[i])
        return features + tips

if __name__ == "__main__":
    cam = WebcamCapture(None)
    cam.camera_on()
    while True:
        cam.capture_sign_letter()
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break