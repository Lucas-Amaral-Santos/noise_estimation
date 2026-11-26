
import joblib
import numpy as np
import pandas as pd
from grover_test import grover_qb
from qiskit.circuit.random import random_circuit
from qiskit_ibm_runtime import QiskitRuntimeService


FEATURES = ["n", "z_count", "cx_count", "depth", "n_ops", "num_meas",
            "t1", "t2", "redout_err"]


def features(circuito, backend):
    ops = circuito.count_ops()
    q = backend.num_qubits - 1                     
    props = backend.target.qubit_properties[q]
    linha = {
        "n": circuito.num_qubits,
        "z_count": ops.get("z", 0),
        "cx_count": ops.get("cx", 0),
        "depth": circuito.depth(),
        "n_ops": sum(ops.values()),
        "num_meas": ops.get("measure", 0),
        "t1": props.t1,
        "t2": props.t2,
        "redout_err": backend.target["measure"][(q,)].error,
    }
    return pd.DataFrame([linha], columns=FEATURES)


def avaliar_backend(circuito, backend, modelo, limiar, metrica="hellinger_fidelity"):
    
    X = features(circuito, backend)
    if X.isna().any(axis=None):
        raise ValueError(f"Calibração incompleta em {backend.name}:\n{X.T}")

    valor = float(np.clip(modelo.predict(X)[0], 0, 1))
    if metrica == "error_total":
        aprovado = valor <= limiar
    elif metrica == "hellinger_fidelity":
        aprovado = valor >= limiar
    else:
        raise ValueError("metrica deve ser 'error_total' ou 'hellinger_fidelity'")

    print(f"{backend.name}: {metrica} previsto = {valor:.3f} (limiar {limiar}) -> "
          f"{'aceito' if aprovado else 'rejeitado'}")
    return backend if aprovado else None


def get_best_backend_estimation(circuito, backends, modelo, limiar, metrica="hellinger_fidelity"):
    if metrica not in ("error_total", "hellinger_fidelity"):
        raise ValueError("metrica deve ser 'error_total' ou 'hellinger_fidelity'")

    aprovados = []
    for backend in backends:
        X = features(circuito, backend)
        if X.isna().any(axis=None):
            print(f"{backend.name}: calibração incompleta -> ignorado")
            continue

        valor = float(np.clip(modelo.predict(X)[0], 0, 1))
        if metrica == "error_total":
            aprovado = valor <= limiar
        else:
            aprovado = valor >= limiar

        print(f"{backend.name}: {metrica} previsto = {valor:.3f} (limiar {limiar}) -> "
              f"{'aceito' if aprovado else 'rejeitado'}")
        if aprovado:
            aprovados.append((valor, backend))

    if not aprovados:
        return None

    # melhor = menor erro ou maior fidelidade
    escolher = min if metrica == "error_total" else max
    valor, melhor = escolher(aprovados, key=lambda t: t[0])
    print(f"-> melhor: {melhor.name} ({metrica} = {valor:.3f})")
    return melhor


if __name__ == "__main__":
 

    service = QiskitRuntimeService(
        channel='ibm_quantum_platform',
        token='GGhRMuGWLSBRnUB38rXOVElw5GsmTiT-0Q-bNEnHijxq',
    )
    backend = service.backend("ibm_marrakesh")   

    print("============= FIM PUXAR BACKEND ========================\n\n\n\n")  

    pacote = joblib.load("modelos_ruido.joblib")


    # metrica = "error_total" ou "hellinger_fidelity" -> aceita se  previsto <= ou >= limiar
    metrica = "error_total"     

    "SLP"
    "MLP (8)"
    "MLP (16, 8)"
    "MLP (32, 16, 8)"                   
    modelo = pacote["modelos"][(metrica, "MLP (32, 16, 8)")]
    limiar = 0.9

    circuito = random_circuit(3,3)
    circuito.measure_all()                         

    escolhido = avaliar_backend(circuito, backend, modelo, limiar, metrica)
    if escolhido is None:
        print("Backend não escolhido.")
    else:
        print(f"{backend.name} escolhido")

    print("============================== ESCOLHER O MELHOR BACKEND PARA AQUELE CIRCUITO =======================")

    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh, FakePittsburgh, FakeCusco, FakeAachen, FakeBrussels, FakeFez, FakeGeneva, FakeKawasaki, FakeKingston, FakeKyiv, FakeKyoto
    
    backends = [FakeMarrakesh(), FakePittsburgh(), FakeCusco(), FakeAachen(), FakeBrussels(), FakeFez(), FakeGeneva(), FakeKawasaki(), FakeKingston(), FakeKyiv(), FakeKyoto()]

    best_backend = get_best_backend_estimation(circuito, backends, modelo, limiar, metrica)

    print(f"O melhor backend é {best_backend.name}.")
    