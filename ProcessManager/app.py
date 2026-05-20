import dash

# Create Dash app
app = dash.Dash(__name__,assets_folder='./assets/style.css')


from layouts.main import LAYOUT
app.layout = LAYOUT

# Run the Dash app
def run_dash():
    # debug=True -> hot-reloading enabled
    app.run(debug=True, port=8051)
    