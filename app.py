import streamlit as st
import pandas as pd
from datetime import datetime
import time
import numpy as np
import altair as alt
import os
import base64
import State
import QTableSimulator  

st.set_page_config(page_title="MedHack Dashboard", layout="wide")

# ---------- helpers ----------
def ensure_state():
    if "qsim" not in st.session_state:
        st.session_state.qsim = QTableSimulator.QTableSimulator(
            LearningRate=0.1, TimeSkip=10, Discount=0.9, CloneCount=5, Seed=5
        )
        st.session_state.sim = st.session_state.qsim.Sim
    if "auto_run" not in st.session_state:
        st.session_state.auto_run = False

def tick_sim(n: int):
    for _ in range(n):
        qsim = st.session_state.qsim
        possible_actions = qsim.GetOptions(qsim.Sim)
        if possible_actions:
            qsim.ChooseAction(qsim.Sim, possible_actions)
        qsim.Sim.TimeTick()
        st.session_state.sim = qsim.Sim

def hospitals_df(sim) -> pd.DataFrame:
    rows = []
    for hospital in sim.Hospitals:
        rows.append({
            "HospitalID": hospital.ID,
            "X": hospital.Location.X,         
            "Y": hospital.Location.Y,         
            "BedsTaken": hospital.BedsTaken,
            "BedCapacity": hospital.BedCapacity,
            "Occupancy%": round(hospital.BedsTaken / hospital.BedCapacity * 100, 1) if hospital.BedCapacity else 100.0,
            "CodeYellow": hospital.CodeYellow,
            "FacilityA": hospital.FacilityA,
            "FacilityB": hospital.FacilityB,
            "FacilityC": hospital.FacilityC,
            "PatientWaitingRoom": len(hospital.PatientWaitingRoom),
            "PatientTreating": len(hospital.PatientTreating),
            "MedianAdmissionTime": hospital.MedianAdmissionTime,
            "CurrentPatientWaitingTime": hospital.CurrentPatientWaitingTime
        })
    return pd.DataFrame(rows)

def ambulances_df(sim) -> pd.DataFrame:
    rows = []
    for a in sim.Ambulances:
        dest = a.DestinationHospital.ID if a.DestinationHospital else None
        rows.append({
            "AmbulanceID": a.ID,
            "X": a.Location.X,
            "Y": a.Location.Y,
            "DestinationHospital": dest,
            "Approaching": a.ApproachingHospital,
            "PatientID": a.Patient.ID if getattr(a, "Patient", None) else None,
            "PatientSev": a.Patient.SeverityLevel if getattr(a, "Patient", None) else None,
            "PatientAlive": a.Patient.Alive if getattr(a, "Patient", None) else None,
            "NeedsTreatment": a.Patient.NeedTreatment if getattr(a, "Patient", None) else None,
        })
    return pd.DataFrame(rows)

def patients_df(sim) -> pd.DataFrame:
    rows = []
    for p in sim.Patients:
        rows.append({
            "PatientID": p.ID,
            "X": p.Location.X,
            "Y": p.Location.Y,
            "Severity": p.SeverityLevel,
            "TimeWithoutTreatment": p.TimeWithoutTreatment,
            "Alive": p.Alive,
            "NeedsTreatment": p.NeedTreatment,
            "NeedA": p.FacilityA,
            "NeedB": p.FacilityB,
            "NeedC": p.FacilityC,
        })
    return pd.DataFrame(rows)

def distance_matrix(sim) -> pd.DataFrame:
    ambs = sim.Ambulances
    hosps = sim.Hospitals
    if not ambs or not hosps:
        return pd.DataFrame()

    data = {}
    for h in hosps:
        col = []
        for a in ambs:
            col.append(round(a.Location.DistanceTo(h.Location), 2))  # fixed: was h.Coordinate
        data[f"H{h.ID}"] = col

    idx = [f"A{a.ID}" for a in ambs]
    return pd.DataFrame(data, index=idx)

# UI
ensure_state()

st.title("Operations Dashboard")
st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Sim time: {st.session_state.sim.Time}")

with st.sidebar:
    st.subheader("Simulation controls")
    ticks = st.number_input("Ticks per run", min_value=1, max_value=200, value=5, step=1)

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Run ticks", use_container_width=True):
            tick_sim(int(ticks))
    with col_b:
        if st.button("Reset", use_container_width=True):
            st.session_state.qsim = QTableSimulator.QTableSimulator(
                    LearningRate=0.1, TimeSkip=10, Discount=0.9, CloneCount=5, Seed=5
                )
            st.session_state.sim = st.session_state.qsim.Sim
            st.session_state.auto_run = False

    st.divider()
    st.subheader("Auto-run")
    auto_run_toggle = st.toggle(
        "Auto-advance 1 tick/sec",
        value=st.session_state.auto_run
    )
    st.session_state.auto_run = auto_run_toggle

    if st.session_state.auto_run:
        st.success("▶ Running - tables update live")
    else:
        st.info("⏸ Paused - use 'Run ticks' to advance")

tab1, tab2, tab3, tab4 = st.tabs(["Ambulance", "Hospitals", "Data (CSV)", "Map"])

with tab1:
    st.subheader("Ambulances (live state)")
    st.dataframe(ambulances_df(st.session_state.sim), use_container_width=True, height=260)

    st.subheader("Active Patients (waiting for treatment)")
    st.dataframe(patients_df(st.session_state.sim), use_container_width=True, height=260)

    st.subheader("Ambulance → Hospital Distance Matrix")
    st.dataframe(distance_matrix(st.session_state.sim), use_container_width=True, height=320)

with tab2:
    st.subheader("Hospitals (live state)")
    st.dataframe(hospitals_df(st.session_state.sim), use_container_width=True, height=380)

with tab3:
    st.subheader("Hospitals.csv (your provided dataset)")
    try:
        csv = pd.read_csv("Hospitals.csv")
        st.dataframe(csv, use_container_width=True, height=420)
    except Exception as e:
        st.error(f"Could not read Hospitals.csv: {e}")

with tab4:
    st.subheader("Hospital & Ambulance Map display")

    hdf = hospitals_df(st.session_state.sim).copy()
    adf = ambulances_df(st.session_state.sim).copy()

    def image_to_base64(path: str) -> str:
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:image/png;base64,{encoded}"

    hospital_icon = image_to_base64("img/hospital.png")
    ambulance_icon = image_to_base64("img/ambulance.png")
    
    hdf["icon_image"] = hospital_icon
    adf["icon_image"] = ambulance_icon
    
    
    
    
    hospital_layer = (
        alt.Chart(hdf)
        .mark_image(width=80, height=80)
        .encode(
            x=alt.X("X:Q", scale=alt.Scale(domain=[0, 36])),
            y=alt.Y("Y:Q", scale=alt.Scale(domain=[0, 36])),
            url=alt.Url("icon_image:N"),
            tooltip=[
                alt.Tooltip("HospitalID:N"),
                alt.Tooltip("BedsTaken:Q"),
                alt.Tooltip("BedCapacity:Q"),
                alt.Tooltip("Occupancy%:Q"),
            ],
        )
    )
    
    ambulance_layer = (
        alt.Chart(adf)
        .mark_image(width=30, height=30)
        .encode(
            x=alt.X("X:Q", scale=alt.Scale(domain=[0, 36])),
            y=alt.Y("Y:Q", scale=alt.Scale(domain=[0, 36])),
            url=alt.Url("icon_image:N"),
            tooltip=[
                alt.Tooltip("AmbulanceID:N"),
                alt.Tooltip("PatientID:N"),
                alt.Tooltip("PatientSev:Q"),
                alt.Tooltip("DestinationHospital:N"),
                alt.Tooltip("Approaching:N")
            ],
        )
    )
    
    chart = (hospital_layer + ambulance_layer).properties(height=1000, width=1000).interactive()

    st.altair_chart(chart, use_container_width=True)
    

if st.session_state.auto_run:
    tick_sim(1)
    time.sleep(1)
    st.rerun()