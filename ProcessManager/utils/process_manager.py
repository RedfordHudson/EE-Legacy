import subprocess, os, psutil, pathlib


if os.name == 'nt':  # Windows
    DIR = pathlib.Path('~/Desktop/Projects/Embryologic Engine').expanduser().resolve()
else:  # Unix/Linux/Mac
    DIR = pathlib.Path('~/Desktop/Embryologic Engine').expanduser().resolve()
    

# file readers

def getPath(name):
    return DIR / f'Processes/{name}.py'

def listProcessScripts():
    scripts = os.listdir(DIR / 'Processes')
    return [s.split('.')[0] for s in scripts if '.py' in s]

# process lifecycle operators

def start_detached_subprocess(script_path):
    """
    Start a subprocess detached from the parent process.
    :param command: List of command arguments to execute (e.g., ['python', 'script.py']).
    """
    cmd = ['python', '-u', script_path]

    if os.name == 'nt':  # Windows
        DETACHED_PROCESS = 0x00000008
        process = subprocess.Popen(cmd, creationflags=DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
    else:  # Unix/Linux/Mac
        process = subprocess.Popen(cmd, start_new_session=True)
    
    print(f"Started subprocess with PID: {process.pid}")
    return process.pid

def get_process_status(pid):
    """
    Gets the status of a subprocess by PID.
    
    Args:
        pid (int): The PID of the subprocess.
    
    Returns:
        str: The status of the subprocess ('running', 'stopped', etc.)
    """
    try:
        # Check if the process exists and get its status
        process = psutil.Process(pid)
        return process.status()  # Returns 'running', 'sleeping', etc.
    except psutil.NoSuchProcess:
        # Process no longer exists
        return 'stopped'
    except Exception as e:
        print(f"Error getting process status: {e}")
        return 'unknown'

def stop_process_by_pid(pid):
    """
    Stops a subprocess by PID.
    
    Args:
        pid (int): The PID of the subprocess.
    """
    try:
        process = psutil.Process(pid)
        process.terminate()  # Send SIGTERM to the process
        print(f"Process with PID {pid} terminated.")
    except psutil.NoSuchProcess:
        print(f"Process with PID {pid} does not exist.")
    except Exception as e:
        print(f"Error stopping process: {e}")

# process sensors

def getProcesses():
    return psutil.process_iter(attrs=['pid', 'name', 'cmdline'])
    # return [p for p in psutil.process_iter(attrs=['pid', 'name', 'cmdline']) if p.info['name'] in ['python', 'python.exe', 'python3']]

def getValidProcesses():

    matching_processes = []

    for process in getProcesses():
        try:

            # 1. is python process
            if process.info['name'] not in ['python', 'python.exe', 'python3']:
                continue

            # 2. has valid cmdline
            cmdline = process.info['cmdline']
            if not cmdline:
                continue

            # 3. was started via python call
            if not cmdline[0] == 'python':
                continue

            control_unit = {
                'pid': process.info['pid'],
                'cmdline': cmdline
            }

            matching_processes.append(control_unit)

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass

    return matching_processes

def getPIDSforProcess(processes_to_check):

    matching_processes = {n:[] for n in processes_to_check}
    
    for process in getValidProcesses():
        pid,cmdline = process.values()
        for n in processes_to_check:
            name = f'{n}.py'
            if any(name in arg for arg in cmdline):
                matching_processes[n].append(pid)

    return matching_processes

def infuseProcessState(graph_data):
    processes_to_check = {n.replace(' ','_') for n in graph_data['nodes'].keys()}

    available_processes = set(listProcessScripts())

    nodes_status = {
        n:{
            'is_available':n in available_processes,
            'online':False,
            'pids':[]
        }
        for n in processes_to_check
    }
    
    processes_to_check = processes_to_check.intersection(available_processes)
    for n,pids in getPIDSforProcess(processes_to_check).items():
        nodes_status[n]['pids'] = pids

        if len(pids):
            nodes_status[n]['online'] = True

    for n,data in nodes_status.items():
        graph_data['nodes'][n.replace('_',' ')] |= data

    return graph_data