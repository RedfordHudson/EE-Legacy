== [PYTHON->VIRMIDI->REAPER] ==

[WORKS] amidi -d -p hw:3,0,0


[WORKS] aseqdump -p 14:0
- midi through

[XX] aseqdump -p 28:0
- virmidi


old computer: device = pulseAudio
new computer: device = jack (default)

SUCCESS RECIPE:
- device = PulseAudio
- MIDI Device = hw:VirMIDI
    - aggregate for all virmidi's?

== [REAPER->VIRMIDI->PYTHON] ==

WORKFLOW:
1. reaper.device = JACK
2. route track to virmidi output
3. enable virmidi MIDI output
4. verify w/ "amidi -d -p hw:3,0,0"
5. start mido port
6. [qpw-graph] manually connect: [red]"REAPER.MIDI Output" -> [red]"Midi-Bridge.RtMidiInClient:RtMidi input"

DEBUGGING TOOLS:
- REAPER: View > Routing Matrix
- ReaControlMIDI (FX)

NOTES:
- probably also works for PYTHON->REAPER
    - red input spawns on a2j node from "a2jmidid -e &"

CONCERNS:
- how to close mido ports?
- closing ports on python doesn't delete the qpw-graph node. just deletes the connection. how to clean up?
- how to automatically wire the connection between reaper output and rtmidi client input?

OTHER CONCERNS:
- REAPER freezes central monitor
- Blender slows down A LOT after each thread cycle; must be some garbage not getting collected
- REAPER-Blender latency: ~1.3 1/8 note