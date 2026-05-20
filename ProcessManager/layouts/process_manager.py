from dash import html, dcc
import dash_bootstrap_components as dbc

from utils.styler import *

# ====== [ AGGREGATE ] ======

AGGREGATE_PROCESS_MANAGER = html.Div(
    style=BASE_STYLE | FLEX_PARENT,
    children=[
        dcc.Store(id='check_bridge'),
        dcc.Interval(
            id='interval_check',
            interval=2000
        ),
        html.Button(
            id=f'button_check',
            style=BUTTON,
            children=['check']
        )
    ]
)

AGGREGATE = html.Div(
    id='aggregate',
    style=VISIBLE_STYLE,
    children=[
        AGGREGATE_PROCESS_MANAGER,
    ]
)

# ====== [ NODE ] ======

SPECIFIC_PROCESS_MANAGER = html.Div(
    style=BASE_STYLE | FLEX_PARENT,
    children=[
        html.Button(
            id=f'button_{operation}',
            style=BUTTON,
            children=[operation]
        )
        for operation in ['launch','kill']
    ] + [
        dcc.Store(
            id='processes',
            data={
                'relay_node':None
            }
        )
    ]
)

NODE = html.Div(
    id='node',
    style=HIDDEN_STYLE,
    children=[
        SPECIFIC_PROCESS_MANAGER,
    ]
)

# ====== [ EDGE ] ======

TIME_SERIES = dcc.Graph(id='time_series')

SIGNAL_MONITOR = html.Div(
    style=BASE_STYLE,
    children=[
        dcc.Dropdown(
            id='select_metrics',
            style={
                'width':'300px'
            },
            options=[],
            value=None, 
            multi=True,
        ),
        TIME_SERIES,
        dcc.Interval(
            id='interval',
            interval=100
        ),
        dcc.Store(id='update_graph_bridge'),
    ]
)

EDGE = html.Div(
    id='edge',
    style=HIDDEN_STYLE,
    children=[
        SIGNAL_MONITOR,
    ]
)