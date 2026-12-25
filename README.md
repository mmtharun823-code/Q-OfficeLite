# Q-Office Lite
**Quantum-Assisted Smart Meeting-Room Allocation System Using IBM Qiskit**

## Project summary
Q-Office Lite is an educational prototype for allocating meeting rooms while respecting room capacity and time-conflict constraints. A classical, explainable scheduling routine identifies valid rooms. When multiple equally suitable rooms remain, a Hadamard-gate circuit is measured using Qiskit Aer and its output is used as a tie-break.

## Quantum concept
A qubit prepared in `|0>` is acted on by a Hadamard gate `H`, creating an equal superposition. Measurement produces a classical bit. For multiple choices, the app uses enough qubits to encode an index. The current modulo mapping is intentionally simple and can introduce a small bias for non-power-of-two option counts.

**Important:** Qiskit Aer is a simulator. This project does not claim physical quantum entropy, quantum advantage, or faster scheduling. If Qiskit is unavailable, the app transparently labels a classical fallback.

## Run locally
1. Install Python 3.10 or later.
2. Create and activate a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Run `streamlit run app.py`.
5. Open the local URL printed by Streamlit.

## Test scheduling logic
Run `python -m unittest -v`.

Latest local run (2026-12-25, Python 3.14.6): `5/5` tests passed in `0.014s` (see `TEST_RESULTS.txt`).

## Sample data & tie-break demo
The default rooms in `app.py` include two equal-capacity rooms (`Orion` and `Nova`, capacity `8`), alongside `Atlas` (`10`) and `Zenith` (`5`), so running the app with the default requests triggers overlapping conflict handling and equal-capacity tie-break events out of the box.

## Repository / Live Demo URL
- GitHub Repository: https://github.com/mmtharun823-code/Q-OfficeLite

## Files
- `app.py` — Streamlit interface
- `scheduler.py` — validation and conflict-aware allocation
- `quantum_rng.py` — Qiskit Aer quantum measurement tie-break
- `test_scheduler.py` — unit tests
- `requirements.txt` — dependencies

## Limitations and future work
The current scheduler is greedy, uses sample data, and does not model recurring meetings, employee calendars, room equipment, access control, or multi-objective optimization. Future work could add authentication, a database, calendar integration, richer constraints, bias-aware sampling, and optional IBM Quantum hardware execution subject to account access and queue availability.

## Academic integrity and acknowledgements
This is a generated starter implementation prepared with AI assistance. The submitting intern must review, run, understand, personalize, and accurately report the actual results before submission. Acknowledge AI assistance and any external libraries or references according to the internship guidelines. Do not claim tests or screenshots that you have not personally produced.
