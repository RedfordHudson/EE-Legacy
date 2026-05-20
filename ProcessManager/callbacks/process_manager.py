from dash import Input, Output, State, callback_context, no_update

import pandas as pd
import plotly.express as px

from app import app  # Import the app instance
# from SQL.sql import db

CALLBACKS = [
    'check_button',
    'check_interval',
    'check',
    'launch',
    'kill',
    'interval',
    'set_default_metric',
    'plot'
]

def enableCallbacks():
    for callback in CALLBACKS:
        try:
            exec(f'{callback}()')
        except:
            print(f'ERROR: could not find {callback} callback function')

"""
NOTES

- outputs must be listed before inputs
- functions can be called anything
    - not sure if multiple will conflict if named the same
- don't wrap [Inputs] in brackets if only one

"""

from utils.process_manager import *
# from utils.graph_manager import showNodeOnline,updateNodesStatus

# sometimes doesn't update graph; blocked by interval callback?
def check_button():
    @app.callback(
        Output('check_bridge','data',allow_duplicate=True),
        Input('button_check','n_clicks'),
        prevent_initial_call=True
    )
    def do(n_clicks):
        return n_clicks

def check_interval():
    @app.callback(
        Output('check_bridge','data',allow_duplicate=True),
        Input('interval_check','n_intervals'),
        prevent_initial_call=True
    )
    def do(n_intervals):
        return n_intervals

def check():
    @app.callback(
        Output('graph_data','data',allow_duplicate=True),
        Input('check_bridge','data'),
        State('graph_data','data'),
        prevent_initial_call=True
    )
    def do(_,graph_data):

        if not graph_data:
            return no_update
        graph_data = infuseProcessState(graph_data)

        return graph_data

def launch():
    @app.callback(
        Output('check_bridge','data',allow_duplicate=True),
        Input('button_launch', 'n_clicks'),
        State('selected_element','data'),
        prevent_initial_call=True
    )
    def do(n_clicks,node_data):
        
        node_name = node_data['label'].lower()
        process_name = node_name.replace(' ','_')

        if not node_data['available']:
            print(f'Cannot launch {process_name}; No available script')
            return no_update,no_update
        
        pids = node_data['pids']
        if len(pids):
            print(f'Cannot start {process_name}; already a running instance')
            return no_update,no_update
        
        print(f'Launching Process: {process_name}')
        start_detached_subprocess(getPath(process_name))
        
        # signal check() callback
        return n_clicks

def kill():
    @app.callback(
        Output('check_bridge','data',allow_duplicate=True),
        Input('button_kill', 'n_clicks'),
        State('selected_element','data'),
        prevent_initial_call=True
    )
    def do(n_clicks,node_data):
        
        node_name = node_data['label'].lower()
        process_name = node_name.replace(' ','_')

        pids = node_data['pids']
        if not len(pids):
            print(f'Cannot kill {process_name}; No running instance')
            return no_update,no_update
        
        print(f'Killing Process: {process_name}')
        stop_process_by_pid(pids[0])

        # signal check() callback
        return n_clicks


from utils.graph_manager import showEdgesReceiving,getAddresses
from utils.file_manager import loadJSON
# ADDRESSES = ['GFX','SFX']
ADDRESSES = getAddresses(loadJSON('basic.json'))

from utils.memory import Memory
memory = Memory(addresses=ADDRESSES)

# doesn't work 1st time?
def set_default_metric():
    @app.callback(
        Output('select_metrics','value'),
        Input('active_tab','data'),
        State('selected_element','data'),
    )
    def do(active_tab,selected_edge):
        if active_tab != 'edge':
            return no_update
        
        address = selected_edge['address']
        if not address:
            return []
        
        metrics = memory.getMetricsForAddress(address)
        return metrics

        if not len(metrics):
            selected_metrics = None
        else:
            selected_metrics = metrics[0]

        return selected_metrics

from utils.zmq_layer import Orchestrator

orchestrator = Orchestrator(addresses=ADDRESSES)
orchestrator.connect()

def interval():
    @app.callback(
        Output('graph_data','data',allow_duplicate=True),
        Output('update_graph_bridge','data'),
        Input('interval','n_intervals'),
        State('graph_data','data'),
        prevent_initial_call=True
    )
    def do(n_intervals,graph_data):
        if graph_data == None:
            return no_update,no_update

        signals = orchestrator.readAllSignals()

        new_graph = showEdgesReceiving(graph_data,signals)

        memory.append(signals)
        
        return new_graph,n_intervals
    
from utils.plotter import *

def plot():
    @app.callback(
        Output('select_metrics','options'),
        Output('time_series','figure'),
        Input('update_graph_bridge','data'),
        State('active_tab','data'),
        State('selected_element','data'),
        State('select_metrics','value')
    )
    def do(_notif,active_tab,selected_edge,selected_metrics):
        if active_tab != 'edge':
            return no_update
        
        address = selected_edge['address']
        if not address:
            return no_update

        metrics = memory.getMetricsForAddress(address)

        metrics_to_plot = set(selected_metrics).intersection(set(metrics))

        if not len(metrics_to_plot):
            figure = no_update
        else:
            figure = generateTimeSeries(memory,address,metrics_to_plot)

        return metrics,figure

enableCallbacks()