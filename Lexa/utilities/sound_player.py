# program_b.py
import sys
import sounddevice as sd
import soundfile as sf
import select

samplerate = 44100
blocksize = 1024

stream = None
audio_data = None
cursor = 0
playing = False

def audio_callback(outdata, frames, time, status):
    global cursor, playing

    if not playing or audio_data is None:
        outdata.fill(0)
        return

    chunk = audio_data[cursor:cursor+frames]

    if len(chunk) < frames:
        outdata[:len(chunk)] = chunk
        outdata[len(chunk):].fill(0)
        playing = False
        print("[B → A] DONE", flush=True)
    else:
        outdata[:] = chunk

    cursor += frames

def start_play(filepath):
    global audio_data, cursor, playing, stream

    stop_play()


    try:

        # print(f'------{filepath}-----')
        audio_data, sr = sf.read(filepath, dtype="float32")
    except Exception as e:
        print(f'[sound_player.py] couldnt read {filepath}')
        raise Exception(e)
    if audio_data.ndim == 1:
        audio_data = audio_data[:, None]

    cursor = 0
    playing = True

    stream = sd.OutputStream(
        samplerate=sr,
        channels=audio_data.shape[1],
        callback=audio_callback,
        blocksize=blocksize,
    )
    stream.start()

def stop_play():
    global playing, stream
    playing = False
    if stream:
        stream.stop()
        stream.close()
        stream = None

print("[B] Ready", flush=True)

# ---------- MAIN LOOP ----------
while True:
    # non-blocking stdin poll
    if select.select([sys.stdin], [], [], 0)[0]:
        line = sys.stdin.readline()
        if not line:
            break

        cmd = line.strip().split(" ", 1)

        if cmd[0] == "PLAY":
            start_play(cmd[1])

        elif cmd[0] == "STOP":
            stop_play()

    sd.sleep(10)
