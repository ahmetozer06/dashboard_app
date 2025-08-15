from dash import Dash, html, dcc
import dash

app = Dash(__name__, suppress_callback_exceptions=True)
app.title = "DataViz Dashboard"

app.layout = html.Div([
    html.H2("DataViz Dashboard (Skeleton)"),
    html.P("Bir sonraki adımda Upload + grafik akışı eklenecek.")
])

if __name__ == "__main__":
    app.run_server(debug=True)