from dash import Input, Output, State, callback_context, no_update

import pandas as pd
import plotly.express as px

from app import app  # Import the app instance
# from SQL.sql import db

# from plotter import Plotter

CALLBACKS = {
    'on_page_load',
    'propagate_source_to_memory',
    'rehydrate_graph',
    'rehydrate_display',
    'click_page',
    'switch_tab'
}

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

from utils.graph_manager import *
from utils.styler import *
from utils.file_manager import *

def on_page_load():
    # Callback triggered on page load
    @app.callback(    
        Output('active_tab', 'data'),
        Output('source_graph_data', 'data'),
        # Output('check_bridge', 'data'),
        Input('page_load_trigger', 'data')  # Triggered when the page loads
    )
    def do(data):

        source_graph_data = loadJSON('basic.json')

        return 'aggregate',source_graph_data

from utils.process_manager import infuseProcessState

def propagate_source_to_memory():
    @app.callback(
        Output('graph_data','data'),
        Input('source_graph_data','data'),
    )
    def do(graph_data):
        return infuseProcessState(graph_data)

def rehydrate_graph():
    @app.callback(
        [
            Output('cytoscape', 'elements'),
            Output('cytoscape', 'layout'),
            Output('selected_element','data',allow_duplicate=True),
        ],
        Input('graph_data', 'data'),
        State('selected_element','data'),
        State('active_tab','data'),

        prevent_initial_call=True
    )
    def do(graph_data,node_data,active_tab):

        graph = generateGraph(graph_data)
        layout = constructLayout('breadthfirst',graph_data)

        new_node_data = no_update
        if active_tab == 'node':
            node_index = int(node_data['id'])
            new_node_data = graph[node_index]['data']

        return graph,layout,new_node_data

def rehydrate_display():
    @app.callback(
        Output('display_element','children'),
        Input('selected_element','data'),
        State('active_tab','data')
    )
    def do(element_data,active_tab):
        if active_tab == 'node':
            return f"{element_data['label']} | {element_data['pids']}"
            # return f'{element_data}'
        elif active_tab == 'edge':
            return element_data['address']
        else:
            return None


from layouts.main import TABS

def switch_tab():
    @app.callback(
        [Output(tab, 'style') for tab in TABS],
        Output('display_tab','children'),
        Input('active_tab','data')
    )
    def do(active_tab):
        return [VISIBLE_STYLE if tab == active_tab else HIDDEN_STYLE for tab in TABS] + [active_tab.replace('_',' ').title()]

def click_page():
        
    # Callback for page clicks (excluding Cytoscape node clicks)
    @app.callback(
        [
            Output('active_tab', 'data',allow_duplicate=True),
            Output('selected_element','data'),
        ],
        [
            Input('graph_frame', 'n_clicks'),
            Input('cytoscape', 'tapNodeData'),
            Input('cytoscape', 'tapEdgeData')
        ],
        prevent_initial_call=True
    )
    def handle_page_click(n_clicks, node_data, edge_data):

        event = callback_context.triggered[0]['prop_id']

        # CLICK PAGE
        if event == 'graph_frame.n_clicks':
            return [
                'aggregate',
                {},
            ]
        # CLICK NODE
        elif event == 'cytoscape.tapNodeData':
            return [
                'node',
                node_data,
            ]
        # CLICK EDGE
        elif event == 'cytoscape.tapEdgeData':
            return [
                'edge',
                edge_data,
            ]

enableCallbacks()