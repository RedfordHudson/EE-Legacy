
# GRAPH GENERATOR

def getAbsoluteSources(graph):
    edges = graph['edges']

    sources = {e['source'] for e in edges}
    sinks = {e['sink'] for e in edges}

    # absolute sources
    absolute_sources = {n for n in sources if n not in sinks}
    return absolute_sources

def getRoots(graph):
    nodes = {node:data|{'index':i} for i,(node,data) in enumerate(graph['nodes'].items())}

    return ','.join([f'[id="{nodes[n]['index']}"]' for n in getAbsoluteSources(graph)])

def getAddresses(graph):
    addresses = [e['address'] for e in graph['edges']]
    return [a for a in addresses if a]

def constructLayout(layout_type,graph_data):
    layout = {
        'name':layout_type,
        # 'animate':True,
        'directed':True
    }

    if layout_type == 'breadthfirst':
        layout['roots'] = getRoots(graph_data)

    return layout

def generateGraph(graph_data):
    
    cyto_nodes = []

    nodes = {node:data|{'index':i} for i,(node,data) in enumerate(graph_data['nodes'].items())}

    for name,node in nodes.items():

        index = str(node['index'])

        status = 'grey'

        if 'is_available' in node and not node['is_available']:
            status = 'black'
        elif 'online' in node and node['online']:
            status = 'green'

        data = {
            'id':index,
            'label':name.title(),
            'pids':node['pids'] if 'pids' in node else [],
            'online':node['online'] if 'online' in node else False,
            'available':node['is_available']
        }

        styling = {
            'backgroundColor':status,
            'borderColor':'white',
            'borderWidth':0,
        }

        cyto_node = {
            'data':data | styling
        }

        cyto_nodes.append(cyto_node)
        
    cyto_edges = []

    for edge in graph_data['edges']:

        source = nodes[edge['source']]
        sink = nodes[edge['sink']]

        status = 'grey'
        if 'receiving' in edge and edge['receiving']:
            status = 'blue'

        cyto_edge = {
            'data':{
                'source':str(source['index']),
                'target':str(sink['index']),
                'lineColor':status,
                'address':edge['address']
            }
        }

        cyto_edges.append(cyto_edge)
        
    return cyto_nodes + cyto_edges

def showNodeOnline(graph_data,node,online=True):
    graph_data['nodes'][node]['online'] = online

    return graph_data

def showEdgeReceiving(graph_data,address,receiving_signal=True):
    edge_index = next((i for i, e in enumerate(graph_data['edges']) if e['address'] == address), None)

    graph_data['edges'][edge_index]['receiving'] = receiving_signal

    return graph_data

def showEdgesReceiving(graph_data,signals):
    for i in range(len(graph_data['edges'])):
        e = graph_data['edges'][i]
        address = e['address']

        try:
            receiving_signal = signals[address]['receiving_signal']
            graph_data['edges'][i]['receiving'] = receiving_signal
        except:
            # signals doesn't have address
            pass
    
    return graph_data

def generateStyles():
    stylesheet = [
        # General node style
        {
            'selector': 'node',
            'style': {key:f'data({key})' for key in 
                        ['label','backgroundColor','borderColor','borderWidth']} | {
                # 'width':'mapData(degree,0,2,25,75)',
                # 'height':'mapData(degree,0,2,25,75)'
            }
        },
        # General edge style
        {
            'selector': 'edge',
            'style': {key:f'data({key})' for key in 
                        ['lineColor']} | {
                'width': 3,
                # Key properties for arrows:
                'curveStyle': 'bezier',  # Must be 'bezier', 'straight', etc. (not 'haystack')
                'targetArrowColor': 'data(lineColor)',
                'targetArrowShape': 'triangle' # Other shapes available (e.g., 'tee', 'circle')
            }
        }
    ]

    return stylesheet
