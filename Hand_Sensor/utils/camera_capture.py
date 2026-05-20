# ---------------------------------------------------------------------
# Copyright (c) 2025 Qualcomm Technologies, Inc. and/or its subsidiaries.
# SPDX-License-Identifier: BSD-3-Clause
# ---------------------------------------------------------------------

# https://github.com/quic/ai-hub-models/blob/main/qai_hub_models/utils/camera_capture.py

import sys
from collections.abc import Callable

import cv2
import numpy as np

from qai_hub_models.models.mediapipe_hand_gesture.app import MediaPipeHandGestureApp

ESCAPE_KEY_ID = 27

def capture_and_display_processed_frames(
    app: MediaPipeHandGestureApp,
    processFrame: Callable[[np.ndarray], np.ndarray],
    # processFrame: FrameProcessor
    window_display_name: str,
    cap_device: int = 0,
    preview: bool = False
) -> None:

    """
    Capture frames from the given input camera device, run them through
    the frame processor, and display the outputs in a window with the given name.

    User should press Esc to exit.

    Inputs:
        processFrame: Callable[[np.ndarray], np.ndarray]
            Processes frames.
            Input and output are numpy arrays of shape (H W C) with RGB channel layout and dtype uint8 / byte.
        window_display_name: str
            Name of the window used to display frames.
        cap_device: int
            Identifier for the camera to use to capture frames.
    """

    if preview:
        cv2.namedWindow(window_display_name)

    capture = cv2.VideoCapture(cap_device)
    if not capture.isOpened():
        raise ValueError("Unable to open video capture.")

    frame_count = 0
    has_frame, frame = capture.read()
    while has_frame:
        assert isinstance(frame, np.ndarray)

        frame_count = frame_count + 1

        processed_frame = processFrame(app,frame)

        gui_close = False

        if preview:
            cv2.imshow(window_display_name, processed_frame) # send to preview

            # detect if user closes GUI window (https://stackoverflow.com/a/45564409)
            gui_close = cv2.getWindowProperty(window_display_name, cv2.WND_PROP_VISIBLE) < 1

        # or hits escape key
        key = cv2.waitKey(1)
        escape_close = key == ESCAPE_KEY_ID

        if escape_close or gui_close:
            break

        has_frame, frame = capture.read()

    capture.release()