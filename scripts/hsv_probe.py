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
    
    # TODO: convert frame to HSV (cv2.cvtColor, COLOR_BGR2HSV)
    # TODO: mask = cv2.inRange(hsv, LOWER, UPPER)
    # TODO: contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    # TODO: pick the largest contour by cv2.contourArea; if none or area < MIN_AREA, found = False
    # TODO: center (cx, cy) from cv2.moments: cx = m10/m00, cy = m01/m00
    # TODO: compute normalized x, y (equations below)

    cv2.imshow('mask', mask)
    cv2.imshow('frame', frame)  # TODO: draw a circle at (cx, cy) so you can see what it found
    if cv2.waitKey(30) & 0xFF == ord('q'):
        break