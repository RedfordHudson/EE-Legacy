import numpy as np
from pythonosc import udp_client

# Configure your OSC client (send to localhost:9000 by default)
osc_client = udp_client.SimpleUDPClient("127.0.0.1", 8002)



# --- Function 2: Stream keypoints to an OSC port ---
def streamKeypoints(keypoints):
    """
    Sends keypoints (list or np.ndarray) to an OSC port.

    Args:
        keypoints: iterable of (x, y[, z]) coordinates or flat list
    """
    data = keypoints['left'].numpy()
    x = data[0] * 220/600
    y = data[1] * -120/500
    data = [y,x]

    # Flatten the keypoints array
    # data = np.array(keypoints).flatten().tolist()
    # data[0] *= 220/600
    # data[1] *= -120/500
    
    # data = [data[1],data[0]]

    print(data)

    # Send as OSC message
    osc_client.send_message("/pose/keypoints", data)


# --- Example usage ---
if __name__ == "__main__":
    # Dummy frame (gray background)

    # Dummy keypoints [(x,y,z), ...]
    dummy_keypoints = [(0.5, 0.2, 0.0), (0.6, 0.4, 0.0)]

    streamKeypoints(dummy_keypoints)
