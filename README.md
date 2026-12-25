<div align="center">

# ⚛️ Q-Office Lite

### Quantum-Assisted Smart Meeting-Room Allocation System

*Combining explainable classical scheduling with an IBM Qiskit Hadamard measurement tie-breaker inside an interactive Streamlit web app.*

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/IBM%20Qiskit-2.x-6929C4?style=for-the-badge&logo=qiskit&logoColor=white" alt="IBM Qiskit" />
  <img src="https://img.shields.io/badge/Qiskit%20Aer-Simulator-00B4D8?style=for-the-badge" alt="Qiskit Aer Simulator" />
  <img src="https://img.shields.io/badge/Pandas-Data%20Engine-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas" />
  <img src="https://img.shields.io/badge/Unit%20Tests-5%2F5%20Passing-22C55E?style=for-the-badge" alt="Unit Tests 5/5 Passing" />
</p>

<p>
  <a href="#why-q-office-lite">Overview</a> •
  <a href="#system-architecture">Architecture</a> •
  <a href="#how-the-quantum-part-works">Quantum Logic</a> •
  <a href="#walkthrough-example">Example</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#limitations--roadmap">Roadmap</a>
</p>

</div>

---

## 💡 Why Q-Office Lite?

Booking meeting rooms manually breaks down fast when multiple teams request overlapping slots:

| ❌ Manual Pain Point | ✅ How Q-Office Lite Solves It |
| :--- | :--- |
| Double-booked rooms at peak hours | Checks half-open time intervals (`09:00–10:00` and `10:00–11:00` never collide) |
| Large teams squeezed into tiny rooms | Filters strictly by `room capacity >= attendees` and selects the smallest fit |
| Arbitrary tie-breaks between identical rooms | Uses a **Qiskit Aer Hadamard circuit** measurement when equal-size rooms tie |
| Hard-to-audit scheduling decisions | Displays a status reason, quantum experiment log, and one-click **CSV export** |

> [!NOTE]
> **Educational prototype honesty:** Q-Office Lite runs on **Qiskit Aer** (a classical simulator of quantum circuits). It demonstrates quantum state preparation, superposition, and measurement inside a real workflow — it does **not** claim physical quantum entropy, QAOA optimization, or quantum speedup.

---

## ✨ Key Features

- **🖥️ Interactive Data Editors** — Edit meeting requests and room capacities directly in the browser (`st.data_editor`).
- **✅ Strict Input Validation** — Verifies unique meeting IDs, `YYYY-MM-DD` dates, `HH:MM` 24-hour times, positive attendee counts, and positive room capacities.
- **🧠 Explainable Classical Scheduler** — Sorts meetings chronologically, prevents overlaps, and always prefers the smallest room that fits.
- **⚛️ Quantum Measurement Tie-Breaker** — When two or more best-fit rooms share the same capacity, applies Hadamard (`H`) gates, measures via `AerSimulator`, and logs the bitstring.
- **🛡️ Graceful Classical Fallback** — If Qiskit Aer cannot load on a machine, transparently falls back to Python `secrets.randbelow()` and labels the fallback explicitly in the log.
- **📊 Metrics, Log & CSV Export** — Summarizes allocated meetings, unallocated meetings, tie-break count, full experiment metadata, and downloadable `qoffice_allocation_results.csv`.
- **🌌 Animated Quantum Dark Theme** — Custom frosted-glass UI with drifting grid, glowing orbs, Bloch-sphere-inspired orbital rings, and high-contrast typography.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["👤 User edits Meetings & Rooms<br/>(Streamlit UI — app.py)"] --> B{"🔍 Validate Inputs<br/>(scheduler.py)"}
    B -- "Invalid fields" --> E["⚠️ Show Validation Errors"]
    B -- "Valid" --> C["📅 Sort by Date, Start Time, ID"]
    C --> D["🏢 Filter Free Rooms<br/>with capacity >= attendees"]
    D -- "None free" --> U["❌ Mark Unallocated"]
    D -- "Candidates found" --> F{"⚖️ Tie on smallest<br/>suitable capacity?"}
    F -- "No (1 best room)" --> G["✅ Assign Room Directly"]
    F -- "Yes (2+ tied rooms)" --> Q["⚛️ Qiskit Aer Circuit<br/>(quantum_rng.py)"]
    Q -- "H-gate + Measure" --> R["🎲 Map Bitstring → Room Index"]
    Q -. "If Qiskit unavailable" .-> FB["🛡️ Classical Fallback<br/>(secrets.randbelow)"]
    FB --> R
    R --> G
    G --> O["📊 Results Table + Metrics +<br/>Quantum Experiment Log + CSV"]
    U --> O
```

---

## ⚛️ How the Quantum Part Works

When **multiple rooms are equally suitable**, Q-Office Lite breaks the tie in **3 simple steps**:

```text
Single-qubit tie (2 equal rooms):

q0: |0⟩ ──[ H ]── Measure ──► c0 (0 or 1)
```

1. **Initialize** `n = ceil(log2(k))` qubits in the basis state `|0⟩` for `k` tied rooms.
2. **Apply Hadamard (`H`)** to every qubit to create an equal superposition — for one qubit:
   $$H|0\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}}$$
3. **Measure** with `AerSimulator` (`shots=1`), read the classical bitstring, and pick `options[int(bitstring, 2) % len(options)]`.

| What This Demonstrates | What It Does **Not** Claim |
| :--- | :--- |
| Superposition via Hadamard gates | Quantum advantage or faster scheduling |
| Circuit transpilation & simulation in Qiskit Aer | Physical IBM Quantum hardware execution |
| Turning a measured bitstring into a classical app decision | Unbiased sampling for non-power-of-two counts *(modulo mapping can add slight bias)* |

---

## 🧪 Walkthrough Example

The default sample data in `app.py` includes **two equal-capacity rooms** (`Orion` and `Nova`, capacity `8`) alongside `Atlas (10)` and `Zenith (5)` so conflict resolution **and** tie-breaking happen immediately on the first click:

| ID | Time | Attendees | Valid Best-Fit Rooms | Outcome (Illustrative) |
| :--- | :--- | :---: | :--- | :--- |
| `M001` | `09:00–10:00` | 6 | `Orion (8)`, `Nova (8)` | ⚛️ **Tie-break #1** → e.g. `Orion` |
| `M002` | `09:00–10:00` | 8 | `Nova (8)` *(overlap removed)* | ✅ `Nova` — zero conflict with `M001` |
| `M004` | `09:30–10:30` | 4 | `Zenith (5)` *(sorted before `M003`)* | ✅ `Zenith` — smallest room that fits |
| `M003` | `10:00–11:00` | 5 | `Orion (8)`, `Nova (8)` *(`Zenith` busy)* | ⚛️ **Tie-break #2** → adjacent slot allowed |

> *Because tie-breaks are measured dynamically, the exact room picked between `Orion` and `Nova` can vary between runs.*

---

## 📁 Project Structure

```text
Q-OfficeLite/
├── app.py                                 # Streamlit UI, animated quantum theme & workflow
├── scheduler.py                           # Validation, overlap check & greedy allocation
├── quantum_rng.py                         # Qiskit Aer H-gate tie-breaker & classical fallback
├── test_scheduler.py                      # Unit tests for classical scheduling logic
├── requirements.txt                       # Python dependencies
├── .streamlit/
│   └── config.toml                        # Dark theme config for tables, menus & controls
├── .gitignore                             # Excludes caches, venvs, secrets & temp files
├── .gitattributes                         # Keeps PDF/DOCX/PPTX binary-safe on Windows
├── TEST_RESULTS.txt                       # Latest local unittest output & versions
├── SUBMISSION_CHECKLIST.txt               # Internship submission progress tracker
├── QOfficeLite_Project_Report.docx        # Editable project report draft
├── QOfficeLite_Project_Report.pdf         # PDF report draft
└── QOfficeLite_Project_Presentation.pptx  # Presentation deck draft
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** (verified locally on Python `3.14.6`)
- `pip`

### 1. Clone the repository
```bash
git clone https://github.com/mmtharun823-code/Q-OfficeLite.git
cd Q-OfficeLite
```

### 2. Create a virtual environment & install dependencies

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Launch the app
```bash
streamlit run app.py
```
Open the local URL printed in your terminal (usually `http://localhost:8501`) and click **⚛️ Allocate meeting rooms**.

> [!TIP]
> **Windows Application Control note:** On some locked-down Windows machines, `qiskit._accelerate` DLL loading may be blocked by an Application Control policy. The app still runs cleanly using its labeled classical fallback — to capture a genuine **Qiskit Aer** measurement log, run the repo in **Google Colab**, **WSL/Linux**, or **Streamlit Community Cloud**.

---

## ✅ Running Unit Tests

```bash
python -m unittest -v
```

<details>
<summary><b>📋 Latest Verified Test Output (2026-12-25)</b></summary>

```text
Environment: Python 3.14.6 | streamlit 1.69.0 | pandas 3.0.3 | qiskit 2.6.3 | qiskit-aer 0.18.4

test_actual_overlap (test_scheduler.SchedulerTests.test_actual_overlap) ... ok
test_adjacent_meetings_do_not_overlap (test_scheduler.SchedulerTests.test_adjacent_meetings_do_not_overlap) ... ok
test_capacity_and_assignment (test_scheduler.SchedulerTests.test_capacity_and_assignment) ... ok
test_conflicting_meetings_get_different_rooms (test_scheduler.SchedulerTests.test_conflicting_meetings_get_different_rooms) ... ok
test_invalid_time (test_scheduler.SchedulerTests.test_invalid_time) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.014s

OK
```
*(See [`TEST_RESULTS.txt`](TEST_RESULTS.txt). Automated tests cover the classical scheduler module, not the live Streamlit UI or Qiskit backend.)*

</details>

---

## 🧭 Limitations & Roadmap

**Current limitations:**
- Uses a greedy single-pass scheduler (not globally optimal) and in-memory sample data.
- Does not model recurring meetings, employee calendars, room equipment, or authentication.
- Modulo mapping can introduce slight statistical bias when tied room count isn't a power of 2.

**Planned future work:**
- [ ] Rejection sampling for strictly unbiased multi-choice tie-breaks
- [ ] Persistent database storage & user authentication
- [ ] Calendar integration, recurring bookings & equipment constraints
- [ ] Unit tests for `quantum_rng.py` and UI smoke tests
- [ ] Optional IBM Quantum real-hardware backend execution (subject to account & queue access)

---

## 📚 References & Academic Integrity

- [IBM Quantum Documentation](https://quantum.cloud.ibm.com/docs/en)
- [Qiskit Documentation](https://qiskit.qotlabs.org/docs)
- [Qiskit Aer Repository](https://github.com/Qiskit/qiskit-aer)
- [Streamlit Documentation](https://docs.streamlit.io/)

> [!IMPORTANT]
> **Academic integrity & AI disclosure:** This repository started from an AI-assisted prototype prepared for an educational Quantum Computing internship. The submitting intern reviews, runs, understands, personalizes, and accurately reports actual results — disclosing AI assistance and external libraries per internship guidelines. Do not claim tests, cloud deployments, or screenshots that were not personally produced.

---

<div align="center">

**Built with ⚛️ Qiskit & 🎈 Streamlit** · [Repository](https://github.com/mmtharun823-code/Q-OfficeLite)

</div>
