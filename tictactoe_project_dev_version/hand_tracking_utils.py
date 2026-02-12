import cv2
import mediapipe as mp

cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.3, min_tracking_confidence=0.3)

x = 0
y = 0
click = False


while True:
    print(x,y,click)
    success, frame = cap.read()
    frame = cv2.flip(frame,1)
    if success:
        RGB_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(RGB_frame)
        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                fist_formed = True
                click_motion = False
                
                for id, lm in enumerate(hand_landmarks.landmark):
                    # The 4 tips of the fingers without the thumb (the thumb doesn't matter)
                    if id in [12, 16, 20]:
                        # Calculate the base of the finger each time
                        base_id = id - 3
                        if lm.y < hand_landmarks.landmark[base_id].y: 
                            fist_formed = False
                            break
                    if id == 8:
                        base_id = id - 3
                        if lm.y < hand_landmarks.landmark[base_id].y: 
                            fist_formed = False
                        if abs(lm.y - hand_landmarks.landmark[4].y) < 0.05:
                            if abs(lm.x- hand_landmarks.landmark[4].x) < 0.05:
                                click_motion = True
                                break
                            
                if fist_formed:
                    click = False
                if not fist_formed:
                    click = click_motion
                    # print('click_motion:', click_motion)
                    lm_9 = hand_landmarks.landmark[9]
                    if 0 <= lm_9.x <= 1 and 0 <= lm_9.y <= 1 :
                        x = lm_9.x
                        y = lm_9.y
                    # print(f'landmark 9: x={x}, y={y}')
                    
                    # Convert the normalized coordinates to pixel coordinates
                    h, w, _ = frame.shape
                    center_x, center_y = int(x * w), int(y * h)
                    
                    # Draw a circle at the center of all landmarks
                    cv2.circle(frame, (center_x, center_y), radius=5, color=(0, 255, 0), thickness=-1)
                    
                    
        cv2.imshow('frame', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        
