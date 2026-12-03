"""Pure OpenCV helpers for the virtual camera (no ROS imports, so they are easy to test)."""
import cv2
import numpy as np


def crop_view(world, pan, tilt, view_w, view_h, px_per_rad):
    """Cut the camera's view out of the big world frame.

    pan  > 0 turns the camera right -> the window moves right in the world.
    tilt > 0 turns the camera up    -> the window moves up (smaller row numbers).
    The window is clamped so it never leaves the world frame.
    """
    H, W = world.shape[:2]
    view_w = min(view_w, W)
    view_h = min(view_h, H)
    cx = W / 2 + pan * px_per_rad
    cy = H / 2 - tilt * px_per_rad
    x0 = int(round(cx - view_w / 2))
    y0 = int(round(cy - view_h / 2))
    x0 = max(0, min(W - view_w, x0))
    y0 = max(0, min(H - view_h, y0))
    return world[y0:y0 + view_h, x0:x0 + view_w].copy()


def detect_blob(view, lower, upper, min_area):
    """Find the largest blob inside the HSV range.

    Returns (found, x, y, cx, cy). x, y are normalized to [-1, 1] from the view
    center (x right, y up). cx, cy are pixel coordinates (None if not found).
    """
    h, w = view.shape[:2]
    hsv = cv2.cvtColor(view, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return False, 0.0, 0.0, None, None
    biggest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(biggest) < min_area:
        return False, 0.0, 0.0, None, None
    m = cv2.moments(biggest)
    cx = int(m['m10'] / m['m00'])
    cy = int(m['m01'] / m['m00'])
    x = (cx - w / 2) / (w / 2)
    y = (h / 2 - cy) / (h / 2)
    return True, x, y, cx, cy


def annotate(view, found, x, y, cx, cy, pan, tilt):
    """Draw what the tracker 'sees' onto the view (in place)."""
    h, w = view.shape[:2]
    gray = (200, 200, 200)
    green = (0, 220, 0)
    red = (0, 0, 230)
    cv2.line(view, (w // 2 - 15, h // 2), (w // 2 + 15, h // 2), gray, 1)
    cv2.line(view, (w // 2, h // 2 - 15), (w // 2, h // 2 + 15), gray, 1)
    if found:
        cv2.line(view, (w // 2, h // 2), (cx, cy), green, 1)
        cv2.circle(view, (cx, cy), 8, green, 2)
        status, color = 'TRACKING', green
        label = f'x={x:+.2f}  y={y:+.2f}'
    else:
        status, color = 'TARGET LOST', red
        label = 'x= --   y= --'
    cv2.putText(view, status, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    cv2.putText(view, label, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    cv2.putText(view, f'servo pan={pan:+.2f} tilt={tilt:+.2f} rad', (10, h - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
    return view
