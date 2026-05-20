import bpy
import importlib
import Blender.common as common
importlib.reload(common)
import numpy as np

C = np.pi/2
# COORD_SCALE = 6
# PIPE_SCALE = .2
# PIPE_DIAMETER = .2
# FRAME_PADDING = .5
# TEXT_PADDING = .5

# BASE_HEIGHT = 1
# STOCK_DIAMETER = .8
# VESSEL_SCALE = 1/1

# DESIGN PRINCIPLE: ONLY INTERACT WITH GEOMETRY NODES
# GEOMETRY NODES = INTERFACE BETWEEN PYTHON AND BLENDER OBJECTS

class Beam:
    def __init__(self,parent):
        self.o = self.generateFlow()
        self.o.parent = parent
        self.enable(False)

    def generateFlow(self):
        
        bpy.ops.mesh.primitive_cylinder_add(depth = 1)
        o = bpy.context.object
        
        for v in o.data.vertices:
            v.co[2]+=o.scale.z/2
        

        common.applyMaterial(o)
        
        common.setDiameter(o,.05)
        # common.animate(o,1)

        return o
    
    def modulate(self,phase):
        # phase = np.arctan2(y,x)
        self.o.rotation_euler.x=(phase*2-1)*-C

        color = (1.0, 1-phase, 0.0, 1.0)
        common.change_object_color(self.o,color)
    
    def enable(self,enable=True):
        self.status = 1 if enable else 0
        self.o.scale.z = self.status

from Processes.common import Loggable,MsgType,LogLevel

MIN,MAX = (53, 84)

def normalize(val):
    return (val-MIN)/(MAX-MIN)

import traceback

class MIDI_Visualizer(Loggable):
    def __init__(self):
        super().__init__(config_level=LogLevel.VERBOSE)

        self.active_notes = {}

    def setup(self):
        # common.reset_canvas()
        common.delete_object_and_children('source')

        self.source = common.generateSphere('source',radius=.1)
        common.link_camera('source')

        self.beams = [Beam(self.source) for _ in range(4)]

    def logError(self,m):
        self.log(m,
                msg_type=MsgType.ERROR,
                log_level=LogLevel.DEBUG)

    def sendPayload(self,payload):

        signal_type = payload['type']

        # disable
        if signal_type in ['reset','flush']:

            if signal_type == 'reset':
                self.log(f'Resetting',
                        log_level=LogLevel.LOGISTIC,
                        msg_type=MsgType.MAGENTA)
            
            for b in self.beams:
                b.enable(False)
                
            return
        
        note_events = payload['data']['midi_notes']
        
        try:
            self.visualizeNotes(note_events)
        except Exception as e:
            # self.logError(e)
            self.logError(traceback.format_exc())
            
    def find_available_beam(self):

        for b in self.beams:
            if b.status == 0:
                return b

    
    def visualizeNotes(self,note_events):

        for note_event in note_events:
            note,is_on = note_event.values()

            # note is active
            if note in self.active_notes:

                # turn note OFF
                if not is_on:
                    attached_beam = self.active_notes[note]
                    attached_beam.enable(False)
                    del self.active_notes[note]

                # turn note ON 
                else:
                    # self.log(f'Beam.{attached_beam} is disabled, but attached to active Note.{note}',
                    self.logError(f'Note.{note} is already active; cannot activate')

            # note is NOT active
            else:

                # turn note ON
                if is_on:

                    # 1. fetch available beam to visualize note
                    attached_beam = self.find_available_beam()
                    if not attached_beam:
                        self.logError(f'No beams available; cannot assign beam to new note')
                        continue

                    # 2. rotate/color beam according to normalized MIDI note value
                    normalized_val = normalize(int(note))
                    attached_beam.modulate(normalized_val)

                    # 3. enable beam visualization by expanding z scale to non-zero value
                    attached_beam.enable(True)

                    # 4. attach via dictionary
                    self.active_notes[note] = attached_beam

                # turn note OFF
                else:
                    self.logError(f'Note.{note} is not active; cannot deactivate')