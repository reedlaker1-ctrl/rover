import cv2
import numpy as np

LOWER = np.array([5, 150, 150])      
UPPER = np.array([20, 255, 255]) 
MIN_AREA = 200 

cap = cv2.VideoCapture('data/demo.mp4')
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
    biggest = max(contours, key=cv2.contourArea) if contours else None
    if biggest is not None and cv2.contourArea(biggest) >= MIN_AREA:
        found = True

    # TODO: center (cx, cy) from cv2.moments: cx = m10/m00, cy = m01/m00
    # TODO: compute normalized x, y (equations below)

    cv2.imshow('mask', mask)
    cv2.imshow('frame', frame)  # TODO: draw a circle at (cx, cy) so you can see what it found
    if cv2.waitKey(30) & 0xFF == ord('q'):
        break