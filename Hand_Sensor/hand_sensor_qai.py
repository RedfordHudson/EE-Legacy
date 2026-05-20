# https://github.com/quic/ai-hub-models/blob/main/qai_hub_models/models/mediapipe_hand_gesture/demo.py


import numpy as np
# from PIL import Image

from qai_hub_models.models.mediapipe_hand_gesture.app import MediaPipeHandGestureApp
from qai_hub_models.models.mediapipe_hand_gesture.model import (
    MODEL_ASSET_VERSION,
    MODEL_ID,
    MediaPipeHandGesture,
)
from qai_hub_models.utils.args import (
    add_output_dir_arg,
    demo_model_components_from_cli_args,
    get_model_cli_parser,
    get_on_device_demo_parser,
    model_from_cli_args,
    validate_on_device_demo_args,
)
# from qai_hub_models.utils.asset_loaders import CachedWebModelAsset, load_image
# from qai_hub_models.utils.display import display_or_save_image
from qai_hub_models.utils.evaluate import EvalMode

# from qai_hub_models.utils.camera_capture import capture_and_display_processed_frames
from utils.camera_capture import capture_and_display_processed_frames

# INPUT_IMAGE_ADDRESS = CachedWebModelAsset.from_asset_store(
#     MODEL_ID, MODEL_ASSET_VERSION, "thumbs_up.jpg"
# )

import sys, pathlib, os
PROJECT_PATH = 'Projects/Embryologic Engine' if os.name == 'nt' else 'Embryologic Engine'
path_to_lib = pathlib.Path(f'~/Desktop').expanduser().resolve() / PROJECT_PATH
sys.path.append(str(path_to_lib))
from Processes.common import *

from typing import cast

class Hand_Sensor_QAI(Node):
    def __init__(self,
                 preview=True,
                 model_cls: type[MediaPipeHandGesture] = MediaPipeHandGesture,
                 config_level=LogLevel.LOGISTIC):
        
        super().__init__(config_level=config_level)
        
        self.preview = preview
        self.model_cls = model_cls
            
    def connect(self):
        try:
            self.args = self.handleParser(self.model_cls)
            self.app = self.loadApp(self.model_cls,self.args)

            self.log(f'Connected to MediaPipeHandGestureApp',
                     msg_type=MsgType.SUCCESS,
                     log_level=LogLevel.DEBUG)
            
            return True

        except Exception as e:
            self.log(f'Failed to connect to MediaPipeHandGestureApp | {e}',
                     msg_type=MsgType.ERROR,
                     log_level=LogLevel.DEBUG)
            
            return False

    @staticmethod
    def mirror_frame(frame):
        return np.ascontiguousarray(frame[:, ::-1, ::-1])

    def callback(self,app,frame):
        
        # mirror frame
        frame = Hand_Sensor_QAI.mirror_frame(frame)

        # process & show frame
        predictions = app.predict_landmarks_from_image(frame)
        processed_frame = cast(np.ndarray, predictions[0])

        return processed_frame

    def stream(self):

        capture_and_display_processed_frames(
            self.app, self.callback, "QAIHM Mediapipe Hand Demo", self.args.camera, self.preview
        )

    def handleParser(self,
        model_cls: type[MediaPipeHandGesture], is_test: bool = False
    ) -> None:
            # Demo parameters
        parser = get_model_cli_parser(model_cls)
        parser.add_argument(
            "--image",
            type=str,
            default=None,
            help="image file path or URL",
        )
        parser.add_argument(
            "--camera",
            type=int,
            default=0,
            help="Camera Input ID",
        )
        parser.add_argument(
            "--score-threshold",
            type=float,
            default=0.95,
            help="Score threshold for NonMaximumSuppression",
        )
        parser.add_argument(
            "--iou-threshold",
            type=float,
            default=0.3,
            help="Intersection over Union (IoU) threshold for NonMaximumSuppression",
        )
        add_output_dir_arg(parser)
        get_on_device_demo_parser(parser)

        # print(
        #     "Note: This demo is running through torch, and not meant to be real-time without dedicated ML hardware."
        # )
        # print("Use Ctrl+C in your terminal to exit.")

        args = parser.parse_args([] if is_test else None)
        validate_on_device_demo_args(args, MODEL_ID)
        # if is_test:
        #     args.image = INPUT_IMAGE_ADDRESS

        return args

    def loadApp(self,model_cls,args):

        torch_model = model_from_cli_args(model_cls, args)
        if args.eval_mode == EvalMode.ON_DEVICE:
            palm_detector, landmark_detector, gesture_classifier = (
                demo_model_components_from_cli_args(MediaPipeHandGesture, MODEL_ID, args)
            )
        else:
            palm_detector = torch_model.palm_detector
            landmark_detector = torch_model.hand_landmark_detector
            gesture_classifier = torch_model.gesture_classifier

        # Load app
        app = MediaPipeHandGestureApp(
            palm_detector,  # type: ignore[arg-type]
            landmark_detector,  # type: ignore[arg-type]
            torch_model.palm_detector.anchors,
            torch_model.palm_detector.include_postprocessing,
            torch_model.palm_detector.get_input_spec(),
            torch_model.hand_landmark_detector.get_input_spec(),
            gesture_classifier,  # type: ignore[arg-type]
        )

        return app

if __name__ == '__main__':
    configureZMQClient(Hand_Sensor_QAI).launch()