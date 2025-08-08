import streamlit as st
import pandas as pd
import joblib
import datetime
import plotly.graph_objects as go

# --- Background image setup ---
background_url = "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1350&q=80"
page_bg_img = f"""
<style>
.stApp {{
  background-image: url("{background_url}");
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  background-attachment: fixed;
  color: white;  /* text color */
}}
</style>
"""

st.markdown(page_bg_img, unsafe_allow_html=True)

# Page config
st.set_page_config(layout="wide", page_title="🏡 Energy Consumption Predictor")

# Load your model
model = joblib.load("Random_forest_model (2).pkl")

# Colorful Title
st.markdown(
    """
    <h1 style="color:#FF6F61; font-family: Arial; font-weight:bold; text-align:center; margin-bottom:0;">
        🏡 Energy Consumption Predictor Dashboard
    </h1>
    <hr style="border:1px solid #FF6F61; margin-top:5px; margin-bottom:20px;">
    """, unsafe_allow_html=True
)

# === Inputs Section ===
with st.container():
    col1, col2, col3 = st.columns(3)
    
    with col1:
        num_occupants = st.number_input("Number of Occupants", min_value=1, value=5)
        house_size_sqft = st.number_input("House Size (sqft)", min_value=100, value=2000)
        monthly_income = st.number_input("Monthly Income ($)", min_value=0, value=20000)
        outside_temp_celsius = st.number_input("Outside Temp (°C)", min_value=-50, max_value=50, value=31)
        
    with col2:
        year = st.number_input("Year", min_value=2000, max_value=2060, value=2025)
        month = st.number_input("Month", min_value=1, max_value=12, value=8)
        day = st.number_input("Day", min_value=1, max_value=31, value=1)
        
        heating_type = st.selectbox("Heating Type", ["Electric", "Gas", "None"])
        cooling_type = st.selectbox("Cooling Type", ["AC", "Fan", "None"])
        
    with col3:
        manual_override = st.radio("Manual Override", ["Y", "N"])
        energy_star_home = st.checkbox("Energy Star Certified Home", value=False)

# Date and derived values
try:
    date_obj = datetime.date(year, month, day)
except ValueError:
    st.error("Invalid date! Please enter a valid date.")
    st.stop()

day_of_week = date_obj.weekday()

# Season Logic (adjusted months for seasons)
if month in [12, 1, 2]:
    season_label = "winter"
elif month in [3, 4, 5]:
    season_label = "spring"
elif month in [6, 7, 8]:
    season_label = "summer"
else:
    season_label = "fall"

# Derived features
is_weekend = int(day_of_week >= 5)
temp_above_avg = int(outside_temp_celsius > 28)
income_per_person = monthly_income / max(num_occupants, 1)
square_feet_per_person = house_size_sqft / max(num_occupants, 1)
high_income_flag = int(monthly_income > 40000)
low_temp_flag = int(outside_temp_celsius < 28)

# Prepare input dict matching model features
input_data = {
    'num_occupants': num_occupants,
    'house_size_sqft': house_size_sqft,
    'monthly_income': monthly_income,
    'outside_temp_celsius': outside_temp_celsius,
    'year': year,
    'month': month,
    'day': day,
    'season': {'winter': 1, 'spring': 2, 'summer': 3, 'fall': 4}[season_label],
    'heating_type_Electric': int(heating_type == "Electric"),
    'heating_type_Gas': int(heating_type == "Gas"),
    'heating_type_None': int(heating_type == "None"),
    'cooling_type_AC': int(cooling_type == "AC"),
    'cooling_type_Fan': int(cooling_type == "Fan"),
    'cooling_type_None': int(cooling_type == "None"),
    'manual_override_Y': int(manual_override == "Y"),
    'manual_override_N': int(manual_override == "N"),
    'is_weekend': is_weekend,
    'temp_above_avg': temp_above_avg,
    'income_per_person': income_per_person,
    'square_feet_per_person': square_feet_per_person,
    'high_income_flag': high_income_flag,
    'low_temp_flag': low_temp_flag,
    'season_spring': int(season_label == "spring"),
    'season_summer': int(season_label == "summer"),
    'season_fall': int(season_label == "fall"),
    'season_winter': int(season_label == "winter"),
    'day_of_week_0': int(day_of_week == 0),
    'day_of_week_6': int(day_of_week == 6),
    'energy_star_home': int(energy_star_home)
}

model_columns = [
    'num_occupants', 'house_size_sqft', 'monthly_income', 'outside_temp_celsius', 'year', 'month', 'day',
    'season', 'heating_type_Electric', 'heating_type_Gas', 'heating_type_None',
    'cooling_type_AC', 'cooling_type_Fan', 'cooling_type_None', 'manual_override_Y', 'manual_override_N',
    'is_weekend', 'temp_above_avg', 'income_per_person', 'square_feet_per_person', 'high_income_flag', 'low_temp_flag',
    'season_spring', 'season_summer', 'season_fall', 'season_winter',
    'day_of_week_0', 'day_of_week_6', 'energy_star_home'
]

input_df = pd.DataFrame([input_data])[model_columns]

# === Display Input Summary ===
st.markdown(
    f"""
    <div style="
        background: rgba(255, 111, 97, 0.85);
        border-radius: 15px;
        padding: 25px;
        color: white;
        font-family: Arial;
        max-width: 500px;
        margin-bottom: 30px;
    ">
        <h3 style='margin-top:0;'>🔍 Input Summary</h3>
        <p><b>Date:</b> {date_obj.strftime('%A, %d %B %Y')}</p>
        <p><b>Season:</b> {season_label.capitalize()}</p>
        <p><b>Weekend:</b> {'Yes' if is_weekend else 'No'}</p>
        <p><b>Temperature Above Avg:</b> {'Yes' if temp_above_avg else 'No'}</p>
        <p><b>High Income:</b> {'Yes' if high_income_flag else 'No'}</p>
        <p><b>Energy Star Certified:</b> {'Yes' if energy_star_home else 'No'}</p>
        <p><b>Income per Person:</b> ${income_per_person:,.2f}</p>
        <p><b>Sqft per Person:</b> {square_feet_per_person:,.1f} sqft</p>
    </div>
    """, unsafe_allow_html=True
)

# === Show metrics in two columns ===
col1, col2 = st.columns(2)

col1.markdown(f"""
<div style="background:#4A90E2; color:white; padding:25px; border-radius:15px; text-align:center; font-weight:bold; font-size:22px; font-family: Arial;">
💰<br>Income per Person<br><span style="font-size:36px;">${income_per_person:,.2f}</span>
</div>
""", unsafe_allow_html=True)

col2.markdown(f"""
<div style="background:#50E3C2; color:white; padding:25px; border-radius:15px; text-align:center; font-weight:bold; font-size:22px; font-family: Arial;">
📏<br>Sqft per Person<br><span style="font-size:36px;">{square_feet_per_person:,.1f} sqft</span>
</div>
""", unsafe_allow_html=True)

# === Visualization with Plotly ===
fig = go.Figure(data=[go.Bar(
    x=["Income per Person", "Sqft per Person"],
    y=[income_per_person, square_feet_per_person],
    marker_color=['#FF6F61', '#4A90E2']
)])
fig.update_layout(
    title={'text': "Derived Metrics", 'font': {'color': '#FF6F61', 'size': 26}},
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(255, 255, 255, 0.8)',
    font=dict(color='#333'),
    yaxis=dict(title="Value")
)
st.plotly_chart(fig, use_container_width=True)

# === Prediction Button and Result ===
if st.button("Predict Energy Consumption"):
    prediction = model.predict(input_df)[0]
    st.markdown(f"""
    <div style="
        background-color:#D1E7DD;
        padding: 25px;
        border-radius: 15px;
        color:#0F5132;
        font-weight:bold;
        font-size:28px;
        font-family: Arial;
        text-align: center;
        margin-top: 30px;
        box-shadow: 0 0 15px rgba(13, 110, 253, 0.5);
    ">
        🌟 Predicted Energy Consumption: {prediction:.2f} kWh
    </div>
    """, unsafe_allow_html=True)
