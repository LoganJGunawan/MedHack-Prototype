import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import time

st.title("Test Tick simulation")

tick_rate = st.sidebar.slider('select tick rate', 1, 100)
simulation_time = st.sidebar.number_input('simulate time:', 100)


data = pd.DataFrame(
    np.random.randn(simulation_time, 1),
    columns=['value']
).cumsum()

# Display results
st.line_chart(data)
st.write(f"Simulation completed with tick rate: {tick_rate}")


st.title("Time.sleep() Example")

# Create a placeholder
placeholder = st.empty()

# Perform a "delayed" action
for seconds in range(3):
    placeholder.write(f"⏳ Waiting {3 - seconds} seconds...")
    time.sleep(1)

placeholder.success("Done!")
