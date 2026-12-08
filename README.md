# Grover Mining Is Not Memoryless

Final project for 605.728 Quantum Computation.

Grover's algorithm gives a quadratic speedup for proof-of-work mining, but unlike classical mining it is not memoryless: the chance of success builds up over a run and is only collected when the miner measures. Sattath ("On the insecurity of quantum Bitcoin mining", 2020) argued that this gives quantum miners a reason to measure early when a competing block arrives, which raises the fork rate. This project simulates small-scale Grover mining in Qiskit and uses the measured success curves in a simplified fork model.

## Layout

```
src/
  chain.py         toy blockchain, SHA-256 proof of work, classical miner
  grover.py        oracle, diffuser, Grover circuit, success probabilities
  fork_model.py    race simulation for peaceful / aggressive / commit mining
notebooks/
  01_toy_blockchain.ipynb
  02_grover_oracle.ipynb
  03_success_probability.ipynb
  04_cost_and_memorylessness.ipynb
  05_fork_model.ipynb
results/           CSVs written by the notebooks
figures/           plots written by the notebooks
```

Nonces are 8 bits (N = 256). A block is valid if SHA-256 of its header starts with d zero bits. The oracle is idealized: valid nonces are found classically and the circuit marks exactly those.

## Running

```
pip install -r requirements.txt
cd notebooks
jupyter notebook
```

Run the notebooks in order. Notebook 03 writes `results/success_curves.csv`, which notebook 05 reads.

## Results

![success vs k](figures/success_vs_k.png)

![cost](figures/cost_vs_difficulty.png)

![memorylessness](figures/memorylessness.png)

![forks by share](figures/forks_by_share.png)

![forks by tolerance](figures/forks_by_tolerance.png)

The fork model is a toy: one block height per round, a fixed propagation delay, and the commit rule modeled as "early blocks only count within a tolerance". Its results only describe that model.

## References

- O. Sattath, "On the insecurity of quantum Bitcoin mining," Int. J. Inf. Secur. 19 (2020). arXiv:1804.08118
- R. R. Nerem and D. R. Gaur, "Conditions for advantageous quantum Bitcoin mining" (2023). arXiv:2110.00878
- D. Aggarwal et al., "Quantum attacks on Bitcoin, and how to protect against them," Ledger 3 (2018). arXiv:1710.10377
- L. K. Grover, "A fast quantum mechanical algorithm for database search" (1996). arXiv:quant-ph/9605043
