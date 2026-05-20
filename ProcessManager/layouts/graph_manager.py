from dash import html, dcc
import dash_cytoscape as cyto
import dash_bootstrap_components as dbc

from utils.graph_manager import *
from utils.styler import *

GRAPH = cyto.Cytoscape(
    style=CONTAINER,
    id='cytoscape',
    elements={},
    stylesheet=generateStyles(),
    layout={'name':'breadthfirst'}
)


GRAPH_FRAME = html.Div(
    id='graph_frame',
    style=BASE_STYLE | {
        'width':'60%',
    },
    children=[
        GRAPH,
    ] + [
        dcc.Store(id=name)
        for name in ['source_graph_data','graph_data']
    ]
)