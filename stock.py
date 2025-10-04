import streamlit as st
import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
# Connect to MySQL
mydb = mysql.connector.connect(
 host="localhost",
 user="root",
 password="",

)

print(mydb)
mycursor = mydb.cursor(buffered=True)

st.sidebar.title("🎬 Stock Analysis Dashboard")
selected_option = st.sidebar.selectbox(
    "Choose Analysis",
    [
        "Volatility",                      # 1st
        "Cumulative return",
        "Sector-wise performance",
        "Stock price correlation",
        "Gainers-Losers"
    ]
)
 #1
 
if selected_option == "Volatility":
    query = "SELECT Symbol,sum(Std_dev) FROM Volatility.std group by Std_dev"
    mycursor.execute(query)

    # Convert to DataFrame
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Symbol", "Std_dev"]).head(10)

    # Bar chart
    st.title("Top 10 Stocks based on volatility")
    st.bar_chart(df.set_index("Symbol"))
elif selected_option == "Cumulative return":    
#2
    query = "SELECT Symbol,High_CR,Low_CR FROM Cumulative.Cum_ret order by High_CR desc limit 5"
    mycursor.execute(query)

    # Convert to DataFrame
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Symbol","High_CR","Low_CR"])
    df.set_index('Symbol', inplace=True)

    # Transpose for line chart format
    df_plot = df.T  # Rows become 'High_CR' and 'Low_CR', columns are stock symbols

    # Streamlit app
    st.title("Top 5 Cumulative Stocks Line Chart")

    # Plotting
    fig, ax = plt.subplots()
    for symbol in df_plot.columns:
        ax.plot(df_plot.index, df_plot[symbol], marker='o', label=symbol)

    ax.set_xlabel('Time')
    ax.set_ylabel('Cumulative Value')
    ax.set_title('Stock Performance Over Time')
    ax.legend()
    st.pyplot(fig)
    
elif selected_option == "Sector-wise performance": 
#3
    query = "SELECT Sector,Cum_ret FROM Sector.avg_ret"
    mycursor.execute(query)

    # Convert to DataFrame
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Sector", "Cum_ret"])
    # Bar chart
    st.title("Average yearly return by Sector")
    st.bar_chart(df.set_index("Sector"))

elif selected_option == "Stock price correlation":
#4
    query = "SELECT Ticker_1,Ticker_2,Correlation FROM Stock.Stock_corr"
    mycursor.execute(query)

    # Convert to DataFrame
    data = mycursor.fetchall()
    df = pd.DataFrame(data,columns=["Ticker_1", "Ticker_2","Correlation"])
    expected_cols = {'Ticker_1', 'Ticker_2', 'Correlation'}
    # if not expected_cols.issubset(df.columns):
    #     st.error("Missing expected columns in DataFrame!")
    #     st.write(df.head())

    # else:
    heatmap_data = df.pivot(index='Ticker_1', columns='Ticker_2', values='Correlation')
    # Round values for display
    heatmap_data_rounded = heatmap_data.round(2)

    # Plot heatmap
    fig, ax = plt.subplots(figsize=(32, 28))
    sns.heatmap(heatmap_data_rounded, annot=True, cmap='coolwarm', vmin=0, vmax=1, ax=ax)
    plt.title("Correlation Heatmap (Red = Strong Positive, Blue = Negative)", fontsize=17)
    st.pyplot(fig)

#5

query = "SELECT Ticker,  Month, Monthly_Return, Type FROM Monthly_top.gain_loss"
mycursor.execute(query)

# Convert to DataFrame
data = mycursor.fetchall()

# Convert to DataFrame
df = pd.DataFrame(data, columns=["Ticker", "Month", "Monthly_Return", "Type"])

df['Month'] = pd.to_datetime(df['Month'], format='%Y-%m').dt.strftime('%B %Y')

# Sort available months for sidebar
available_months = sorted(df['Month'].unique(), key=lambda x: pd.to_datetime(x))
print(available_months)
# Sidebar selection
selected_month = st.sidebar.radio("📅 Select Month", available_months)

# Filter to selected month
month_df = df[df['Month'] == selected_month]

# Check if any data exists for the month
if month_df.empty:
    st.warning(f"No data available for {selected_month}.")
else:
    # Rank gainers (high to low) and losers (low to high)
    gainers = (
        month_df[month_df['Type'] == 'Gainer']
        .nlargest(5, 'Monthly_Return')
    )
    losers = (
        month_df[month_df['Type'] == 'Loser']
        .nsmallest(5, 'Monthly_Return')
    )

    # Combine for plotting
    plot_df = pd.concat([gainers, losers])
    plot_df = plot_df.sort_values(by='Monthly_Return')  # So losers appear on bottom

    # Plot
    fig = px.bar(
        plot_df,
        x='Ticker',
        y='Monthly_Return',
        color='Type',
        orientation='v',
        title=f"Top 5 Gainers & Losers – {selected_month}",
        color_discrete_map={'Gainer': 'green', 'Loser': 'red'},
        labels={'Monthly_Return': 'Monthly Return (%)'}

    )

    st.plotly_chart(fig, use_container_width=True)