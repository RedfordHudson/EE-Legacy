# import pandas as pd
import plotly.express as px

def generateTimeSeries(memory,address,metrics):

    if not len(metrics):
        return None
    
    df = memory.getWindow()

    data = df[[f'{address}.{m}' for m in metrics]].fillna(0)
    
    fig = px.line(data, title=f'{address}: {', '.join(metrics)}')
    
    return fig
