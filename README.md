# Predicting Quantum Hardware Noise with Machine Learning

Can we predict how badly a quantum computer will corrupt a circuit **before** running it?
This project builds a dataset of circuits executed on noisy IBM quantum backends and trains
neural networks that predict, from circuit and hardware features alone:

- **`error_total`**: the estimated total error probability of the circuit, and
- **`hellinger_fidelity`**: the measured Hellinger fidelity between the noisy and the ideal output distributions.

The trained models are then used to decide whether a real IBM backend is good enough to run a given circuit.

![R² by architecture (mean ± std over 15 folds)](docs/r2_by_architecture.png)

## Results

Multi-layer perceptrons clearly beat a single-layer (linear) baseline. With 5-fold cross-validation repeated 3 times (15 folds):

| Model | R² — total error | R² — Hellinger fidelity |
| --- | --- | --- |
| SLP (linear) | 0.66 | 0.75 |
| MLP (8) | 0.82 | 0.82 |
| MLP (16, 8) | 0.86 | 0.84 |
| **MLP (32, 16, 8)** | **0.86** | **0.84** |

MAE and MSE are also reported in the notebook, along with learning curves, feature correlations and a sensitivity analysis.

## Dataset

`database_circuit_noise.xlsx` holds **1,893 circuits**: random circuits with 3–9 qubits, run on
**11 IBM fake backends** (Marrakesh, Pittsburgh, Cusco, Aachen, Brussels, Fez, Geneva, Kawasaki, Kingston, Kyiv, Kyoto).
Each circuit is run on a noise-free simulator and on the noisy backend.

Features per row:

- **Circuit:** number of qubits, depth, total operations, CX and Z gate counts, measurements
- **Backend:** T1, T2, readout error and native two-qubit gate (CX, CZ or ECR, one-hot encoded)
- **Targets:** analytic total error (gate, idle and measurement components) and measured Hellinger fidelity

## How it works

| File | What it does |
| --- | --- |
| `execute_instance.py` | Generates the dataset: builds random circuits, runs them ideal vs noisy, records features and targets |
| `run_simulation.py` | Ideal (BasicSimulator) and noisy (Qiskit Runtime Sampler) execution |
| `wraper_noise_estimation.py` | Reads backend calibration data and computes the analytic circuit error |
| `ted_qc.py` | Error model based on T1/T2 idle error, gate and readout errors (adapted from TED-qc, GPL-3.0, Borge et al.) |
| `previsao_erro_circuitos_SLP_MLP.ipynb` | Feature engineering, model training, cross-validation and analysis |
| `modelos_ruido.joblib` | Trained SLP/MLP models |
| `filtrar_backend.py` | Uses the trained model to accept or reject a real IBM backend for a circuit, by error or fidelity threshold |
| `grover_test.py` | Grover's algorithm circuit used to test backend selection |

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then open `previsao_erro_circuitos_SLP_MLP.ipynb` to reproduce the models and figures.
To run on real hardware you need an IBM Quantum account. Set your API key as an environment variable:

```bash
export IBM_QUANTUM_TOKEN="your-api-key"     # Windows: set IBM_QUANTUM_TOKEN=your-api-key
```

## Tech stack

Python · Qiskit · Qiskit Runtime · Qiskit Aer · scikit-learn · pandas · NumPy · Matplotlib

## Author

**Lucas Amaral** — Computer Science PhD student, Universidade Federal Fluminense (UFF)
[GitHub](https://github.com/Lucas-Amaral-Santos) · [LinkedIn](https://linkedin.com/in/lucas-amaral-076375164)
