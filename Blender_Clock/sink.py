# import pip
# pip.main(['install', 'python-osc'])

import sys, os, importlib, pathlib

# clear terminal screen
os.system('cls')
    
# import custom libs
path_to_lib = pathlib.Path('~/Desktop/Embryologic Engine').expanduser().resolve()
sys.path.append(str(path_to_lib))

import Blender_Clock.geom_synchronizer as geom_synchronizer
importlib.reload(geom_synchronizer)

system = geom_synchronizer.Sychronizer()

import Blender_Clock.osc as osc_receiver
importlib.reload(osc_receiver)

mw = osc_receiver.Middleware(system)

import Blender_Clock.threader as threader
importlib.reload(threader)

threader.main(mw,start=True)

# NEED GARBAGE COLLECTION!
# STALE THREADS ARE FUCKING UP FLOW