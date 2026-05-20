from utilities.common import *
from utilities.sound_controller import SoundController
from utilities.file_utils import getFiles
import random

class MediaBank:
    def __init__(self):
        self.DIR = 'media/sound'
        self.configureSounds()
        
    def configureSounds(self):
        
        basic_tags = [
            'door_open','door_close','hands_on','hands_off'
        ]

        self.basic_tags = {tag:f'{self.DIR}/{tag}.wav' for tag in basic_tags}

        self.directory_tags = ['exterior/command','exterior/discover','exterior/finish',
                               'interior/constrain/0','interior/constrain/1','interior/open','interior/punish','interior/release',
                               'general/laugh','general/dialog','general/insult']

    def chooseRandomFile(self,dir):
        files = getFiles(dir)
        file = random.choice(files)
        return f'{dir}/{file}'

    def getSound(self,tag):

        if tag in self.basic_tags:
            return self.basic_tags[tag]
        elif tag in self.directory_tags:
            dir = f'{self.DIR}/{tag}'
            return self.chooseRandomFile(dir)
    
from enum import Enum, unique

@unique
class WaitState(Enum):
    READY = 0
    WAITING = 1
    SPEAKING = 2
    SPEAKING_OVERRIDE = 3

    def __bool__(self):
        return self.value != 0
    
    def isSpeaking(self):
        return self.value >= 2
    
class HandState(Enum):
    ON_RESTORED = 0
    ON_STATIC   = 1
    OFF_REMOVED = 2
    OFF_STATIC  = 3

    def stabilize(self):
        # if even -> go to next (odd)
        if self.value % 2 == 0:
            return HandState(self.value + 1)
        return self  # already stabilized

    def rotate(self):
        # ON states -> OFF states, OFF states -> ON states
        if self.value <= 1:
            return HandState(2)  # switch to OFF_REMOVED
        else:
            return HandState(0)  # switch to ON_RESTORED
        
class Emba(Loggable):
    def __init__(self, label, config_level=LogLevel.LOGISTIC):
        super().__init__(label, config_level)

        self.state = {
            'nipple_clamps':True,
            'corset':True,
        }
    
class Lexa(Loggable):
    def __init__(self,config_level=LogLevel.LOGISTIC):

        super().__init__(label='Lexa', 
                         config_level=config_level)
        
        self.DIR_SFX = 'outputs'

        self.sound_controller = SoundController()
        self.hand_state = HandState.OFF_STATIC

        self.media_bank = MediaBank()

        self.map = {
            'open':{},
            'closing':{},
            'closed':{}
        }
        self.current_state = 'open'

        self.wait_state = {
            'state':WaitState.READY,
            'duration':0,
            'time_since':None,
            'callback':None
        }

        self.hands_constrained = True
        self.strikes = -1

    # == [ INFRASTRUCTURE ] ==

    def connect(self):
        self.sound_controller.connect()

    def startWait(self,duration,callback):
        self.wait_state = {
            'state':WaitState.WAITING,
            'duration':duration,
            'time_since':time.time(),
            'callback':callback
        }
        self.log(f'Waiting for {duration}s...',log_level=LogLevel.DEBUG)

    def wait(self):

        # self.log(f'wait_state: {self.wait_state["state"].value}',log_level=LogLevel.DEBUG)

        # 0. READY
        if not self.wait_state['state']:
            return False
        
        # 1. WAITING
        elif self.wait_state['state'] == WaitState.WAITING:

            # FINISHED WAITING
            if time.time() - self.wait_state['time_since'] >= self.wait_state['duration']:
                self.log('Finished waiting',log_level=LogLevel.DEBUG)
                self.wait_state['state'] = WaitState.READY
                self.wait_state['callback']()
        

        # 2. SPEAKING
        # elif self.wait_state['state'] == WaitState.SPEAKING:
        elif self.wait_state['state'].isSpeaking():
            if self.sound_controller.isFinished():
                self.log(f'finished playing SFX',log_level=LogLevel.DEBUG)
                self.wait_state['state'] = WaitState.READY
                self.wait_state['callback']()

        # 3. FINISHED_SPEAKING
        # elif self.wait_state['state'] == WaitState.FINISHED_SPEAKING:
        #     self.wait_state['state'] = WaitState.READY
        #     self.wait_state['callback']()
        
        return True

    def queueSound(self,tag,callback,override=False):
        if self.wait_state['state'] == WaitState.SPEAKING_OVERRIDE:
            return

        self.log(f'queueing SFX {tag}',log_level=LogLevel.DEBUG)
        self.wait_state['callback'] = callback
        self.out_payload['sound'] = {'tag':tag,
                                     'override':override}

    def playSound(self):

        sound = self.out_payload['sound']
        if sound is None:
            return
        
        tag = sound['tag']
        self.log(f'playing SFX {tag}',log_level=LogLevel.DEBUG)

        path = self.media_bank.getSound(tag)
        # FILE EXISTS GUARD
        self.sound_controller.play(path)
        if sound['override']:
            self.wait_state['state'] = WaitState.SPEAKING_OVERRIDE
        else:
            self.wait_state['state'] = WaitState.SPEAKING
    
    def process(self,in_payload):
        
        in_payload = in_payload['payload']
        
        if 'hands_restored' in in_payload:
            # self.hands_on = in_payload['hands_restored']
            self.log(f'hands on: {in_payload['hands_restored']}',log_level=LogLevel.INTERPRETED)
            self.hand_state = self.hand_state.rotate()
        else:
            self.hand_state = self.hand_state.stabilize()

        # self.log(f'hands on: {self.hand_state.value}',log_level=LogLevel.INTERPRETED)

        self.out_payload = {
            'sound':None,
            'speech':None,
            'video':None
        }

        inWaiting = self.wait()

        # self.log(f'0 | {self.current_state} | {self.wait_state}',log_level=LogLevel.DEBUG)

        self.doState(inWaiting)
        # self.log(f'1 | {self.current_state} | {self.wait_state}',log_level=LogLevel.DEBUG)

        self.playSound()
        # self.log(f'2 | {self.current_state} | {self.wait_state}',log_level=LogLevel.DEBUG)

        time.sleep(.1)
        
        return self.out_payload

    def doState(self,inWaiting):
        if self.current_state == 'open':
            if not inWaiting:
                self.openDoor(False)
        elif self.current_state == 'closing':
            return
        elif self.current_state == 'closed':
            # if inWaiting:
            #     return
            if self.wait_state['state'] == WaitState.SPEAKING_OVERRIDE:
                return

            if self.hands_constrained:

                def callback():
                    self.log('finished speaking',log_level=LogLevel.DEBUG)

                    # persist duration
                    duration = self.wait_state['duration']
                    duration -= (time.time() - self.wait_state['time_since'])
                    duration = int(duration)+2
                    self.startWait(duration,
                                callback=self.giveCommandInterior)

                if self.hand_state == HandState.ON_RESTORED:
                    self.log('GOOD',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
                    self.queueSound('hands_on',callback,override=False)

                # hands_restored == False -> any hands removed from keyboard
                # elif self.hand_state == HandState.OFF_REMOVED:
                elif self.hand_state.value >= 2:
                    self.log('BAD',log_level=LogLevel.INTERPRETED,msg_type=MsgType.MAGENTA)
                    self.strikes += 1
                    self.constrainHands()
                    # self.queueSound('hands_off',callback,override=True)
                    
                # elif not inWaiting:
                #     self.queueSound('hands_off',callback,override=True)
    
    # == [ ACTIONS: EXTERIOR ] ==

    def discover(self):

        self.action_count = 0

        def callback():
            self.log(f'discover',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
            self.giveCommandExterior()

        sfx_tag = 'exterior/discover'
        self.queueSound(sfx_tag,callback)

    def giveCommandExterior(self):

        # options = ['command','laugh','insult','picture','finish','dialog']
        options = {
            'command':self.giveCommandExterior,
            'command1':self.giveCommandExterior,
            'command2':self.giveCommandExterior,
            'finish':lambda: self.openDoor(False)
        }

        options |= {'general':lambda: self.takeGeneralAction(interior=True)}

        options_weighted = ['command','command','command','finish','general']

        choice = random.choice(options_weighted)
        self.log(f'exterior command: {choice}',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)

        if choice == 'general':
            options[choice]()
            return

        duration = random.randint(2,10)

        def callback():
            self.startWait(duration,
                            callback=options[choice])
                  

        sfx_tag = f'exterior/{choice}'
        self.queueSound(sfx_tag,callback)

        self.action_count += 1

    def openDoor(self,open=True):

        if open:
            self.current_state = 'open'
            new_state = 'opening'
            sfx_tag = 'door_open'

            # play SFX -> wait for 3 seconds -> close door
            def callback():
                self.log(f'door is open',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
                self.discover()

                # self.startWait(3,
                #                callback=lambda: self.openDoor(open=False))
        else:
            self.current_state = 'closing'
            new_state = 'closing'
            sfx_tag = 'door_close'

            # play SFX -> update state to closed
            def callback():
                self.log(f'door is closed',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)
                self.current_state = 'closed'
                self.strikes = -1
                self.constrainHands()
            

        self.log(f'{new_state.capitalize()} door',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)

        self.out_payload['video'] = {'state_updates':[(0,new_state)]}

        self.queueSound(sfx_tag,callback)

    # == [ ACTIONS: INTERIOR ] ==

    def giveCommandInterior(self):

        if self.hands_constrained:
            options = {
                'release':self.releaseHands
            }
        else:
            options = {
                'constrain':self.constrainHands,
                'open':lambda: self.openDoor(True)
            }

        options |= {'general':lambda: self.takeGeneralAction(interior=True)}

        choice = random.choice(list(options.keys()))
        self.log(f'interior command: {choice}',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)

        # duration = random.randint(2,10)

        # def callback():
        #     self.startWait(duration,
        #                     callback=options[choice])
                  

        # sfx_tag = f'interior/{choice}'
        # self.queueSound(sfx_tag,callback)

        options[choice]()

        # self.action_count += 1

    def punish(self):
        duration = random.randint(2,10)

        def callback():
            self.startWait(duration,
                            callback=self.giveCommandInterior)

        self.queueSound('interior/punish',callback,override=True)

    def releaseHands(self):
        self.hands_constrained = False
        self.strikes = -1

        duration = random.randint(30,120)

        def callback():
            self.startWait(duration,
                            callback=self.giveCommandInterior)

        self.queueSound('interior/release',callback,override=True)

    def constrainHands(self):
        self.hands_constrained = True
        self.log(f'strikes: {self.strikes}',log_level=LogLevel.DEBUG)

        duration = random.randint(15,45)

        if self.strikes <= 1:

            if self.strikes < 0:
                self.strikes += 1

            def callback():
                self.startWait(duration,
                                callback=self.giveCommandInterior)

            dir = f'interior/constrain/{self.strikes}'
            self.queueSound(dir,callback,override=True)
            

        else:
            self.punish()
    
    # == [ EITHER ] ==

    def takeGeneralAction(self,interior=True):
        
        options = ['laugh','insult','dialog']

        choice = random.choice(options)
        self.log(f'general action: {choice}',log_level=LogLevel.INTERPRETED,msg_type=MsgType.ACTING)

        duration = random.randint(1,5)

        if interior:
            def callback():
                self.startWait(duration,
                                callback=self.giveCommandInterior)
        else:
            def callback():
                self.startWait(duration,
                                callback=self.giveCommandExterior)
                  

        sfx_tag = f'general/{choice}'
        self.queueSound(sfx_tag,callback)

        # self.action_count += 1
