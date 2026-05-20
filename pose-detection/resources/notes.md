https://github.com/quic/ai-hub-models/blob/main/qai_hub_models/models/mediapipe_pose/demo.py

python -m qai_hub_models.models.mediapipe_pose.demo --quantize w8a8

qai_hub_models/utils/camera_capture.py > predict_landmarks_from_image()

qai_hub_models/models/_shared/mediapipe/app.py > capture_and_display_processed_frames()

=== [ Terms ]

- NHWC = tensor data layout
    - N = batch size
    - H = height
    - W = width
    - C = channels
    - (1, 480, 640, 3) -> 1 frame | 480 px tall | 640 px wide | 3 color channels (RGB)
- ROI : region of interest
- landmarks = keypoints

MediaPipeApp._run_box_detector