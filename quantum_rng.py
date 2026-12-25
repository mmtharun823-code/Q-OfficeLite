"""Qiskit Aer based quantum measurement tie-breaker."""
import math

def simulator_status():
    try:
        import qiskit
        import qiskit_aer
        return f"Qiskit {qiskit.__version__} | Aer {qiskit_aer.__version__}"
    except Exception:
        return "Qiskit Aer not installed — install requirements.txt"

def quantum_choice(options):
    """Choose one option using H-gate measurement on Qiskit Aer.

    Modulo mapping is simple for a teaching demo and can introduce a tiny
    statistical bias when option count is not a power of two.
    """
    if not options:
        raise ValueError("No options supplied")
    if len(options) == 1:
        return options[0], {"method": "No tie", "options": 1, "measured_bits": "N/A", "selected": options[0]}
    try:
        from qiskit import QuantumCircuit, transpile
        from qiskit_aer import AerSimulator
        n = max(1, math.ceil(math.log2(len(options))))
        qc = QuantumCircuit(n, n)
        for q in range(n):
            qc.h(q)
        qc.measure(range(n), range(n))
        backend = AerSimulator()
        compiled = transpile(qc, backend)
        result = backend.run(compiled, shots=1).result()
        counts = result.get_counts(compiled)
        bitstring = next(iter(counts)).replace(" ", "")
        index = int(bitstring, 2) % len(options)
        selected = options[index]
        return selected, {
            "method": "Qiskit Aer H-gate measurement",
            "options": len(options),
            "measured_bits": bitstring,
            "selected": selected,
            "circuit": "H on each qubit, then measurement"
        }
    except Exception as exc:
        # Transparent fallback keeps the application usable if dependencies fail.
        import secrets
        index = secrets.randbelow(len(options))
        selected = options[index]
        return selected, {
            "method": "Classical fallback (Qiskit unavailable/error)",
            "options": len(options),
            "measured_bits": "N/A",
            "selected": selected,
            "note": str(exc)[:180]
        }
