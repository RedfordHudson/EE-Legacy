from common import *

import tkinter as tk

class MousePad(Node):
    def __init__(self, config_level=LogLevel.LOGISTIC) -> None:

        super().__init__(config_level=config_level)
        
        self.sink_port = ZMQ_Sender(address=SENSOR_ADDRESS,
                                    config_level=config_level)
        
        self.setup()
        
    def setup(self):
        
        # Create the main GUI window
        self.root = tk.Tk()
        self.root.title("Virtual Mouse Pad")
        self.root.geometry("400x400")

        # Create a canvas for the mouse pad
        canvas = tk.Canvas(self.root, bg="lightgray", width=400, height=300)
        canvas.pack(pady=10)

        # Bind mouse motion while the left button is held down
        canvas.bind("<B1-Motion>", self.stream_coordinates)  # Left mouse drag

    def connect(self):
        self.sink_port.connect()
        return True

    def stream(self):
        
        # Run the GUI event loop
        self.root.mainloop()

    # Function to log mouse coordinates while the button is held down
    def stream_coordinates(self,event):
        x, y = event.x, event.y
        # print(f"Mouse held at: ({x}, {y})")
        payload = {
            'data':{
                'params':{
                    'x':x,
                    'y':y
                }
            }
        }
        self.sink_port.send(payload)

if __name__ == '__main__':
    configureZMQClient(MousePad).launch()