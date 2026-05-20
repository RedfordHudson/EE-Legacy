import os

GRAPH_DIR = 'graphs'

def getGraphs():
    return [{'label':f.split('.')[0].replace('_',' ').title(),
             'value':f}
               for f in os.listdir(GRAPH_DIR)]

import json


def loadJSON(selected_graph):
    return json.load(open(f'{GRAPH_DIR}/{selected_graph}','r',encoding='utf-8'))

def saveGraphData(graph_data,selected_graph):
    with open(f'{GRAPH_DIR}/{selected_graph}', 'w') as json_file:
        # Use json.dump() to write the data to the file
        json.dump(graph_data, json_file, indent=4)

def rename(selected_graph,new_name):
    os.rename(f'{GRAPH_DIR}/{selected_graph}',f'{GRAPH_DIR}/{new_name}')

def deleteGraph(selected_graph):
    os.remove(f'{GRAPH_DIR}/{selected_graph}')