import cv2
import numpy as np
import random

from utilities.common import LogLevel,MsgType,Node,ZMQ_Receiver,VIDEO_ADDRESS,configureZMQClient
from utilities.file_utils import getFiles

from enum import Enum, unique
import time

SCALAR = 1.5
# DIM = (int(1920/SCALAR),int(1080/SCALAR))
DIM = (int(1920/2),1080)

@unique
class MediaType(Enum):
    IMG = 0
    VID = 1

class MediaLoader:
    def __init__(self):
        self.MEDIA_DIR = 'media/video'

    def loadImg(self,path):
        path = f'{self.MEDIA_DIR}/{path}'
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        img = cv2.resize(img, DIM)
        return img
        # return cv2.imread(path, cv2.IMREAD_COLOR)
    
    def loadVid(self,path):
        path = f'{self.MEDIA_DIR}/{path}'
        cap = cv2.VideoCapture(path)

        if not cap.isOpened():
            raise RuntimeError("Failed to open overlay video")

        frame_vector = []
        # Read all frames into a list
        while True:
            success, frame = cap.read()
            if not success:
                break
            frame_vector.append(frame)

        # Release the video capture object
        cap.release()

        return {'frame_vector':frame_vector,
                'current_frame':0}
    
    def loadMediaBank(self):

        LOCKER_DIR = 'locker_door_filter/slits'

        media_bank = {
            'door_open':self.loadImg(f'{LOCKER_DIR}/open.png'),
            'door_closed':self.loadImg(f'{LOCKER_DIR}/closed.png'),
            'door_transition':self.loadVid(f'{LOCKER_DIR}/door_close_transition.mov'),
            # 'background':self.loadImg('characters/locker.jpg'),
            # 'recording':self.loadImg('recording.png')
        }

        return media_bank

class DynamicLoader:
    def __init__(self):
        pass
        
    @staticmethod
    def loadRandomImg(dir):
        dir = f'media/video/{dir}'
        files = getFiles(dir)
        file = random.choice(files)
        path = f'{dir}/{file}'
        print(f'switching to {path}')
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        return DynamicLoader.letterBoxFitWithPadding(img)

    def letterboxFit(img):
                         
        h, w = img.shape[:2]
        target_w, target_h = DIM

        # Compute crop size that fits target aspect ratio
        target_aspect = target_w / target_h
        img_aspect = w / h

        if img_aspect > target_aspect:
            # Image is wider → crop width
            new_w = int(h * target_aspect)
            x0 = (w - new_w) // 2
            img = img[:, x0:x0 + new_w]
        else:
            # Image is taller → crop height
            new_h = int(w / target_aspect)
            y0 = (h - new_h) // 2
            img = img[y0:y0 + new_h, :]

        # Now safe to resize (only if needed)
        if img.shape[1] != target_w or img.shape[0] != target_h:
            img = cv2.resize(img, DIM, interpolation=cv2.INTER_AREA)

        return img
    
    def letterBoxFitWithPadding(img):

        h, w = img.shape[:2]

        target_w, target_h = DIM
        scale = min(target_w / w, target_h / h) * 0.8  # <— shrink factor (tune)

        new_w = int(w * scale)
        new_h = int(h * scale)

        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

        # Prepare output canvas (gray)
        channels = img.shape[2] if img.ndim == 3 else 1
        gray = 128

        if channels == 4:
            canvas = np.full((target_h, target_w, 4), (gray, gray, gray, 255), dtype=np.uint8)
        else:
            canvas = np.full((target_h, target_w, channels), gray, dtype=np.uint8)

        # Position image: centered horizontally, padded on top
        x0 = (target_w - new_w) // 2
        y0 = target_h - new_h  # all padding above

        canvas[y0:y0 + new_h, x0:x0 + new_w] = img

        return canvas


class Compositor(Node):
    def __init__(self,config_level=LogLevel.LOGISTIC):
        super().__init__(label='Compositor',
                         config_level=config_level)
        
        self.time_since = time.time()
        self.bottom_layer_state = 'scenes'

    def reverseVid(self,vid):
        return {'frame_vector':list(reversed(vid['frame_vector'])),
            'current_frame':0}
    
    def configureLayers(self):

        media_bank = MediaLoader().loadMediaBank()

        LOCKER_LAYER = {
            'name':'locker',
            'states':{
                'open':{
                    'source':media_bank['door_open'],
                    'type':MediaType.IMG
                },
                'closing':{
                    'source':media_bank['door_transition'],
                    'type':MediaType.VID,
                    'downstream':'closed'
                },
                'closed':{
                    'source':media_bank['door_closed'],
                    'type':MediaType.IMG
                },
                'opening':{
                    'source':self.reverseVid(media_bank['door_transition']),
                    'type':MediaType.VID,
                    'downstream':'open',
                },
                # 'recording':{
                #     'source':media_bank['recording'],
                #     'type':MediaType.IMG
                # }
            },
            'current_state':'open'
        }
        
        CHARACTER_LAYER = {
            'name':'character',
            'states':{
                'default':{
                    'source':DynamicLoader.loadRandomImg('characters'),
                    'type':MediaType.IMG
                }
            },
            'current_state':'default',
        }
        
        self.layers = [
            LOCKER_LAYER,
            CHARACTER_LAYER
        ]

    def toggleBottomLayer(self,dir=None):
        if dir is not None:
            self.bottom_layer_state = dir
        self.layers[1]['states']['default']['source'] = DynamicLoader.loadRandomImg(self.bottom_layer_state)
        self.time_since = time.time()

    def sendPayload(self,payload):
        
        self.log(payload,msg_type=MsgType.RECEIVING)

        for layer_index,new_state in payload['state_updates']:
            self.toggleLayer(layer_index,new_state)

    def toggleLayer(self,layer_index,new_state):

        if new_state not in list(self.layers[layer_index]['states'].keys()):
            self.log(f'"{new_state}" not a valid state in layer {layer_index}',log_level=LogLevel.DEBUG,msg_type=MsgType.ERROR)
            return

        self.log(f'Changing layer {layer_index} state to {new_state}',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
        self.layers[layer_index]['current_state'] = new_state

        # reset videos
        media_object = self.layers[layer_index]['states'][new_state]
        if media_object['type'] == MediaType.VID:
            media_object['source']['current_frame'] = 0

        if new_state == 'closed':
            self.toggleBottomLayer('scenes')
        elif new_state == 'opening':
            self.toggleBottomLayer('characters')

    def updateLayerFrame(self,layer_index,new_frame):
        self.layers[layer_index]['current_frame'] = new_frame

    def handleImage(self,layer_index,media_object):
        return media_object['source']

    def handleVideo(self,layer_index,media_object):

        source = media_object['source']
        frame_vector,current_frame = source.values()
        frame_count = len(frame_vector)
        
        frame = frame_vector[current_frame]
        
        # video is finished -> reset frame
        if current_frame + 1 >= frame_count:

            media_object['source']['current_frame'] = 0
            if 'downstream' in media_object:
                self.toggleLayer(layer_index,media_object['downstream'])

        # video is not finished -> progress to next frame
        else:
            media_object['source']['current_frame'] += 1

        return cv2.resize(frame, DIM)

    def processLayer(self,layer_index,layer):

        media_object = layer['states'][layer['current_state']]
        
        if media_object['type'] == MediaType.IMG:
            return self.handleImage(layer_index,media_object)
        elif media_object['type'] == MediaType.VID:
            return self.handleVideo(layer_index,media_object)
        
    @staticmethod
    def stripAlphaChannel(frame):
        
        if frame.shape[2] == 4:
            frame = frame[:, :, :3]  # drop alpha
        
        return frame

    def compositeFrames(self,frames):

        frames = [Compositor.stripAlphaChannel(frame) for frame in frames]

        overlay = frames[0]
        background = frames[1]

        # alpha key
        B, G, R = cv2.split(overlay)
        mask = ((G <= 50) | (G <= R + 20) | (G <= B + 20)).astype(np.uint8)
        mask = mask[:, :, np.newaxis]

        # overlay
        final_frame = (overlay * mask + background * (1 - mask)).astype(np.uint8)

        return final_frame

    def displayFrame(self,frame):
        cv2.imshow("Dynamic Overlay", frame)
    
    def processFrame(self):

        # 1. process frames for each layer
        frames = [self.processLayer(layer_index,layer) for layer_index,layer in enumerate(self.layers)]

        # 2. overlay frames
        frame = self.compositeFrames(frames)

        # 3. display frame
        self.displayFrame(frame)

        if time.time() - self.time_since >= 15:
            self.toggleBottomLayer()

        # 4. ???
        key = cv2.waitKey(30) & 0xFF

    def connect(self):
        self.configureLayers()
        return True

    def releaseVideos(self):
        for layer in self.layers:
            for media_object in list(layer['states'].values()):
                if media_object['type'] == MediaType.VID:
                    overlay_cap,frame_count = media_object['source']
                    overlay_cap.release()

    def close(self):

        # self.running = False
        super().close()

        cv2.destroyAllWindows()
        # self.releaseVideos()

    def stream(self):
        self.connect()

        self.time_since = time.time()

        while self.running:
            self.processFrame()

            
            key = cv2.waitKey(30) & 0xFF
            if key == ord('q'):
                break

        self.close()

class VideoGenerator(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(label='VideoGenerator', 
                         config_level=config_level)

        self.source_port = ZMQ_Receiver(address=VIDEO_ADDRESS, 
                                        label='Video Signal Listener', 
                                        config_level=config_level,
                                        poll_period=.1)
        
        self.sink_port = Compositor(config_level=config_level)

    def connect(self):
        self.source_port.thread()
        self.sink_port.connect()

        return True

    def close(self):
        self.source_port.close()
        self.sink_port.close()

    def act(self):

        payload = self.source_port.query(type='ATOMIC')

        if payload != None:
            self.sink_port.sendPayload(payload['payload'])
            
        self.sink_port.processFrame()

if __name__ == '__main__':
    videoGenerator = configureZMQClient(VideoGenerator)
    videoGenerator.launch()