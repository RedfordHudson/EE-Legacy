# import pip
# pip.main(['install', 'python-osc'])

import sys, os, importlib, pathlib

# clear terminal screen
os.system('cls')
    
# import custom libs
path_to_lib = pathlib.Path('~/Desktop/Projects/Embryologic Engine').expanduser().resolve()
sys.path.append(str(path_to_lib))

import Blender_OSC_ZMQ.middleware as mw
importlib.reload(mw)

middleware = mw.Middleware_Wrapper()

import Blender_OSC_ZMQ.blender_api as blender_api
importlib.reload(blender_api)

blender_api.main(middleware,start=False)    