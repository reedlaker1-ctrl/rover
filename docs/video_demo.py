import sys, math
import cv2
import numpy as np

out = sys.argv[1]
W, H, FPS, DUR = 640, 480, 30, 20
rng = np.random.default_rng(0)
vw = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))

# soft gray-blue gradient background
yy = np.linspace(0, 1, H)[:, None]
bg = np.zeros((H, W, 3), np.float32)
bg[..., 0] = 150 + 30 * yy      # B
bg[..., 1] = 140 + 25 * yy      # G
bg[..., 2] = 135 + 20 * yy      # R

for i in range(FPS * DUR):
    t = i / FPS
    # ball path: sine in x, slow sine in y; sweeps past the right edge around t=12-13s
    cx = W / 2 + 0.42 * W * math.sin(2 * math.pi * 0.12 * t)
    cy = H / 2 + 0.30 * H * math.sin(2 * math.pi * 0.07 * t + 1.0)
    if 12.0 < t < 13.5:
        cx = W + 80  # off-screen: target lost
    frame = bg.copy()
    # small blue distractor, drifting slowly
    dx = int(80 + 40 * math.sin(0.5 * t)); dy = 80
    cv2.rectangle(frame, (dx, dy), (dx + 25, dy + 25), (200, 80, 30), -1)
    # orange ball with slight shading
    ball = (20, 120, 255)  # BGR orange
    cv2.circle(frame, (int(cx), int(cy)), 32, ball, -1, cv2.LINE_AA)
    cv2.circle(frame, (int(cx) - 10, int(cy) - 10), 8, (90, 170, 255), -1, cv2.LINE_AA)
    frame += rng.normal(0, 3, frame.shape).astype(np.float32)
    vw.write(np.clip(frame, 0, 255).astype(np.uint8))
vw.release()