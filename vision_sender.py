#!/usr/bin/env python3
"""Mac camera hand pinch tracker -> UDP JSON for Rhino/Grasshopper."""

import argparse
import json
import math
import socket
import time

import cv2
import mediapipe as mp


def distance_2d(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return math.sqrt(dx * dx + dy * dy)


def lerp(prev, cur, alpha):
    return prev + (cur - prev) * alpha


def clamp01(v):
    if v < 0.0:
        return 0.0
    if v > 1.0:
        return 1.0
    return v


def run(args):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    target = (args.host, args.port)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError("Failed to open camera index {0}".format(args.camera))

    prev_x = 0.5
    prev_y = 0.5
    pinch_state = False

    with mp_hands.Hands(
        model_complexity=1,
        min_detection_confidence=args.min_detection,
        min_tracking_confidence=args.min_tracking,
        max_num_hands=1,
    ) as hands:
        while True:
            ok, frame = cap.read()
            if not ok:
                continue

            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)

            payload = {
                "pinch": False,
                "x": prev_x,
                "y": prev_y,
                "z": 0.0,
                "confidence": 0.0,
                "ts": time.time(),
            }

            if result.multi_hand_landmarks:
                lm = result.multi_hand_landmarks[0]
                pts = lm.landmark

                thumb_tip = pts[4]
                index_tip = pts[8]
                wrist = pts[0]

                raw_x = clamp01(index_tip.x)
                raw_y = clamp01(index_tip.y)
                raw_dist = distance_2d((thumb_tip.x, thumb_tip.y), (index_tip.x, index_tip.y))

                if pinch_state:
                    pinch_state = raw_dist < args.pinch_off
                else:
                    pinch_state = raw_dist < args.pinch_on

                sm_x = lerp(prev_x, raw_x, args.smooth)
                sm_y = lerp(prev_y, raw_y, args.smooth)

                prev_x = sm_x
                prev_y = sm_y

                confidence = max(0.0, 1.0 - (raw_dist / 0.12))
                if confidence > 1.0:
                    confidence = 1.0

                payload = {
                    "pinch": pinch_state,
                    "x": sm_x,
                    "y": sm_y,
                    "z": 0.0,
                    "confidence": confidence,
                    "dist": raw_dist,
                    "wrist": [clamp01(wrist.x), clamp01(wrist.y)],
                    "ts": time.time(),
                }

                mp_draw.draw_landmarks(frame, lm, mp_hands.HAND_CONNECTIONS)

                txt = "pinch={0} dist={1:.3f}".format(pinch_state, raw_dist)
                cv2.putText(frame, txt, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20, 240, 20), 2)
                cv2.circle(frame, (int(sm_x * w), int(sm_y * h)), 7, (0, 255, 255), -1)
            else:
                pinch_state = False

            sock.sendto(json.dumps(payload).encode("utf-8"), target)

            cv2.imshow("Pinch Tracker", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27 or key == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pinch tracker sender for Rhino cloth grab")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5055)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--pinch-on", type=float, default=0.035)
    parser.add_argument("--pinch-off", type=float, default=0.050)
    parser.add_argument("--smooth", type=float, default=0.25)
    parser.add_argument("--min-detection", type=float, default=0.6)
    parser.add_argument("--min-tracking", type=float, default=0.6)
    run(parser.parse_args())
