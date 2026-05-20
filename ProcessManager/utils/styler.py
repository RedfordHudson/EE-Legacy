PAGE_STYLE = {
    'backgroundColor': '#231447',
}

BASE_STYLE = {
    'borderWidth':'2px',
    'backgroundColor': '#FFFFFF',
    'borderColor': 'black',
    'borderStyle':'solid',
}

FLEX_PARENT = {
    'display':'flex',
    'flexDirection':'row',
    'justifyContent':'space-between',
    'alignItems':'center'
}

CONTAINER = BASE_STYLE | {
    'height':'400px',
    'width':'100%',
}

HIDDEN_STYLE = CONTAINER | {'display': 'none'}
VISIBLE_STYLE = CONTAINER | {'display': 'block'}

BUTTON = BASE_STYLE | {
    'width':'100px',
    'height':'100px',
}