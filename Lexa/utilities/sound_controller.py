# program_a.py
import subprocess
import select
import sys
import time

class SoundController:
    def __init__(self):
        pass

    def connect(self):

        self.sound_player = subprocess.Popen(
            ["python3", "utilities/sound_player.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1
        )

    def send(self,cmd):
        # print(f"[A → B] {cmd}")
        self.sound_player.stdin.write(cmd + "\n")
        self.sound_player.stdin.flush()

    def play(self,path):
        self.send(f"PLAY {path}")

    def isFinished(self):

        readable, _, _ = select.select([self.sound_player.stdout], [], [], 0.1)
        
        if readable:
            line = self.sound_player.stdout.readline().strip()
            # print(f"[B → A] {line}")

            if line == "DONE" or 'DONE' in line:
                # print("[A] B finished playback")
                return True

            # elif line.startswith("INTERRUPT"):
            #     _, new_file = line.split(" ", 1)
                print("[A] INTERRUPTED by B")
            #     self.send(f"PLAY {new_file}")

        return False

    def interrupt(self,path):
        
        self.send("STOP")
        time.sleep(.01)
        self.play(path)

    def stream(self):

        self.play('media/sound/moaning/1.mp3')

        start = time.time()

        interruptable = True

        while True:

            self.isFinished()

            time.sleep(0.1)

            if interruptable and time.time() - start > 3:

                # Example: A interrupts B after 3 seconds
                print("[A] Interrupting B")
                self.interrupt('media/sound/alert.mp3')
                
                interruptable = False

if __name__=='__main__':
    sc = SoundController()
    sc.connect()
    sc.stream()