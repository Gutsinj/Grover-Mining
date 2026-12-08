import numpy as np


def simulate(strategy, curve, k, lam, tau, delta, n_quantum, rounds=50000,
             tolerance=0.0, spread=0.2, seed=None):
    """
    One round is the race for a single block height.
    curve[j] is the chance of a valid nonce when measuring after j iterations.
    strategy: "peaceful", "aggressive" or "commit".
    Under "commit" a block measured at j < k only counts if (k - j) * tau <= tolerance.
    Each round, every quantum miner's iteration time is drawn within +/- spread of tau.
    """
    rng = np.random.default_rng(seed)
    pk = curve[k]
    forks = 0
    quantum_first = 0

    for _ in range(rounds):
        start = rng.uniform(0, delta, n_quantum)
        taus = tau * rng.uniform(1 - spread, 1 + spread, n_quantum)
        attempts = k * taus
        t_quantum = start + rng.geometric(pk, n_quantum) * attempts
        t_classical = rng.exponential(1 / lam)
        t_first = min(t_classical, t_quantum.min())
        heard = t_first + delta
        quantum_first += t_quantum.min() < t_classical

        blocks = 0
        if t_classical <= heard:
            blocks += 1
            if rng.exponential(1 / lam) < heard - t_classical:
                blocks += 1

        for i in range(n_quantum):
            if t_quantum[i] <= heard:
                blocks += 1
                continue
            if strategy == "peaceful" or heard <= start[i]:
                continue
            j = int(((heard - start[i]) % attempts[i]) // taus[i])
            if strategy == "commit" and (k - j) * taus[i] > tolerance:
                continue
            if rng.random() < curve[j]:
                blocks += 1

        forks += blocks >= 2

    return {"fork_rate": forks / rounds, "quantum_first": quantum_first / rounds}
