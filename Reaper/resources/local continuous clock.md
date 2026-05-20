[data-flow]

REAPER transport (authoritative)
        ↓
periodic OSC snapshots
        ↓
client clock re-baselining
        ↓
continuous interpolated timeline



deterministic timeline reconstruction

REAPER transport
        ↓
OSC packets (~10 Hz)
        ↓
local transport model
        ↓
look-ahead scheduler
        ↓
precise event triggers


====


Game engines and AV systems reconstruct clocks exactly this way.

Typical pipeline:

DAW
 ↓
network packets (10–50 Hz)
 ↓
client transport PLL
 ↓
high-resolution event scheduler

[notes]

- samples = canonical transport position

