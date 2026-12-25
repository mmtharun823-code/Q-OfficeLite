"""
Q-Office Lite
Quantum-assisted meeting-room allocation prototype.

Quantum component:
  A Hadamard-based circuit is executed with Qiskit AerSimulator.
  The measured bitstring selects among equally suitable available rooms.
  This is a simulator demonstration, not a claim of quantum advantage
  or physical quantum entropy.
"""
from datetime import datetime, time
import pandas as pd
import streamlit as st

from scheduler import allocate_meetings, validate_meetings
from quantum_rng import quantum_choice, simulator_status

st.set_page_config(page_title="Q-Office Lite", page_icon="⚛️", layout="wide")

def inject_quantum_theme():
    """Inject an animated, quantum-themed background with high-contrast readable UI styling."""
    st.html(
        """
<style>
        @keyframes quantumGradient {
            0%   { background-position: 0% 50%; }
            50%  { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        @keyframes gridDrift {
            0%   { transform: translate3d(0, 0, 0); }
            100% { transform: translate3d(60px, 60px, 0); }
        }
        @keyframes orbFloatOne {
            0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
            33%      { transform: translate3d(90px, -60px, 0) scale(1.12); }
            66%      { transform: translate3d(-50px, 50px, 0) scale(0.95); }
        }
        @keyframes orbFloatTwo {
            0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
            40%      { transform: translate3d(-110px, 70px, 0) scale(1.15); }
            75%      { transform: translate3d(60px, -50px, 0) scale(0.92); }
        }
        @keyframes orbFloatThree {
            0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
            50%      { transform: translate3d(70px, 80px, 0) scale(1.1); }
        }
        @keyframes orbitSpin {
            from { transform: rotate(0deg); }
            to   { transform: rotate(360deg); }
        }
        @keyframes orbitSpinReverse {
            from { transform: rotate(360deg); }
            to   { transform: rotate(0deg); }
        }
        @keyframes particleRise {
            0%   { transform: translate3d(0, 108vh, 0) scale(0.7); opacity: 0; }
            12%  { opacity: 0.9; }
            85%  { opacity: 0.7; }
            100% { transform: translate3d(28px, -12vh, 0) scale(1.2); opacity: 0; }
        }

        /* Animated quantum gradient canvas */
        html, body, .stApp {
            background: linear-gradient(-45deg, #040714, #0b183a, #11264f, #0b3a54, #1c1347, #050a1e);
            background-size: 320% 320%;
            animation: quantumGradient 18s ease infinite;
            color: #f1f5f9 !important;
        }
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background: transparent !important;
        }
        header[data-testid="stHeader"] {
            background: rgba(4, 8, 22, 0.35) !important;
            backdrop-filter: blur(8px);
        }
        header[data-testid="stHeader"] * {
            color: #e2e8f0 !important;
        }

        /* Fixed animated background layer (grid, glowing orbs, Bloch-style rings, qubit particles) */
        .quantum-bg {
            position: fixed;
            inset: 0;
            overflow: hidden;
            pointer-events: none;
            z-index: 0;
        }
        .quantum-grid {
            position: absolute;
            inset: -60px;
            background-image:
                linear-gradient(rgba(56, 189, 248, 0.08) 1px, transparent 1px),
                linear-gradient(90deg, rgba(129, 140, 248, 0.08) 1px, transparent 1px);
            background-size: 60px 60px;
            animation: gridDrift 22s linear infinite;
            mask-image: radial-gradient(circle at 50% 45%, rgba(0, 0, 0, 0.9), rgba(0, 0, 0, 0.2) 80%);
        }
        .quantum-orb {
            position: absolute;
            border-radius: 50%;
            filter: blur(68px);
            opacity: 0.42;
            will-change: transform;
        }
        .orb-1 {
            width: 440px;
            height: 440px;
            top: -80px;
            left: 10%;
            background: radial-gradient(circle, #06b6d4, rgba(6, 182, 212, 0));
            animation: orbFloatOne 20s ease-in-out infinite;
        }
        .orb-2 {
            width: 480px;
            height: 480px;
            bottom: -120px;
            right: 6%;
            background: radial-gradient(circle, #7c3aed, rgba(124, 58, 237, 0));
            animation: orbFloatTwo 24s ease-in-out infinite;
        }
        .orb-3 {
            width: 360px;
            height: 360px;
            top: 38%;
            left: 48%;
            background: radial-gradient(circle, #2563eb, rgba(37, 99, 235, 0));
            animation: orbFloatThree 17s ease-in-out infinite;
        }

        /* Rotating orbital rings inspired by qubits / Bloch sphere */
        .quantum-ring {
            position: absolute;
            border-radius: 50%;
            border: 1.5px dashed rgba(56, 189, 248, 0.28);
            box-shadow: 0 0 24px rgba(56, 189, 248, 0.08);
        }
        .quantum-ring::after {
            content: "";
            position: absolute;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            top: -5px;
            left: 50%;
            margin-left: -5px;
            background: #67e8f9;
            box-shadow: 0 0 14px 4px rgba(103, 232, 249, 0.75);
        }
        .ring-1 {
            width: 380px;
            height: 380px;
            top: 8%;
            right: -90px;
            animation: orbitSpin 32s linear infinite;
        }
        .ring-2 {
            width: 280px;
            height: 280px;
            bottom: 6%;
            left: 14%;
            border-color: rgba(167, 139, 250, 0.28);
            animation: orbitSpinReverse 26s linear infinite;
        }
        .ring-2::after {
            background: #c4b5fd;
            box-shadow: 0 0 14px 4px rgba(196, 181, 253, 0.75);
        }

        /* Floating qubit particles */
        .q-dot {
            position: absolute;
            bottom: 0;
            width: 5px;
            height: 5px;
            border-radius: 50%;
            background: #67e8f9;
            box-shadow: 0 0 10px 2px rgba(103, 232, 249, 0.8);
            animation: particleRise linear infinite;
        }
        .d1  { left: 8%;  animation-duration: 14s; animation-delay: 0s;  width: 4px; height: 4px; }
        .d2  { left: 19%; animation-duration: 18s; animation-delay: -4s; background: #a78bfa; box-shadow: 0 0 10px 2px rgba(167, 139, 250, 0.8); }
        .d3  { left: 31%; animation-duration: 15s; animation-delay: -9s; }
        .d4  { left: 44%; animation-duration: 21s; animation-delay: -2s; width: 6px; height: 6px; background: #38bdf8; }
        .d5  { left: 56%; animation-duration: 16s; animation-delay: -11s; background: #c4b5fd; box-shadow: 0 0 10px 2px rgba(196, 181, 253, 0.8); }
        .d6  { left: 68%; animation-duration: 19s; animation-delay: -6s; }
        .d7  { left: 79%; animation-duration: 13s; animation-delay: -3s; width: 4px; height: 4px; background: #2dd4bf; box-shadow: 0 0 10px 2px rgba(45, 212, 191, 0.8); }
        .d8  { left: 89%; animation-duration: 17s; animation-delay: -13s; }
        .d9  { left: 25%; animation-duration: 23s; animation-delay: -15s; width: 3px; height: 3px; }
        .d10 { left: 74%; animation-duration: 20s; animation-delay: -8s; background: #818cf8; box-shadow: 0 0 10px 2px rgba(129, 140, 248, 0.8); }

        /* Keep main content above background inside a readable frosted-glass surface */
        [data-testid="stMain"] {
            position: relative;
            z-index: 1;
        }
        [data-testid="stMainBlockContainer"],
        .block-container {
            position: relative;
            z-index: 1;
            background: rgba(4, 9, 24, 0.58);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            border: 1px solid rgba(56, 189, 248, 0.22);
            border-radius: 18px;
            padding: 2rem 2.2rem 2.2rem !important;
            margin-top: 1.2rem;
            margin-bottom: 1.8rem;
            box-shadow: 0 18px 50px rgba(0, 0, 0, 0.45);
        }
        [data-testid="stExpandSidebarButton"] button,
        [data-testid="collapsedControl"] button {
            color: #e0f2fe !important;
        }

        /* Sidebar frosted dark glass */
        section[data-testid="stSidebar"] {
            background: rgba(5, 11, 28, 0.82) !important;
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border-right: 1px solid rgba(56, 189, 248, 0.2);
            z-index: 2;
        }
        section[data-testid="stSidebar"] > div {
            background: transparent !important;
        }

        /* High-contrast readable typography */
        .block-container h1,
        .block-container h2,
        .block-container h3,
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: #ffffff !important;
            text-shadow: 0 2px 12px rgba(56, 189, 248, 0.22);
        }
        .block-container p,
        .block-container li,
        .block-container label,
        .block-container span,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] li,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span {
            color: #f1f5f9;
        }
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #cbd5e1 !important;
        }
        hr {
            border-color: rgba(56, 189, 248, 0.22) !important;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background: rgba(11, 22, 50, 0.72);
            border: 1px solid rgba(56, 189, 248, 0.28);
            border-radius: 14px;
            padding: 1rem 1.2rem;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.28);
        }
        [data-testid="stMetricLabel"] p {
            color: #bae6fd !important;
            font-weight: 500;
        }
        [data-testid="stMetricValue"] {
            color: #ffffff !important;
        }

        /* Alerts (st.info / st.error) */
        [data-testid="stAlert"] {
            background: rgba(12, 30, 62, 0.8) !important;
            border: 1px solid rgba(56, 189, 248, 0.35) !important;
            border-radius: 12px;
        }
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] div {
            color: #f0f9ff !important;
        }

        /* Code block (circuit diagram) */
        [data-testid="stCodeBlock"],
        [data-testid="stCodeBlock"] pre {
            background: rgba(6, 13, 34, 0.88) !important;
            border: 1px solid rgba(56, 189, 248, 0.28) !important;
            border-radius: 12px !important;
        }
        [data-testid="stCodeBlock"] code {
            color: #67e8f9 !important;
            font-weight: 500;
        }

        /* Buttons */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #0891b2, #4f46e5) !important;
            border: 1px solid rgba(103, 232, 249, 0.45) !important;
            color: #ffffff !important;
            font-weight: 600;
            border-radius: 12px;
            box-shadow: 0 6px 22px rgba(14, 165, 233, 0.32);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        .stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 28px rgba(56, 189, 248, 0.45);
        }
        [data-testid="stDownloadButton"] > button {
            background: rgba(12, 25, 58, 0.85) !important;
            border: 1px solid rgba(56, 189, 248, 0.45) !important;
            color: #e0f2fe !important;
            font-weight: 600;
            border-radius: 12px;
        }
        [data-testid="stDownloadButton"] > button:hover {
            background: rgba(14, 116, 144, 0.45) !important;
            color: #ffffff !important;
        }

        /* Crisp framing around tables/data editors without breaking canvas text rendering */
        [data-testid="stDataFrame"],
        [data-testid="stDataEditor"] {
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(56, 189, 248, 0.28);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.32);
        }

        @media (prefers-reduced-motion: reduce) {
            html, body, .stApp, .quantum-grid, .quantum-orb, .quantum-ring, .q-dot {
                animation: none !important;
            }
        }
        </style>
        <div class="quantum-bg" aria-hidden="true">
            <div class="quantum-grid"></div>
            <div class="quantum-orb orb-1"></div>
            <div class="quantum-orb orb-2"></div>
            <div class="quantum-orb orb-3"></div>
            <div class="quantum-ring ring-1"></div>
            <div class="quantum-ring ring-2"></div>
            <span class="q-dot d1"></span>
            <span class="q-dot d2"></span>
            <span class="q-dot d3"></span>
            <span class="q-dot d4"></span>
            <span class="q-dot d5"></span>
            <span class="q-dot d6"></span>
            <span class="q-dot d7"></span>
            <span class="q-dot d8"></span>
            <span class="q-dot d9"></span>
            <span class="q-dot d10"></span>
        </div>
        """
    )

inject_quantum_theme()

st.title("⚛️ Q-Office Lite")
st.subheader("Quantum-assisted smart meeting-room allocation")
st.caption("A prototype for reducing room conflicts and making equal-choice allocation transparent.")

with st.sidebar:
    st.header("Project information")
    st.write("**Domain:** Quantum Computing + Business Operations")
    st.write("**Quantum concept:** Hadamard gate and measurement")
    st.write("**Execution:** Qiskit Aer simulator")
    st.info("The quantum circuit is used as a tie-breaker when multiple rooms are equally suitable. Scheduling constraints are checked classically.")
    st.write("**Backend status:**", simulator_status())

st.markdown("### 1. Meeting requests")
st.write("Edit the sample requests or replace them with your own. Use 24-hour time (HH:MM).")

sample = pd.DataFrame([
    {"meeting_id": "M001", "title": "Product planning", "team": "Product", "date": "2026-12-26", "start": "09:00", "end": "10:00", "attendees": 6},
    {"meeting_id": "M002", "title": "Client review", "team": "Sales", "date": "2026-12-26", "start": "09:00", "end": "10:00", "attendees": 8},
    {"meeting_id": "M003", "title": "Sprint retrospective", "team": "Engineering", "date": "2026-12-26", "start": "10:00", "end": "11:00", "attendees": 5},
    {"meeting_id": "M004", "title": "Design discussion", "team": "Design", "date": "2026-12-26", "start": "09:30", "end": "10:30", "attendees": 4},
])
rooms = pd.DataFrame([
    {"room": "Orion", "capacity": 8},
    {"room": "Nova", "capacity": 8},
    {"room": "Atlas", "capacity": 10},
    {"room": "Zenith", "capacity": 5},
])

meetings = st.data_editor(sample, num_rows="dynamic", use_container_width=True, key="meetings")
st.markdown("### 2. Available rooms")
rooms_edit = st.data_editor(rooms, num_rows="dynamic", use_container_width=True, key="rooms")

st.markdown("### 3. Run allocation")
col1, col2 = st.columns([1, 2])
with col1:
    run = st.button("⚛️ Allocate meeting rooms", type="primary", use_container_width=True)
with col2:
    st.caption("Meetings are sorted by start time. A room must have enough capacity and no overlapping booking.")

if run:
    try:
        normalized = meetings.to_dict(orient="records")
        room_records = rooms_edit.to_dict(orient="records")
        errors = validate_meetings(normalized, room_records)
        if errors:
            for err in errors:
                st.error(err)
        else:
            quantum_events = []
            def chooser(options):
                chosen, meta = quantum_choice(options)
                quantum_events.append(meta)
                return chosen

            results = allocate_meetings(normalized, room_records, chooser)
            out = pd.DataFrame(results)
            st.session_state["allocation_results"] = out
            st.session_state["quantum_events"] = quantum_events
    except Exception as exc:
        st.exception(exc)

if "allocation_results" in st.session_state:
    out = st.session_state["allocation_results"]
    events = st.session_state["quantum_events"]
    st.markdown("### 4. Allocation results")
    st.dataframe(out, use_container_width=True, hide_index=True)
    allocated = int((out["status"] == "Allocated").sum()) if not out.empty else 0
    unallocated = int((out["status"] != "Allocated").sum()) if not out.empty else 0
    a, b, c = st.columns(3)
    a.metric("Meetings allocated", allocated)
    b.metric("Not allocated", unallocated)
    c.metric("Quantum tie-break events", len(events))
    st.markdown("### 5. Quantum experiment log")
    if events:
        st.dataframe(pd.DataFrame(events), use_container_width=True, hide_index=True)
    else:
        st.info("No tie occurred in this run. Add simultaneous meetings to demonstrate the quantum tie-breaker.")
    st.download_button(
        "Download allocation CSV",
        data=out.to_csv(index=False).encode("utf-8"),
        file_name="qoffice_allocation_results.csv",
        mime="text/csv",
    )
    st.caption("Interpretation: the simulator demonstrates quantum measurement behavior. It does not show that the system is faster or better than a classical scheduler.")

st.divider()
st.markdown("### How the quantum part works")
st.write(
    "A qubit starts in |0⟩. The Hadamard (H) gate creates an equal superposition. "
    "Measurement returns a classical bit (0 or 1). The measured bits are converted "
    "to an index to choose between equally suitable rooms. Qiskit Aer simulates this circuit."
)
st.code("q0: |0⟩ ── H ── Measure ── c0", language="text")
st.caption("Prepared as an educational internship prototype. Replace sample data with authorized company data only.")
