import sys, pathlib, os
PROJECT_PATH = 'Projects/Embryologic Engine' if os.name == 'nt' else 'Embryologic Engine'
path_to_lib = pathlib.Path(f'~/Desktop').expanduser().resolve() / PROJECT_PATH
sys.path.append(str(path_to_lib))
from Processes.common import *

from hand_sensor_qai import Hand_Sensor_QAI

import numpy as np
import torch
from typing import cast
from qai_hub_models.utils.image_processing import app_to_net_image_inputs

class Hand_Sensor_Refactored(Hand_Sensor_QAI):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)

    @staticmethod
    def parseLandmarks(landmarks):

        # 1. isolate (x,y) columns
        landmarks = landmarks[0,:,:2]

        # 2. tensor -> numpy
        landmarks = landmarks.numpy()

        # 3. isolate indices: [ 4,  8, 12, 16, 20] -> finger tips
        landmarks = landmarks[4::4]

        # 4. map to finger
        fingers = ['thumb','pointer','middle','ring','pinkie']
        mapped_landmarks = {finger:coord.tolist() for finger,coord in zip(fingers,landmarks)}

        return mapped_landmarks

    @staticmethod
    def extractLandmarks(result):

        (
            batched_selected_boxes,
            batched_selected_keypoints,
            batched_roi_4corners,
            *landmarks_out,
        ) = result

        landmarks = landmarks_out[0][0]

        if landmarks.shape == torch.Size([0]):
            return None
        else:
            return Hand_Sensor_Refactored.parseLandmarks(landmarks)
    
    @staticmethod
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
    
    @staticmethod
    def frame_to_landmarks(app,frame):

        # 1. mirror frame
        frame = Hand_Sensor_QAI.mirror_frame(frame)

        # 2. extract landmarks
        result = app.predict_landmarks_from_image(frame,raw_output=True)

        # 3. overlay landmarks onto frame
        overlayed_frame = Hand_Sensor_Refactored.drawLandmarks(app, frame, result)

        # 4. isolate target landmarks
        landmarks = Hand_Sensor_Refactored.extractLandmarks(result)

        return overlayed_frame,landmarks
    
    def callback(self,app,frame):
        
        overlayed_frame,landmarks = Hand_Sensor_Refactored.frame_to_landmarks(app,frame)
        if landmarks:
            self.log(f'Extracted landmarks: {landmarks}')
        
        # virtual cam
        # streamVideo(frame)

        return overlayed_frame

if __name__ == '__main__':
    configureZMQClient(Hand_Sensor_Refactored,3).launch()