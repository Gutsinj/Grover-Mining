import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator


def mcz(qc, qubits):
    qc.h(qubits[-1])
    qc.mcx(qubits[:-1], qubits[-1])
    qc.h(qubits[-1])


def oracle(n, marked):
    # phase flip on each valid nonce (qubit i holds bit i of the nonce)
    qc = QuantumCircuit(n, name="oracle")
    qubits = list(range(n))
    for m in marked:
        zeros = [i for i in qubits if not (m >> i) & 1]
        if zeros:
            qc.x(zeros)
        mcz(qc, qubits)
        if zeros:
            qc.x(zeros)
    return qc


def diffuser(n):
    qc = QuantumCircuit(n, name="diffuser")
    qubits = list(range(n))
    qc.h(qubits)
    qc.x(qubits)
    mcz(qc, qubits)
    qc.x(qubits)
    qc.h(qubits)
    return qc


def grover_circuit(n, marked, k, measure=True):
    qc = QuantumCircuit(n)
    qc.h(range(n))
    orc = oracle(n, marked)
    dif = diffuser(n)
    for _ in range(k):
        qc.compose(orc, inplace=True)
        qc.compose(dif, inplace=True)
    if measure:
        qc.measure_all()
    return qc


def theta(m, N):
    return np.arcsin(np.sqrt(m / N))


def theory_success(m, N, k):
    return np.sin((2 * np.asarray(k) + 1) * theta(m, N)) ** 2


def optimal_k(m, N):
    return int(np.floor(np.pi / (4 * theta(m, N))))


def probabilities(n, marked, k):
    sv = Statevector.from_instruction(grover_circuit(n, marked, k, measure=False))
    return sv.probabilities()


def exact_success(n, marked, k):
    return float(probabilities(n, marked, k)[list(marked)].sum())


def sampled_success(n, marked, k, shots=2048, seed=None):
    sim = AerSimulator(seed_simulator=seed)
    qc = transpile(grover_circuit(n, marked, k), sim)
    counts = sim.run(qc, shots=shots).result().get_counts()
    marked = set(marked)
    hits = sum(c for bits, c in counts.items() if int(bits, 2) in marked)
    return hits / shots


def resources(n, marked, k):
    qc = transpile(grover_circuit(n, marked, k), basis_gates=["u", "cx"], optimization_level=1)
    ops = qc.count_ops()
    return {"qubits": qc.num_qubits, "depth": qc.depth(), "cx": ops.get("cx", 0), "u": ops.get("u", 0)}


def mine_grover(probs, marked, k, rng):
    # run k iterations, measure, check the nonce classically, restart if it fails
    # probs is the output distribution after k iterations, from probabilities()
    probs = probs / probs.sum()
    marked = set(marked)
    calls = 0
    while True:
        calls += k
        nonce = int(rng.choice(len(probs), p=probs))
        if nonce in marked:
            return nonce, calls
