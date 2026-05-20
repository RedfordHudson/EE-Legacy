# ---------------------------------------------------------------------
# Copyright (c) 2025 Qualcomm Technologies, Inc. and/or its subsidiaries.
# SPDX-License-Identifier: BSD-3-Clause
# ---------------------------------------------------------------------

from qai_hub_models.utils.image_processing import app_to_net_image_inputs
from utils.setup import PoseDetector
# from utils.stream_osc import streamKeypoints
from utils.stream_video import streamVideo

from typing import cast
import numpy as np

def log(msg):
    print(f'[PoseDetector] {msg}')

def processFrame_QAI(app,frame) -> None:
    
    # mirror frame
    frame = np.ascontiguousarray(frame[:, ::-1, ::-1])

    # process & show frame
    predictions = app.predict_landmarks_from_image(frame)
    processed_frame = cast(np.ndarray, predictions[0])

    return processed_frame

# ==========================

def drawLandmarks(app,frame,result):
    
    NHWC_int_numpy_frames, NCHW_fp32_torch_frames = app_to_net_image_inputs(
        frame
    )

    (
        batched_selected_boxes,
        batched_selected_keypoints,
        batched_roi_4corners,
        *landmarks_out,
    ) = result
    
    app._draw_predictions(
        NHWC_int_numpy_frames,
        batched_selected_boxes,
        batched_selected_keypoints,
        batched_roi_4corners,
        *landmarks_out,
    )

    processed_frame = cast(np.ndarray, NHWC_int_numpy_frames[0])
    processed_frame = processed_frame[:, :, ::-1]

    return processed_frame

import torch

def extractLandmarks(landmarks):
    landmarks = landmarks[0][0]

    left,right = None,None
    
    if landmarks.shape == torch.Size([0]):
        pass
    elif landmarks.shape == torch.Size([1, 25, 4]):
        landmarks_extracted = landmarks[0,15:17,:2]
        right,left = landmarks_extracted
    else:
        left,right = 'wtf','wtf'
        
    return {
        'left':left,
        'right':right
    }


def logAll(result):
    
    (
        batched_selected_boxes,
        batched_selected_keypoints,
        batched_roi_4corners,
        *landmarks_out,
    ) = result
    
    log(f'''
    boxes: {batched_selected_boxes}

    keypoints: {batched_selected_keypoints}

    corners: {batched_roi_4corners}

    landmarks: {landmarks_out}

    ==============================ict
    ''')

def processFrame_Redford(app,frame) -> None:
    
    # mirror frame
    frame = np.ascontiguousarray(frame[:, ::-1, ::-1])

    # predict landmarks
    result = app.predict_landmarks_from_image(frame,raw_output=True)
    # logAll(result)

    (
        batched_selected_boxes,
        batched_selected_keypoints,
        batched_roi_4corners,
        *landmarks_out,
    ) = result

    landmarks = extractLandmarks(landmarks_out)
    left = landmarks['left']
    if left != None:
        # log(left)
    
        # streamKeypoints(landmarks)
        print(landmarks)
    
    # frame = drawLandmarks(app, frame, result)
    streamVideo(frame)

    return frame

# ===================

# import argparse
import sys


def main():

    # "detect_pose.py -q --quantize w8a8" -> use default QAI settings
    # "detect_pose.py --score-threshold 1"

    # parser = argparse.ArgumentParser()
    # parser.add_argument('-q', action='store_true', help='Enable preview mode')
    # args = parser.parse_args()

    qai = False
    if len(sys.argv) > 1 and sys.argv[1] == '-q':
        qai = True
        sys.argv = sys.argv[:1]

    use_func_str = 'QAI' if qai else 'Redford'
    func = processFrame_QAI if qai else processFrame_Redford
    log(f'Using Function: {use_func_str}')

    poseDetector = PoseDetector()

    log('Beginning Stream; Use Ctrl+C in your terminal to exit.')
    poseDetector.stream(func,preview=True)

if __name__ == "__main__":
    main()