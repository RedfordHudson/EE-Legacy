# https://github.com/quic/ai-hub-models/blob/main/qai_hub_models/models/mediapipe_pose/demo.py


import numpy as np
from PIL import Image

from qai_hub_models.models.mediapipe_pose.app import MediaPipePoseApp
from qai_hub_models.models.mediapipe_pose.model import (
    MODEL_ASSET_VERSION,
    MODEL_ID,
    MediaPipePose,
)
from qai_hub_models.utils.args import (
    add_output_dir_arg,
    demo_model_components_from_cli_args,
    get_model_cli_parser,
    get_on_device_demo_parser,
    validate_on_device_demo_args,
)
from qai_hub_models.utils.asset_loaders import CachedWebModelAsset, load_image
from qai_hub_models.utils.display import display_or_save_image
from qai_hub_models.utils.evaluate import EvalMode

# from qai_hub_models.utils.camera_capture import capture_and_display_processed_frames
from utils.camera_capture import capture_and_display_processed_frames

INPUT_IMAGE_ADDRESS = CachedWebModelAsset.from_asset_store(
    MODEL_ID, MODEL_ASSET_VERSION, "pose.jpeg"
)


def handleParser(model_cls):
    # Demo parameters
    parser = get_model_cli_parser(model_cls)
    parser.add_argument(
        "--image",
        type=str,
        required=False,
        help="image file path or URL. Image spatial dimensions (x and y) must be multiples",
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
        default=0.75,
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

    is_test = None
    
    args = parser.parse_args([] if is_test else None)
    validate_on_device_demo_args(args, MODEL_ID)

    if is_test:
        args.image = INPUT_IMAGE_ADDRESS

    return args

def loadModel(model_cls,args):

    torch_model = model_cls.from_pretrained()
    if args.eval_mode == EvalMode.ON_DEVICE:
        if args.hub_model_id:
            detector, landmark_detector = demo_model_components_from_cli_args(
                MediaPipePose, MODEL_ID, args
            )
        else:
            raise ValueError(
                "If running this demo with on device, must supply hub_model_id."
            )
    else:
        detector = torch_model.pose_detector
        landmark_detector = torch_model.pose_landmark_detector

    return torch_model,detector,landmark_detector

def loadApp(torch_model,detector,landmark_detector):

    # Load app
    app = MediaPipePoseApp(
        detector,  # type: ignore
        landmark_detector,  # type: ignore
        torch_model.pose_detector.anchors,
        torch_model.pose_detector.get_input_spec(),
        torch_model.pose_landmark_detector.get_input_spec(),
    )
    print("Model and App Loaded")

    return app

class PoseDetector:
    def __init__(self,model_cls: type[MediaPipePose] = MediaPipePose):
        self.args = handleParser(model_cls)
        torch_model,detector,landmark_detector = loadModel(model_cls,self.args)
        self.app = loadApp(torch_model,detector,landmark_detector)

    def stream(self,func,preview=False):

        capture_and_display_processed_frames(
            self.app, func, "QAIHM Mediapipe Pose Demo", self.args.camera, preview
        )