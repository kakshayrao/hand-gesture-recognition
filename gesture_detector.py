"""
Gesture Detection Engine using MediaPipe Tasks API (v0.10.32+).
Detects hand gestures and body poses in real-time from video frames.
Uses HandLandmarker for hand detection and custom logic for gesture classification.
"""

import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    HandLandmarkerResult,
    PoseLandmarker,
    PoseLandmarkerOptions,
    RunningMode,
)
import numpy as np
import cv2
import os


class GestureDetector:
    """Real-time hand gesture and body pose detector using MediaPipe Tasks API."""

    HAND_MODEL_PATH = os.path.join("models", "hand_landmarker.task")
    POSE_MODEL_PATH = os.path.join("models", "pose_landmarker.task")

    def __init__(self, min_detection_confidence=0.6, min_tracking_confidence=0.5):
        hand_options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self.HAND_MODEL_PATH),
            running_mode=RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_tracking_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self.hand_landmarker = HandLandmarker.create_from_options(hand_options)

        pose_options = PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self.POSE_MODEL_PATH),
            running_mode=RunningMode.VIDEO,
            min_pose_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self.pose_landmarker = PoseLandmarker.create_from_options(pose_options)

        self.current_gesture = None
        self.gesture_confidence = 0.0
        self._frame_timestamp = 0

    def _is_finger_extended(self, landmarks, finger_tip, finger_pip, wrist):
        """Check if a finger is extended by comparing tip vs pip distance from wrist."""
        tip = landmarks[finger_tip]
        pip = landmarks[finger_pip]
        wrs = landmarks[wrist]

        tip_dist = np.sqrt((tip.x - wrs.x) ** 2 + (tip.y - wrs.y) ** 2)
        pip_dist = np.sqrt((pip.x - wrs.x) ** 2 + (pip.y - wrs.y) ** 2)

        return tip_dist > pip_dist

    def _is_thumb_extended(self, landmarks, handedness):
        """Check if thumb is extended based on handedness."""
        thumb_tip = landmarks[4]   # THUMB_TIP
        thumb_ip = landmarks[3]    # THUMB_IP

        if handedness == "Right":
            return thumb_tip.x < thumb_ip.x
        else:
            return thumb_tip.x > thumb_ip.x

    def _classify_hand_gesture(self, landmarks, handedness):
        """Classify hand gesture based on which fingers are extended."""
        WRIST = 0
        INDEX_TIP, INDEX_PIP = 8, 6
        MIDDLE_TIP, MIDDLE_PIP = 12, 10
        RING_TIP, RING_PIP = 16, 14
        PINKY_TIP, PINKY_PIP = 20, 18

        thumb_extended = self._is_thumb_extended(landmarks, handedness)
        index_extended = self._is_finger_extended(landmarks, INDEX_TIP, INDEX_PIP, WRIST)
        middle_extended = self._is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP, WRIST)
        ring_extended = self._is_finger_extended(landmarks, RING_TIP, RING_PIP, WRIST)
        pinky_extended = self._is_finger_extended(landmarks, PINKY_TIP, PINKY_PIP, WRIST)

        fingers = [thumb_extended, index_extended, middle_extended, ring_extended, pinky_extended]
        extended_count = sum(fingers)

        # Peace sign: index + middle extended, others closed
        if index_extended and middle_extended and not ring_extended and not pinky_extended:
            return "peace", 0.9

        # Thumbs up: only thumb extended, thumb tip above thumb IP (pointing up)
        if thumb_extended and not index_extended and not middle_extended and not ring_extended and not pinky_extended:
            thumb_tip = landmarks[4]
            thumb_ip = landmarks[3]
            if thumb_tip.y < thumb_ip.y:
                return "thumbs_up", 0.9

        # Hang loose / Shaka: thumb + pinky extended, others closed
        if thumb_extended and pinky_extended and not index_extended and not middle_extended and not ring_extended:
            return "hang_loose", 0.85

        # Pointing up: only index finger extended
        if index_extended and not middle_extended and not ring_extended and not pinky_extended:
            return "pointing_up", 0.85

        # Open palm: all fingers extended
        if extended_count >= 4:
            return "open_palm", 0.85

        # Fist: no fingers extended
        if extended_count == 0:
            return "fist", 0.8

        return None, 0.0

    def _check_hands_near_face(self, hand_landmarks_list, pose_landmarks):
        """Check if hands are near the face (monkey pose)."""
        if pose_landmarks is None or not hand_landmarks_list:
            return False

        nose = pose_landmarks[0]  # NOSE is index 0

        for hand_lm in hand_landmarks_list:
            wrist = hand_lm[0]
            middle_tip = hand_lm[12]

            hand_cx = (wrist.x + middle_tip.x) / 2
            hand_cy = (wrist.y + middle_tip.y) / 2
            dist = np.sqrt((hand_cx - nose.x) ** 2 + (hand_cy - nose.y) ** 2)

            if dist < 0.2:
                return True
        return False

    def _check_both_hands_up(self, hand_landmarks_list, pose_landmarks):
        """Check if both hands are raised above shoulders."""
        if len(hand_landmarks_list) < 2 or pose_landmarks is None:
            return False

        left_shoulder = pose_landmarks[11]
        right_shoulder = pose_landmarks[12]
        shoulder_y = min(left_shoulder.y, right_shoulder.y)

        hands_up = 0
        for hand_lm in hand_landmarks_list:
            wrist = hand_lm[0]
            if wrist.y < shoulder_y:
                hands_up += 1

        return hands_up >= 2

    def detect(self, frame):
        """
        Detect gestures in a video frame.

        Returns:
            dict with gesture info
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = frame.shape
        self._frame_timestamp += 33  # ~30fps interval in ms

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Detect hands
        try:
            hand_result = self.hand_landmarker.detect_for_video(mp_image, self._frame_timestamp)
        except Exception:
            hand_result = None

        # Detect pose
        try:
            pose_result = self.pose_landmarker.detect_for_video(mp_image, self._frame_timestamp)
        except Exception:
            pose_result = None

        result = {
            "gesture": None,
            "confidence": 0.0,
            "hand_landmarks_list": [],
            "pose_landmarks": None,
            "face_position": None,
            "trigger_overlay": False,
        }

        # Extract hand landmarks
        if hand_result and hand_result.hand_landmarks:
            result["hand_landmarks_list"] = hand_result.hand_landmarks

        # Extract pose landmarks
        pose_lm = None
        if pose_result and pose_result.pose_landmarks:
            pose_lm = pose_result.pose_landmarks[0]  # First person
            result["pose_landmarks"] = pose_lm

            # Face position from nose
            nose = pose_lm[0]
            left_ear = pose_lm[7]
            right_ear = pose_lm[8]

            face_cx = int(nose.x * w)
            face_cy = int(nose.y * h)
            face_w = int(abs(left_ear.x - right_ear.x) * w * 2.5)
            face_h = int(face_w * 1.3)
            result["face_position"] = (face_cx - face_w // 2, face_cy - face_h // 2, face_w, face_h)

        # Check monkey-trigger poses first
        if result["hand_landmarks_list"] and pose_lm:
            if self._check_hands_near_face(result["hand_landmarks_list"], pose_lm):
                result["gesture"] = "monkey_pose"
                result["confidence"] = 0.9
                result["trigger_overlay"] = True
                return result

            if self._check_both_hands_up(result["hand_landmarks_list"], pose_lm):
                result["gesture"] = "hands_up"
                result["confidence"] = 0.9
                result["trigger_overlay"] = True
                return result

        # Classify individual hand gestures
        if hand_result and hand_result.hand_landmarks and hand_result.handedness:
            for hand_lm, handedness_cat in zip(hand_result.hand_landmarks, hand_result.handedness):
                handedness = handedness_cat[0].category_name
                gesture, confidence = self._classify_hand_gesture(hand_lm, handedness)

                if gesture and confidence > result["confidence"]:
                    result["gesture"] = gesture
                    result["confidence"] = confidence

        self.current_gesture = result["gesture"]
        self.gesture_confidence = result["confidence"]
        return result

    def draw_landmarks(self, frame, result):
        """Draw hand landmarks on the frame."""
        if not result["hand_landmarks_list"]:
            return frame

        h, w, _ = frame.shape

        for hand_lm in result["hand_landmarks_list"]:
            # Draw connections
            connections = [
                (0, 1), (1, 2), (2, 3), (3, 4),       # Thumb
                (0, 5), (5, 6), (6, 7), (7, 8),       # Index
                (0, 9), (9, 10), (10, 11), (11, 12),   # Middle
                (0, 13), (13, 14), (14, 15), (15, 16), # Ring
                (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
                (5, 9), (9, 13), (13, 17),              # Palm
            ]

            for start_idx, end_idx in connections:
                start = hand_lm[start_idx]
                end = hand_lm[end_idx]
                sx, sy = int(start.x * w), int(start.y * h)
                ex, ey = int(end.x * w), int(end.y * h)
                cv2.line(frame, (sx, sy), (ex, ey), (100, 255, 100), 2)

            # Draw landmarks
            for i, lm in enumerate(hand_lm):
                cx, cy = int(lm.x * w), int(lm.y * h)
                color = (0, 255, 200) if i in (4, 8, 12, 16, 20) else (150, 200, 255)
                radius = 5 if i in (4, 8, 12, 16, 20) else 3
                cv2.circle(frame, (cx, cy), radius, color, -1)

        return frame

    def release(self):
        """Release resources."""
        self.hand_landmarker.close()
        self.pose_landmarker.close()
