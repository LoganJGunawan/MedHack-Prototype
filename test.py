import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import time
import os

st.title("tsting pic existance")


st.write(os.path.exists("img/hospital.png"))
st.image('img/hospital.png', caption='fcking hospital image')


