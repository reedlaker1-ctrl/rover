import cv2
import numpy as np

LOWER = np.array([5, 150, 150])      
UPPER = np.array([20, 255, 255]) 
MIN_AREA = 200 

cap = cv2.VideoCapture('docs/demo.mp4')
while True:
    ok, frame = cap.read()
    if not ok:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        continue
    h, w = frame.shape[:2]

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, LOWER, UPPER)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    found = False
    x = 0.0
    y = 0.0

    biggest = max(contours, key=cv2.contourArea) if contours else None
    if biggest is not None and cv2.contourArea(biggest) >= MIN_AREA:
        found = True
        m = cv2.moments(biggest)
        cx = int(m['m10'] / m['m00'])
        cy = int(m['m01'] / m['m00'])
        x = (cx - w / 2) / (w / 2)  # normalized x in [-1, 1]
        y = (h / 2 - cy) / (h / 2)  # normalized y in [-1, 1]
        cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)
        cv2.putText(frame, f'({x:.2f}, {y:.2f})', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    cv2.imshow('mask', mask)
    cv2.imshow('frame', frame)  # TODO: draw a circle at (cx, cy) so you can see what it found
    if cv2.waitKey(30) & 0xFF == ord('q'):
        break