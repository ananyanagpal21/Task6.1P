import pandas as pd
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State
import plotly.express as px

# ========== Load Data ==========
df = pd.read_csv("gyroscope_data.csv")
total_samples = len(df)

# ========== Initialize Dash App ==========
app = dash.Dash(__name__)
app.title = "Gyroscope Data Dashboard"

# ========== Layout ==========
app.layout = html.Div([
    html.H1("SIT225 Week 6: Gyroscope Data Dashboard", style={'textAlign': 'center'}),
    
    html.Div([
        html.Label("Select Graph Type:"),
        dcc.Dropdown(
            id='graph-type',
            options=[
                {'label': 'Line Chart', 'value': 'line'},
                {'label': 'Scatter Plot', 'value': 'scatter'},
                {'label': 'Distribution Plot', 'value': 'histogram'}
            ],
            value='line',
            clearable=False
        ),
        
        html.Label("Select Variable(s):"),
        dcc.Dropdown(
            id='axis-select',
            options=[
                {'label': 'X-axis', 'value': 'x'},
                {'label': 'Y-axis', 'value': 'y'},
                {'label': 'Z-axis', 'value': 'z'}
            ],
            value=['x', 'y', 'z'],
            multi=True
        ),
        
        html.Label("Number of Samples to Display:"),
        dcc.Input(id='num-samples', type='number', value=200, min=10, step=10),
        
        html.Div([
            html.Button('Previous', id='prev-btn', n_clicks=0, style={'margin-right': '10px'}),
            html.Button('Next', id='next-btn', n_clicks=0)
        ], style={'margin-top': '10px'}),
    ], style={'width': '40%', 'display': 'inline-block', 'verticalAlign': 'top', 'padding': '20px'}),
    
    html.Div([
        dcc.Graph(id='gyro-graph'),
        html.H3("Statistical Summary of Displayed Data"),
        dash_table.DataTable(
            id='stats-table',
            columns=[
                {"name": "Variable", "id": "Variable"},
                {"name": "Mean", "id": "Mean"},
                {"name": "Min", "id": "Min"},
                {"name": "Max", "id": "Max"},
                {"name": "Std Dev", "id": "Std"}
            ],
            style_table={'overflowX': 'auto'},
            style_cell={'textAlign': 'center'}
        )
    ], style={'width': '55%', 'display': 'inline-block', 'padding': '20px'})
])

# ========== Callbacks ==========
@app.callback(
    [Output('gyro-graph', 'figure'),
     Output('stats-table', 'data')],
    [Input('graph-type', 'value'),
     Input('axis-select', 'value'),
     Input('num-samples', 'value'),
     Input('next-btn', 'n_clicks'),
     Input('prev-btn', 'n_clicks')]
)
def update_graph(graph_type, selected_axes, num_samples, next_clicks, prev_clicks):
    # Manage pagination
    page = next_clicks - prev_clicks
    start = max(0, page * num_samples)
    end = min(total_samples, start + num_samples)
    dff = df.iloc[start:end]
    
    # Create graph
    if graph_type == 'line':
        fig = px.line(dff, x='timestamp', y=selected_axes)
    elif graph_type == 'scatter':
        fig = px.scatter(dff, x='timestamp', y=selected_axes)
    else:  # histogram
        fig = px.histogram(dff, x=selected_axes, barmode='overlay')
    
    fig.update_layout(title=f"Gyroscope Data ({graph_type.title()}) - Samples {start} to {end}")
    
    # Compute stats
    stats = []
    for axis in selected_axes:
        stats.append({
            "Variable": axis.upper(),
            "Mean": round(dff[axis].mean(), 4),
            "Min": round(dff[axis].min(), 4),
            "Max": round(dff[axis].max(), 4),
            "Std": round(dff[axis].std(), 4)
        })
    
    return fig, stats


# ========== Run App ==========
if __name__ == '__main__':
    app.run(debug=True)
