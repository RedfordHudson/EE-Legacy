# import importlib
# import Processes.common
# importlib.reload(Processes.common)

from Processes.common import *

import traceback

AUDIO_BUFFER_SIZE = 4096
SAMPLE_RATE = 48000

import bpy

SYNC_BUFFER = 5

class Sychronizer(Loggable):
    def __init__(self,config_level=LogLevel.INTERPRETED):
        super().__init__(config_level=config_level)

        self.cycles_since_sync = 0

    def logError(self,m):
        self.log(m,
                msg_type=MsgType.ERROR,
                log_level=LogLevel.DEBUG)

    def setup(self):
        pass

    def startPlayback(self,start=True):

        #stop animation
        bpy.ops.screen.animation_cancel(restore_frame=False) 
        
        if start:
            self.log('Starting Playback',
                     msg_type=MsgType.ACTING,
                     log_level=LogLevel.INTERPRETED)
                
            # Set the current frame to the start frame of the scene
            bpy.context.scene.frame_set(bpy.context.scene.frame_start)

            # Start animation playback
            bpy.ops.screen.animation_play()

        else:
            self.log('Stopping Playback',
                     msg_type=MsgType.ACTING,
                     log_level=LogLevel.INTERPRETED)

    @staticmethod
    def set_FPS(fps):
        bpy.context.scene.render.fps = fps

    @staticmethod
    def set_frame(frame):
        bpy.context.scene.frame_set(frame)

    def synchronize_to_samples(self,samples):

        BLENDER_CYCLES = 2

        # positive -> video plays earlier
        ARTIFICIAL_BOOST = .1

        reaper_phase = (samples/SAMPLE_RATE + ARTIFICIAL_BOOST) % 1

        # (1,60] ?
        blender_frame = bpy.context.scene.frame_current-1
        blender_fps = bpy.context.scene.render.fps
        blender_phase = blender_frame/blender_fps % 1

        delta = reaper_phase - blender_phase
        frame_delta = delta * blender_fps
        
        THRESHOLD = .1
        
        self.log(f'Reaper: {samples},{reaper_phase:.2f} | Blender: {blender_frame},{blender_phase:.2f} | Delta: {frame_delta:.0f},{delta:.2f}',
                    msg_type=MsgType.INFO,
                    log_level=LogLevel.VERBOSE)
        
        if delta > THRESHOLD:
            if self.cycles_since_sync >= SYNC_BUFFER:
                self.cycles_since_sync = 0

                
                CORRECTION_FACTOR = .2


                # give blender playback a boost forward
                LAG_OFFSET = 2
                smoothed_frame_delta = CORRECTION_FACTOR*frame_delta - LAG_OFFSET
                BLENDER_MAX_FRAMES = BLENDER_CYCLES * blender_fps

                new_frame = int(blender_frame - smoothed_frame_delta) % BLENDER_MAX_FRAMES
                
                self.log(f'Adjusting frame from: {blender_frame} | back by: {smoothed_frame_delta:.2f} | to: {new_frame}',
                        msg_type=MsgType.ACTING,
                        log_level=LogLevel.INTERPRETED)
                
                Sychronizer.set_frame(new_frame)
            else:
                self.cycles_since_sync += 1
        
    def sendMessage(self,payload):
        if '/play' in payload:
            start = payload['/play'][0]
            self.startPlayback(start=start)

        elif '/samples' in payload:
            samples = payload['/samples'][0]
            self.synchronize_to_samples(samples)

        

        # NEED GARBAGE COLLECTION!
        # STALE THREADS ARE FUCKING UP FLOW
            