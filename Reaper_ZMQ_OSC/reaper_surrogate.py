import sys, os, importlib, pathlib

# clear terminal screen
os.system('cls')
    
# import custom libs
path_to_lib = pathlib.Path('~/Desktop/Projects/Embryologic Engine').expanduser().resolve()
sys.path.append(str(path_to_lib))

from Blender_OSC_ZMQ.osc_receiver import OSC_Receiver
from Processes.common import *

receiver = OSC_Receiver(reaper_port=8000,config_level=LogLevel.VERBOSE)

receiver.connect()
receiver.stream()