import pandas as pd
import streamlit as st
import joblib
import pickle
import datetime
import matplotlib.pyplot as plt


model=joblib.load("Random_forest_model (2).pkl")

st.set_page_config(layout="wide")


st.title("Energy consumption Predictor Dashboard")



mode_columns = [
    'num_occupants',
    'house_size_sqft',
    'monthly_income',
    'outside_temp_celsius',
    'year',
    'month',
    'day',
    'season',
    'heating_type_Electric',
    'heating_type_Gas',
    'heating_type_None',
    'cooling_type_AC',
    'cooling_type_Fan',
    'cooling_type_None',
    'manual_override_Y',
    'manual_override_N',
    'is_weekend',
    'temp_above_avg',
    'income_per_person',
    'square_feet_per_person',
    'high_income_flag',
    'low_temp_flag',
    'season_spring',
    'season_summer',
    'season_fall',
    'season_winter',
    'day_of_week_0',
    'day_of_week_6',
    'energy_star_home'
]

num_occupants=st.number_input("Number of Occupants",min_value=3,value=5)
house_size_sqft=st.number_input("house size sqft",min_value=1000,value=2000)
monthly_income=st.number_input("monthly income",min_value=10000,value=20000)
outside_temp_celsius=st.number_input("outside temperature in c",min_value=22,value=26)
year=st.number_input("year",min_value=2001,max_value=2060,value=2025)
month=st.number_input("month",min_value=1,max_value=12,value=8)
day=st.number_input("day",min_value=1,max_value=31,value=1)

obj=datetime.date(year,month,day)
day_of_week=obj.weekday()

if month in [12,1,2]:
    season_label="winter"
elif month in [3,4,5]:
    season_label="summer"
elif month in [6,7,8]:
    season_label="Rainy"
else:
    season_label="spring"


heating_type=st.selectbox("Heating types",["Electric","Gas","None"])
cooling_type=st.selectbox("Cooling types",["AC","Fan","None"])
manual_override=st.radio("manual override",["Y","N"])
energy_star_home=st.checkbox("certified home",value=False)

#derived parameters
is_weekend=int(day_of_week>=5)
temp_above_avg=int(outside_temp_celsius>28)
income_per_person=monthly_income/num_occupants
square_feet_per_person=house_size_sqft/num_occupants
high_income_flag=int(monthly_income>40000)
low_temp_flag=int(outside_temp_celsius<28)

input = {
    'num_occupants':num_occupants,
    'house_size_sqft':house_size_sqft,
    'monthly_income':monthly_income,
    'outside_temp_celsius':outside_temp_celsius,
    'year':year,
    'month':month,
    'day':day,
    'season':{'winter':1,'summer':2,'Rainy':3,'spring':4}[season_label],
    'heating_type_Electric':int(heating_type=="heating_type_Electric"),
    'heating_type_Gas':int(heating_type=="heating_type_Gas"),
    'heating_type_None':int(heating_type=="heating_type_None"),
    'cooling_type_AC':int(cooling_type=="cooling_type_AC"),
    'cooling_type_Fan':int(cooling_type=="cooling_type_Fan"),
    'cooling_type_None':int(cooling_type=="cooling_type_None"),
    'manual_override_Y':int(manual_override=="manual_override_Y"),
    'manual_override_N':int(manual_override=="manual_override_N"),
    'is_weekend':is_weekend,
    'temp_above_avg':temp_above_avg,
    'income_per_person':income_per_person,
    'square_feet_per_person':square_feet_per_person,
    'high_income_flag':high_income_flag,
    'low_temp_flag':low_temp_flag,
    'season_spring':int(season_label=="spring"),
    'season_summer':int(season_label=="summer"),
    'season_fall':int(season_label=="Rainy"),
    'season_winter':int(season_label=="winter"),
    'day_of_week_0':int(day_of_week==0),
    'day_of_week_6':int(day_of_week==6),
    'energy_star_home':energy_star_home
}


input_df=pd.DataFrame([input])

input_df=input_df[mode_columns]

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Input Summary")
    st.write(f"**Date:** {obj.strftime('%A, %d %B %Y')}")
    st.write(f"**Season:** {season_label.capitalize()}")
    st.write(f"**Weekend:** {'Yes' if is_weekend else 'No'}")
    st.write(f"**Temperature Above Avg:** {'Yes' if temp_above_avg else 'No'}")
    st.write(f"**High Income:** {'Yes' if high_income_flag else 'No'}")
    st.write(f"**Energy Star Certified:** {'Yes' if energy_star_home else 'No'}")
    st.metric("Income per Person", f"${income_per_person:,.2f}")
    st.metric("Sqft per Person", f"{square_feet_per_person:.1f} sqft")

if st.button("Predict"):
    prediction=model.predict(input_df)[0]
    st.success(f"prediction {prediction:.2f}")


with col2:
    st.subheader("📊 Visualization")

    # Example: bar chart for house stats
    fig, ax = plt.subplots(figsize=(6, 4))
    categories = ['Income per Person', 'Sqft per Person']
    values = [income_per_person, square_feet_per_person]
    ax.bar(categories, values, color=['#4CAF50', '#2196F3'])
    ax.set_ylabel("Value")
    ax.set_title("Derived Metrics")
    st.pyplot(fig)

    # Optional: pie chart of heating/cooling
    pie_labels = ["Heating: " + heating_type, "Cooling: " + cooling_type]
    pie_values = [1, 1]