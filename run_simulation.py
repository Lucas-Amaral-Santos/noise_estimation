from qiskit import QuantumCircuit,QuantumRegister, transpile
from qiskit.providers.basic_provider import BasicSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2, Sampler


def run_simulation(qc, shots=100000):
    backend_sim = BasicSimulator()

    # Execute the circuit on the qasm simulator
    qc = transpile(qc, backend_sim, optimization_level=3)

    job_sim = backend_sim.run(qc, shots=shots)
    job_sim.wait_for_final_state(timeout=None, wait=5, callback=None)

    # Grab the results from the job.
    result_sim = job_sim.result()

    # Print the counts, which are contained in a Python dictionarychrome
    counts = result_sim.get_counts(qc)

    print('')
    print(f'RESULT EXECUTION ON SIMULATOR: ')
    print(counts)
    print('')
    print('')

    return counts, qc


def run_noise_simulation(qc, backend, shots=100000):
    # Execute the circuit on the qasm simulator
    qc = transpile(qc, backend, optimization_level=3)

    sampler = Sampler(backend)

    job = sampler.run([qc], shots=shots)

    result = job.result()[0].data.c.get_counts()

    print('')
    print(f'RESULT EXECUTION ON BACKEND: ')
    print(result)
    print('')
    print('')


    #job_sim = backend.run(qc, shots=shots)
    #job_sim.wait_for_final_state(timeout=None, wait=5, callback=None)

    # Grab the results from the job.
    #result_sim = job_sim.result()

    # Print the counts, which are contained in a Python dictionary

    return result, qc