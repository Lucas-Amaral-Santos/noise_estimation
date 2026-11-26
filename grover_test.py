import numpy as np
from qiskit import QuantumCircuit,QuantumRegister, transpile
from qiskit.providers.basic_provider import BasicSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2, Sampler
from qiskit_aer import Aer
from wraper_noise_estimation import get_best_backend
from ted_qc import *
from plot import plot_counts

from qiskit.circuit.library import  ZGate

class grover_qb(object):
    def __init__(self, n, x):
        self.n=n
        self.x = x

    def get_n(self):
        return self.n
    
    def get_x(self):
        return self.x

    def Oraculo(self):
        qc = QuantumCircuit(self.n, name = 'Oraculo')
        x_bin = bin(self.x)[2:].zfill(self.n)

        for indx in range(self.n):
            if x_bin[self.n-1-indx] == '0':
                qc.x(indx) 

        if self.n == 1:
            qc.z(0)
        else:
            qc.append(ZGate().control(self.n-1), range(self.n))

        for indx in range(self.n):
            if x_bin[self.n-1-indx] == '0':
                qc.x(indx)

        return qc

    def Mirror(self):
        datos = QuantumRegister(self.n, name = 'q')
        qc=QuantumCircuit(datos, name = 'Mirror')

        qc.h(datos)
        qc.x(datos)

        if self.n == 1:
            qc.z(0)
        else:
            qc.append(ZGate().control(self.n-1), range(self.n))    
        
        qc.x(datos)
        qc.h(datos)
        
        return qc

    def n_itera(self):
        n_iter=(np.pi*2**(self.n/2 - 2))
        return int(n_iter)

    def grover_algorithm(self):
    
        # Sea n>1 el número de qubits, de modo que suponemos la lista de elementos L = [0, 1, ... 2^{n}-1]
        # Sea x el número natural que buscamos, de modo que nos lo devolverá en caso de que 0 <= x <= 2^{n} - 1
        
        n_iter= self.n_itera()

        qr = QuantumRegister(self.n)
        qc = QuantumCircuit(qr)

        qc.h(qr)
        
        for iteration in range(n_iter):
            qc.append(self.Oraculo(),range(self.n))
            qc.append(self.Mirror(), qr)

        #qc.measure(qr, output)
        return qc
    

    def create_grover_circuit(self): ## En el main
        '''Return the quantum circuit for the grover's algorithm'''
        # Create the circuit to run
        qc = QuantumCircuit(self.n, self.n)
  
        #qc.append(self.algoritmo_grover(),range(self.n))
        qc.append(self.grover_algorithm(),range(self.n))
        qc.measure(range(self.n),range(self.n))
        return qc
    
    def run_simulation(self, qc, shots=100000):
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

    
    def run_noise_simulation(self, qc, backend, shots=100000):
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

    # sim_alpha = np.array([[counts.get("001",1)],[counts.get("011",1)],[counts.get("101",1)],[counts.get("111",1)]])

    # plot_histogram(counts)

