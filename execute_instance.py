
from qiskit_ibm_runtime.fake_provider import FakeMarrakesh, FakePittsburgh, FakeCusco, FakeAachen, FakeBrussels, FakeFez, FakeGeneva, FakeKawasaki, FakeKingston, FakeKyiv, FakeKyoto
from qiskit_ibm_runtime import QiskitRuntimeService

from grover_test import grover_qb
from wraper_noise_estimation import get_backend_error_info, get_circuit_noise
from plot import plot_counts
from qiskit.quantum_info import state_fidelity, hellinger_fidelity
import pandas as pd
from run_simulation import run_simulation, run_noise_simulation
from qiskit.circuit.random import random_circuit


service = QiskitRuntimeService(
    channel='ibm_quantum_platform',
    token='GGhRMuGWLSBRnUB38rXOVElw5GsmTiT-0Q-bNEnHijxq',
)

backends = [FakeMarrakesh(), FakePittsburgh(), FakeCusco(), FakeAachen(), FakeBrussels(), FakeFez(), FakeGeneva(), FakeKawasaki(), FakeKingston(), FakeKyiv(), FakeKyoto()]

print("Backends:", [b.name for b in backends])
df = pd.DataFrame(columns=["backend", "n", "z_count", "cx_count", "depth", "num_total", "num_meas", "basis_gates", "t1", "t2", "redout_err", "perr_01", "perr_10", "redout_lenght", "error_cx", "error_sgate", "error_time", "error_measurement", "error_total_qubits", "error_total", "hellinger_fidelity"])

for b in backends:

    for n in range(3, 10):

        for d in range(3, 8):

            for _ in range(5):
                t1, t2, readout_error, prob_meas0_prep1, prob_meas1_prep0, readout_error = get_backend_error_info(b)

                try:
                    circuit = random_circuit(n, d, measure=True)

                    error_cx, error_sgate, error_time, error_measurement, error_total, error_total_qubits = get_circuit_noise(circuit, b)

                    # Simulação com ruído
                    counts_noise, qc = run_noise_simulation(circuit, backend=b)

                    # Simulação ideal
                    counts_sim, qc = run_simulation(circuit)

                    fidelity = hellinger_fidelity(counts_sim, counts_noise)

                    z_count = qc.count_ops().get("z", 0)
                    cx_count = qc.count_ops().get("cx", 0)
                    n_meas = qc.count_ops().get("measure", 0)
                    depth = qc.depth()
                    num_total_gates = qc.count_ops()

                    NON_GATES = {"measure", "measure_2", "reset", "delay", "barrier",
                    "if_else", "for_loop", "switch_case", "while_loop", "id"}
                    basis_gates = [g for g in b.operation_names if g not in NON_GATES]
                    print(basis_gates)

                except Exception as e:
                    # recomeçar a simulação se ocorrer um erro
                    print(f"Erro ao simular no backend {b.name} com n={n}, d={d}: {e}. Recomeçando a simulação...")
                    continue


                df.loc[len(df)] = [b.name, n, z_count, cx_count, depth, num_total_gates, n_meas, basis_gates, t1, t2, readout_error, prob_meas0_prep1, prob_meas1_prep0, readout_error, error_cx, error_sgate, error_time, error_measurement, error_total_qubits, error_total, fidelity]

df.to_excel("database_circuit_noise.xlsx")

