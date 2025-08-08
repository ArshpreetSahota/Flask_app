import dash
from dash import dcc, html
from dash.dash_table import DataTable
import pandas as pd
import requests

# Load data from the API
url = 'https://data.winnipeg.ca/resource/mgde-4fua.json'
response = requests.get(url)
data = response.json()

# Convert JSON data to DataFrame
df = pd.DataFrame(data)
df['amount'] = pd.to_numeric(df['amount'], errors='coerce')

# Check if 'council_member' column is present
if 'council_member' in df.columns:
    # Calculate total expenses for each council member
    expense_per_member = df.groupby('council_member')['amount'].sum().reset_index()
else:
    print("Error: 'council_member' column not found in the data.")

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Winnipeg Council Member Expenses"),

    # DataTable to show the raw data in table format
    html.H2("Expense Data Table"),
    DataTable(
        columns=[{"name": i, "id": i} for i in df.columns],
        data=df.to_dict('records')
    ),
    
    # Bar Chart for total expenses by council member
    html.H2("Total Expenses by Council Member"),
    dcc.Graph(
        figure={
            'data': [
                {
                    'x': expense_per_member['council_member'],
                    'y': expense_per_member['amount'],
                    'type': 'bar',
                    'name': 'Expenses'
                }
            ],
            'layout': {
                'title': 'Total Expenses by Council Member',
                'xaxis': {'title': 'Council Member'},
                'yaxis': {'title': 'Total Expense Amount'}
            }
        }
    )
])

if __name__ == '__main__':
    app.run_server(debug=True)
