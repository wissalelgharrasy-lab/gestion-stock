import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import plotly.graph_objects as go
import database as db

def predict_stock_needs(product_id, days_ahead=30):
    """
    Predict future stock needs using Linear Regression on daily usage.
    """
    transactions = db.get_transactions()
    
    if transactions.empty:
        return None, "Pas assez de données pour les prévisions."

    # Filter for specific product and 'OUT' transactions (consumption)
    df = transactions[(transactions['name'] == product_id) & (transactions['type'] == 'OUT')].copy()
    
    # If using ID instead of name in the filter logic above, ensure consistency.
    # The 'get_transactions' returns 'name' in the column, but let's check input.
    # Actually, the UI passes ID. Let's fix this in a robust way below.
    
    # Re-fetch specific product transactions correctly
    conn = db.get_connection()
    query = "SELECT * FROM transactions WHERE product_id = ? AND type = 'OUT'"
    df = pd.read_sql(query, conn, params=(product_id,))
    conn.close()
    
    if len(df) < 5:
        return None, "Données insuffisantes (min 5 transactions de sortie requises)."
        
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').resample('D')['quantity'].sum().reset_index()
    
    # Prepare data for regression
    df['day_ordinal'] = df['date'].map(pd.Timestamp.toordinal)
    
    X = df[['day_ordinal']]
    y = df['quantity']
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Forecast
    last_date = df['date'].max()
    future_dates = [last_date + pd.Timedelta(days=i) for i in range(1, days_ahead + 1)]
    future_ordinals = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
    
    predictions = model.predict(future_ordinals)
    predictions = np.maximum(predictions, 0) # No negative predictions
    
    forecast_df = pd.DataFrame({
        'Date': future_dates,
        'Predicted_Demand': predictions
    })
    
    return forecast_df, None

def plot_forecast(product_name, history_df, forecast_df):
    fig = go.Figure()
    
    # Historical Data
    if not history_df.empty and 'quantity' in history_df.columns: # Check if history exists
       # We might need to aggregate history first if not done
       pass

    fig.add_trace(go.Scatter(
        x=forecast_df['Date'], 
        y=forecast_df['Predicted_Demand'], 
        mode='lines+markers', 
        name='Prévision',
        line=dict(color='orange', dash='dash')
    ))
    
    fig.update_layout(title=f"Prévision de la Demande - {product_name}",
                      xaxis_title="Date",
                      yaxis_title="Quantité Prévue")
    
    return fig
