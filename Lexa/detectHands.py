from pynput import keyboard
import time

from utilities.common import LogLevel,ZMQ_Sender,HANDS_ADDRESS,configureZMQClient

KEY2HAND = {
    # 'left':['Key.left'],
    'left':['`'],
    'right':['Key.right']
}

class HandDetector(ZMQ_Sender):
    def __init__(self,config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(address=HANDS_ADDRESS,label='HandDetector',config_level=config_level)
        
        self.current_keys = set()
        self.FREQUENCY = .1

        self.handsOn = False

    def on_press(self,key):
        """Adds the pressed key to the set."""
        if key not in self.current_keys:
            self.current_keys.add(str(key))

    def on_release(self,key):
        """Removes the released key from the set."""
        try:
            self.current_keys.remove(str(key))
        except KeyError:
            # Sometimes a key release is missed or a key is pressed before the listener starts
            pass
        if key == keyboard.Key.esc:
            # Stop listener when the 'esc' key is released
            # return False
            pass
        
    def handIsActive(self,hand,ck_parsed):
        return any(key in ck_parsed for key in KEY2HAND[hand])

    def convertKeysToHands(self):
        ck_parsed = [key.strip('\'') for key in self.current_keys]

        hands = {hand:self.handIsActive(hand,ck_parsed) for hand in KEY2HAND.keys()}

        return hands
    
    def parseHandState(self,hand_state):
        return all(hand_state.values())
    
    def act(self):

        # You can access the self.current_keys set from the main thread
        # if self.current_keys:
        #     self.log(f"Currently pressed keys: {list(self.current_keys)}")
        # self.log(self.current_keys)

        hand_state = self.convertKeysToHands()

        prev_handsOn = self.handsOn

        self.handsOn = self.parseHandState(hand_state)

        if prev_handsOn != self.handsOn:
            self.send({'hands_restored':self.handsOn})

        time.sleep(self.FREQUENCY)

    # METHOD OVERRIDE
    def stream(self):
        # Start the listener in a separate thread using the 'with' statement for proper context management
        try:
            with keyboard.Listener(on_press=self.on_press, on_release=self.on_release) as listener:

                # self.log("Listener started. Press 'Esc' to exit.")

                while listener.running and self.running:
                    self.act()

            self.log("Exiting main loop")
            self.running = False

        except KeyboardInterrupt:
            # self.log("Exiting main loop")
            # self.running = False
            pass


if __name__ == '__main__':
    handDetector = configureZMQClient(HandDetector)
    handDetector.launch()