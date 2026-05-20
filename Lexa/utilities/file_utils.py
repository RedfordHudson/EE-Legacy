import os

def getFiles(dir):
    entries = os.listdir(dir)

    files = [
        entry for entry in entries 
        if os.path.isfile(os.path.join(dir, entry))
    ]

    return files