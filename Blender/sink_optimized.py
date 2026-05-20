import sys, os, importlib, pathlib

# clear console
if os.name == 'nt':  # Windows
    os.system('cls')
    path_to_expand = '~/Desktop/Projects/Embryologic Engine'
else:
    os.system('clear')
    path_to_expand = '~/Desktop/Embryologic Engine'

# import custom libs
path_to_lib = pathlib.Path(path_to_expand).expanduser().resolve()
sys.path.append(str(path_to_lib))

import Blender.midi_visualizer_optimized as mv
importlib.reload(mv)

system = mv.MIDI_Visualizer()
system.setup()

import Processes.rtmidi_receiver_optimized as bmw
importlib.reload(bmw)

bmw.main(system,start=True)

#ls = bmw.LogStreamer()
#bmw.main(ls,start=True)