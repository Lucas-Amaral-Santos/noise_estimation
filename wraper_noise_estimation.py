from qiskit import transpile
from ted_qc import ibm_circuit_error


def get_backend_error_info(backend):
    qubit_index = backend.num_qubits - 1  # Replace with your qubit index
    qubit_props = backend.properties().qubit_property(qubit_index)

    t1 = qubit_props.get("T1", (None,))[0]
    t2 = qubit_props.get("T2", (None,))[0]
    readout_error = qubit_props.get("readout_error", (None,))[0]
    prob_meas0_prep1 = qubit_props.get("prob_meas0_prep1", (None,))[0]
    prob_meas1_prep0 = qubit_props.get("prob_meas1_prep0", (None,))[0]
    readout_length = qubit_props.get("readout_length", (None,))[0]

    return t1, t2, readout_error, prob_meas0_prep1, prob_meas1_prep0, readout_error

def get_circuit_noise(circuit, backend):
    qc = transpile(circuit, backend=backend, optimization_level=3)
    # retorna error.cx error.sgate error.time error.measurement error.total error.total_qubits
    res = ibm_circuit_error(qc, backend)
    return res.cx, res.sgate, res.time, res.measurement, res.total, res.total_qubits

def get_best_backend(circuit, backends):
    # Erro estimado por backend
    results = []
    for bk in backends:
        try:
            qc = transpile(circuit, backend=bk, optimization_level=3)
            results.append((bk, qc, ibm_circuit_error(qc, backend=bk)))
        except Exception as e:
            print(f"{bk.name}: falhou ({type(e).__name__}: {e})")

    for bk, qc, err in results:
        print(f"\nBackend: {bk.name}")
        print(f"  total_error = {err.total}, physical qubits = {err.qubit_list}")
        print(f"  CX_error = {err.cx}")
        print(f"  SGATE_error = {err.sgate}")
        print(f"  TIME_error = {err.time}")
        print(f"  MEASUREMENT_error = {err.measurement}")

    if not results:
        raise RuntimeError("Nenhum backend pôde ser avaliado.")

    best = min(results, key=lambda r: r[2].total)[0]
    print(f"\nSimulação com ruído usando: {best.name}")
    return best