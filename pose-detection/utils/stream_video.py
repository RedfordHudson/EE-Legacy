import pyvirtualcam
import numpy as np
import cv2

# --- Initialize global resources ---
# Configure your virtual camera
CAM_WIDTH, CAM_HEIGHT, CAM_FPS = 640, 480, 30
cam = pyvirtualcam.Camera(width=CAM_WIDTH, height=CAM_HEIGHT, fps=CAM_FPS, print_fps=False)


# --- Function 1: Stream a video frame to the virtual camera ---
def streamVideo(frame: np.ndarray):
    """
    Sends an RGB frame (numpy array) to the virtual camera.

    Args:
        frame: numpy array (H x W x 3), dtype=uint8, RGB or BGR
    """
    # Convert from BGR (OpenCV default) to RGB if needed
    if frame.shape[-1] == 3:
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    else:
        raise ValueError("Expected a 3-channel frame")

    # Resize if frame size doesn't match camera
    if frame_rgb.shape[0:2] != (CAM_HEIGHT, CAM_WIDTH):
        frame_rgb = cv2.resize(frame_rgb, (CAM_WIDTH, CAM_HEIGHT))

    cam.send(frame_rgb)
    cam.sleep_until_next_frame()


# --- Example usage ---
if __name__ == "__main__":
    # Dummy frame (gray background)
    dummy_frame = np.full((CAM_HEIGHT, CAM_WIDTH, 3), 128, dtype=np.uint8)

    streamVideo(dummy_frame)
