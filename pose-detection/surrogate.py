from utils.stream_osc import streamVideo, streamKeypoints

def log(msg):
    print(f'[SURROGATE] {msg}')

import time
import math

def main():
    log('Starting')

    while True:
        t = time.time()
        # print(x)
        x = (math.sin(t)+1)/2*600
        y = (math.cos(t)+1)/2*500

        coords = (x,y)
        streamKeypoints(coords)
        time.sleep(.001)

if __name__=='__main__':
    main()