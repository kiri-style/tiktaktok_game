import mediapipe as mp
import cv2 as cv

capture = cv.VideoCapture(0) # Using the default camera
mpHands = mp.solutions.hands
hands = mpHands.Hands() # Object encapsulating hand information
mp_draw = mp.solutions.drawing_utils # Utility thing to draw things

while True:
    success, img = capture.read()
    img_rgb = cv.cvtColor(img, cv.COLOR_BGR2RGB) # the process function only takes RGB images
    results = hands.process(img_rgb) # Computing hand infos in image

    # Processing many hands and drawing the landmarks
    if results.multi_hand_landmarks:
        for lmrk in results.multi_hand_landmarks :
            mp_draw.draw_landmarks(img, lmrk, mpHands.HAND_CONNECTIONS)

    cv.imshow("Hand test", img)
    cv.waitKey(1)