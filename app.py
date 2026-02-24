import streamlit as st
import pandas as pd
from datetime import datetime
import time
import numpy as np
import altair as alt
import os
import base64
import random as _random

import State
import QTableSimulator
import AVSimulator
import RandomSimulator



import copy

st.set_page_config(page_title="MedHack Dashboard", layout="wide")

# ---------- helpers ----------
def ensure_state():
    if "qsim" not in st.session_state:
        st.session_state.qsim = QTableSimulator.QTableSimulator(
            LearningRate=0.1, TimeSkip=25, Discount=0.9, CloneCount=30, Seed=5
        )
        st.session_state.sim = st.session_state.qsim.Sim
    if "avsim" not in st.session_state:
        st.session_state.avsim = AVSimulator.AVSimulator(StateSeed=5)
    if "auto_run" not in st.session_state:
        st.session_state.auto_run = False

def tick_sim(n: int):
    for _ in range(n):
        qsim = st.session_state.qsim
        possible_actions = qsim.GetOptions(qsim.Sim)
        if possible_actions:
            
            capped = possible_actions if len(possible_actions) <= 50 else _random.sample(possible_actions, 50)
            qsim.ChooseAction(qsim.Sim, capped)
        qsim.Sim.TimeTick()
        st.session_state.sim = qsim.Sim

        avsim = st.session_state.avsim
        av_actions = avsim.GetOptions(avsim.Sim)
        if av_actions:
            avsim.ChooseAction(avsim.Sim, av_actions)
        avsim.Sim.TimeTick()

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
        col = [round(a.Location.DistanceTo(h.Location), 2) for a in ambs]
        data[f"H{h.ID}"] = col
    idx = [f"A{a.ID}" for a in ambs]
    return pd.DataFrame(data, index=idx)

def run_benchmark(seeds, playcap, disaster_level, qtable_params, warmup_ticks=100):

    results = []
    progress = st.progress(0, text="Running simulations...")
    total = len(seeds) * 2 + 1
    done = 0

    lr, ts, disc, cc = qtable_params


    progress.progress(0, text=f"Pre-training QTable on {len(seeds)} seeds × {warmup_ticks} ticks...")
    trainer = QTableSimulator.QTableSimulator(lr, ts, disc, cc, seeds[0])
    trainer.Sim.DisasterFrequencyLevel = disaster_level

    trainer.PLAYCAP = warmup_ticks

    if warmup_ticks > 0:
        for s in seeds:
            trainer = QTableSimulator.QTableSimulator(lr, ts, disc, cc, s)
            trainer.Sim.DisasterFrequencyLevel = disaster_level
            trainer.PLAYCAP = warmup_ticks
            trainer.AutoPlay()

    pretrained_q = copy.deepcopy(trainer.Q)  # snapshot trained Q
    done += 1
    progress.progress(done / total, text="Pre-training done. Running evaluation...")

    # helper: create AV simulator with consistent seeding
    def make_av(seed):
        try:
            return AVSimulator.AVSimulator(StateSeed=seed)
        except TypeError:
            return AVSimulator.AVSimulator(seed)

    # helper: create QTable simulator with consistent seeding
    def make_qt(seed):
        qt = QTableSimulator.QTableSimulator(lr, ts, disc, cc, seed)
        qt.Sim.DisasterFrequencyLevel = disaster_level
        qt.PLAYCAP = playcap
        qt.Q = copy.deepcopy(pretrained_q)
        return qt

    for seed in seeds:
        # ---- AV ----
        av = make_av(seed)
        av.Sim.DisasterFrequencyLevel = disaster_level
        av.PLAYCAP = playcap
        av.AutoPlay()

        av_score = av.Sim.GetLongTermReward()
        av_alive = sum(1 for p in av.Sim.FinishedPatients if p.Alive)
        av_dead = sum(1 for p in av.Sim.FinishedPatients if not p.Alive)
        av_treated = len(av.Sim.FinishedPatients)

        results.append({
            "Seed": seed,
            "Simulator": "AV (Current Procedure)",
            "Score": round(av_score, 1),
            "Treated": av_treated,
            "Alive": av_alive,
            "Dead": av_dead,
        })

        done += 1
        progress.progress(done / total, text=f"Evaluating... ({done}/{total})")

        # ---- QTable (AI) ----
        qt = make_qt(seed)

        for attr in ["Epsilon", "epsilon", "EPSILON"]:
            if hasattr(qt, attr):
                setattr(qt, attr, 0.0)

        q_before = copy.deepcopy(qt.Q)
        qt.AutoPlay()
        qt.Q = q_before  # freeze (best-effort)

        qt_score = qt.Sim.GetLongTermReward()
        qt_alive = sum(1 for p in qt.Sim.FinishedPatients if p.Alive)
        qt_dead = sum(1 for p in qt.Sim.FinishedPatients if not p.Alive)
        qt_treated = len(qt.Sim.FinishedPatients)

        results.append({
            "Seed": seed,
            "Simulator": "QTable (AI)",
            "Score": round(qt_score, 1),
            "Treated": qt_treated,
            "Alive": qt_alive,
            "Dead": qt_dead,
        })

        done += 1
        progress.progress(done / total, text=f"Evaluating... ({done}/{total})")

    progress.empty()
    return pd.DataFrame(results)



# ---------- UI ----------
ensure_state()

st.title("MedHack Operations Dashboard")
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
                LearningRate=0.1, TimeSkip=25, Discount=0.9, CloneCount=30, Seed=5
            )
            st.session_state.sim = st.session_state.qsim.Sim
            st.session_state.avsim = AVSimulator.AVSimulator(StateSeed=5)
            st.session_state.auto_run = False

    st.divider()
    st.subheader("Auto-run")
    auto_run_toggle = st.toggle("Auto-advance 1 tick/sec", value=st.session_state.auto_run)
    st.session_state.auto_run = auto_run_toggle
    if st.session_state.auto_run:
        st.success("▶ Running - tables update live")
    else:
        st.info("⏸ Paused - use 'Run ticks' to advance")

tab1, tab2, tab3, tab4 = st.tabs(["Ambulance", "Hospitals", "Map", "Benchmark"])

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
    st.subheader("Live Map: AV (Current Procedure) vs QTable (AI)")
    st.caption("Both sims started from the same seed - same hospitals, same patient spawns.")

    def image_to_base64(path: str) -> str:
        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:image/png;base64,{encoded}"

    hospital_icon  = image_to_base64("img/hospital.png")
    ambulance_icon = image_to_base64("img/ambulance.png")

    def make_map(sim, title):
        hdf = hospitals_df(sim).copy()
        adf = ambulances_df(sim).copy()
        hdf["icon_image"] = hospital_icon
        adf["icon_image"] = ambulance_icon

        h_layer = (
            alt.Chart(hdf).mark_image(width=60, height=60).encode(
                x=alt.X("X:Q", scale=alt.Scale(domain=[0, 36]), title=""),
                y=alt.Y("Y:Q", scale=alt.Scale(domain=[0, 36]), title=""),
                url=alt.Url("icon_image:N"),
                tooltip=[
                    alt.Tooltip("HospitalID:N"), alt.Tooltip("BedsTaken:Q"),
                    alt.Tooltip("BedCapacity:Q"), alt.Tooltip("Occupancy%:Q"),
                    alt.Tooltip("CodeYellow:N"),
                ],
            )
        )
        a_layer = (
            alt.Chart(adf).mark_image(width=25, height=25).encode(
                x=alt.X("X:Q", scale=alt.Scale(domain=[0, 36]), title=""),
                y=alt.Y("Y:Q", scale=alt.Scale(domain=[0, 36]), title=""),
                url=alt.Url("icon_image:N"),
                tooltip=[
                    alt.Tooltip("AmbulanceID:N"), alt.Tooltip("PatientID:N"),
                    alt.Tooltip("PatientSev:Q"), alt.Tooltip("DestinationHospital:N"),
                ],
            )
        )
        return (h_layer + a_layer).properties(
            title=title, height=500, width=500
        ).interactive()

    av_score = round(st.session_state.avsim.Sim.GetLongTermReward(), 1)
    qt_score = round(st.session_state.sim.GetLongTermReward(), 1)
    av_dead  = sum(1 for p in st.session_state.avsim.Sim.FinishedPatients if not p.Alive)
    qt_dead  = sum(1 for p in st.session_state.sim.FinishedPatients if not p.Alive)
    av_time  = st.session_state.avsim.Sim.Time
    qt_time  = st.session_state.sim.Time

    mc1, mc2 = st.columns(2)
    with mc1:
        st.metric("AV Score",  av_score)
        st.metric("AV Deaths", av_dead)
        st.caption(f"Tick {av_time}")
    with mc2:
        st.metric("QTable Score",  qt_score, delta=round(qt_score - av_score, 1))
        st.metric("QTable Deaths", qt_dead,  delta=qt_dead - av_dead, delta_color="inverse")
        st.caption(f"Tick {qt_time}")

    st.divider()

    col_left, col_right = st.columns(2)
    with col_left:
        st.altair_chart(
            make_map(st.session_state.avsim.Sim, "AV - Closest Valid Hospital"),
            use_container_width=True
        )
    with col_right:
        st.altair_chart(
            make_map(st.session_state.sim, "QTable - AI Dispatch"),
            use_container_width=True
        )

with tab4:
    st.subheader("AV vs QTable Benchmark")
    st.divider()

    # Fixed Q-learning hyperparameters 不要滑动的？
    FIXED_LR         = 0.1
    FIXED_TIMESKIP   = 25
    FIXED_DISCOUNT   = 0.9
    FIXED_CLONECOUNT = 30
    FIXED_SEED       = 5

    st.markdown(
        f"""
        **Fixed Q-learning params:**
            - LearningRate: `{FIXED_LR}`
            - TimeSkip: `{FIXED_TIMESKIP}`
            - Discount: `{FIXED_DISCOUNT}`
            - CloneCount: `{FIXED_CLONECOUNT}`
            - Seed (live sim init): `{FIXED_SEED}`
        """
    )

    st.divider() ########

    col1, col2, col3 = st.columns(3)
    with col1:
        num_seeds  = st.slider("Number of seeds", 2, 10, 5)
        seed_start = st.number_input("Starting seed", 1, 100, 1, step=1)
    with col2:
        playcap    = st.slider("Ticks per run (PLAYCAP)", 1, 100, 50, step=1)
        warmup_ticks = st.slider("QTable warmup ticks (pre-training)", 0, 200, 100, step=10,
                                  help="extra ticks to pre-train the QTable before the measured benchmark runs. More = better Q-values but slower.")
    with col3:
        disaster_lv = st.slider("Disaster frequency level", 1, 5, 3)

    seeds = list(range(int(seed_start), int(seed_start) + int(num_seeds)))

    if st.button("▶ Run Benchmark", type="primary", use_container_width=True):
        df = run_benchmark(
            seeds,
            playcap,
            disaster_lv,
            qtable_params=(FIXED_LR, FIXED_TIMESKIP, FIXED_DISCOUNT, FIXED_CLONECOUNT),
            warmup_ticks=warmup_ticks,
        )
        st.session_state.bench_df = df

    if "bench_df" in st.session_state:
        df = st.session_state.bench_df
        av_df = df[df["Simulator"].str.startswith("AV")]
        qt_df = df[df["Simulator"].str.startswith("QTable")]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("AV avg score",      f"{av_df['Score'].mean():.1f}", f"± {av_df['Score'].std():.1f} std")
        c2.metric("QTable avg score",  f"{qt_df['Score'].mean():.1f}", f"± {qt_df['Score'].std():.1f} std")
        c3.metric("AV avg deaths",     f"{av_df['Dead'].mean():.1f}",  f"± {av_df['Dead'].std():.1f} std")
        c4.metric("QTable avg deaths", f"{qt_df['Dead'].mean():.1f}",  f"± {qt_df['Dead'].std():.1f} std")

        st.divider()

        COLOR_SCALE = alt.Scale(
            domain=["AV (Current Procedure)", "QTable (AI)"],
            range=["#f4a261", "#2a9d8f"]
        )
        
        
        
        # score
        score_chart = (
            alt.Chart(df).mark_bar().encode(
                x=alt.X("Seed:O", title="Seed"),
                y=alt.Y("Score:Q", title="Final Score"),
                color=alt.Color("Simulator:N", scale=COLOR_SCALE),
                xOffset="Simulator:N",
                tooltip=["Seed:O", "Simulator:N", "Score:Q", "Treated:Q", "Alive:Q", "Dead:Q"]
            ).properties(title="Final score per seed - AV vs QTable (AI)", height=350)
        )
        st.altair_chart(score_chart, use_container_width=True)


        # wen ding xing
        box_chart = (
            alt.Chart(df).mark_boxplot(extent = "min-max", size=60).encode(
                x=alt.X("Simulator:N", title = ""),
                y=alt.Y("Score:Q", title="Score"),
                color=alt.Color("Simulator:N", scale = COLOR_SCALE, legend = None),
            ).properties(title="Score distribution - consistency comparison", height=350)
        )
        st.altair_chart(box_chart, use_container_width=True)

    
        dead_chart = (
            alt.Chart(df).mark_bar().encode(
                x=alt.X("Seed:O", title = "Seed"),
                    y=alt.Y("Dead:Q", title = "Patient Deaths"), 
                color=alt.Color("Simulator:N",scale = COLOR_SCALE),
                xOffset="Simulator:N",
                tooltip=["Seed:O", "Simulator:N", "Dead:Q",  "Alive:Q", "Treated:Q"]
            ).properties(title="Patient deaths per seed - AV vs QTable (AI)", height=300)
        )
        st.altair_chart(dead_chart, use_container_width=True)

        with st.expander("Raw results table"):
            st.dataframe(df, use_container_width=True)

if st.session_state.auto_run:
    tick_sim(1)
    time.sleep(1)
    st.rerun()