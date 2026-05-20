from Processes.common import *
import Blender_OSC_ZMQ.blender_api as Blender_API

AUDIO_BUFFER_SIZE = 4096
SAMPLE_RATE = 48000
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
        # bpy.ops.screen.animation_cancel(restore_frame=False) 
        Blender_API.stop_playback()
        
        if start:
            self.log('Starting Playback',
                     msg_type=MsgType.ACTING,
                     log_level=LogLevel.INTERPRETED)
                
            # Set the current frame to the start frame of the scene
            # bpy.context.scene.frame_set(bpy.context.scene.frame_start)
            Blender_API.set_frame()

            Blender_API.start_playback()

        else:
            self.log('Stopping Playback',
                     msg_type=MsgType.ACTING,
                     log_level=LogLevel.INTERPRETED)


    def synchronize_to_samples(self,samples):

        BLENDER_CYCLES = 2

        reaper_phase = samples/SAMPLE_RATE % 1

        # (1,60] ?
        # blender_frame = bpy.context.scene.frame_current-1
        blender_frame = Blender_API.get_frame()

        # offset by 1 b/c starts at 1 not 0
        blender_frame -= 1
        
        # blender_fps = bpy.context.scene.render.fps
        blender_fps = Blender_API.get_FPS()
        blender_phase = blender_frame/blender_fps % 1

        delta = reaper_phase - blender_phase
        frame_delta = delta * blender_fps
        
        THRESHOLD = .2
        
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
                
                Blender_API.set_frame(new_frame)
            else:
                self.cycles_since_sync += 1
        
    def sendPayload(self,payload):
        if '/play' in payload:
            start = payload['/play'][0]
            self.startPlayback(start=start)

        elif '/samples' in payload:
            samples = payload['/samples'][0]
            self.synchronize_to_samples(samples)

        

        # NEED GARBAGE COLLECTION!
        # STALE THREADS ARE FUCKING UP FLOW
            