from dash import html, dcc
import dash_bootstrap_components as dbc

from layouts.process_manager import AGGREGATE,NODE,EDGE
from layouts.graph_manager import GRAPH_FRAME

from utils.styler import *

TABS = ['aggregate','node','edge']

DETAILS_FRAME = html.Div(
    style=BASE_STYLE | {
        'width':'40%',
    },
    children=[
        dcc.Store(id='active_tab'),
        html.P(id='display_tab'),
        dcc.Store(id='selected_element'),
        html.P(id='display_element'),
    ] + [
        # eval(tab.upper()) for tab in TABS
        AGGREGATE,NODE,EDGE
    ]
)

FRAME = html.Div(
    style=FLEX_PARENT,
    children=[
        GRAPH_FRAME,
        DETAILS_FRAME,
    ]
)

LAYOUT = html.Div(
    style = PAGE_STYLE,
    children = [
        FRAME,
        dcc.Store(id='page_load_trigger')
    ]
)
