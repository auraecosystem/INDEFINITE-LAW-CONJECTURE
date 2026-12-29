# Qiskit Teleportation Simulation Notes

The example in `indefinite_law.future_vision.build_teleportation_circuit`
implements the standard qubit teleportation protocol as a local circuit.

The protocol uses three qubits:

- Input qubit: prepared in an arbitrary example state using an RY rotation.
- Alice's qubit: one half of a Bell pair shared with Bob.
- Bob's qubit: the other half of the Bell pair, which receives the corrected
  state after Alice's two measurement bits are communicated.

The circuit creates the Bell pair, performs the Bell-basis transform, measures
Alice's qubits, then applies conditional Pauli corrections to Bob's qubit.
The original input is consumed by measurement; the protocol does not clone it.

## What is and is not distributed

A local simulator models the quantum circuit on one classical computer.
A networked quantum implementation would require entanglement distribution,
quantum hardware or a quantum network, synchronization, and a classical
communication channel for the two measurement bits.

The project's MQTT adapter publishes detection metadata and classical
decisions. It is a useful distributed event architecture, but it is not
quantum teleportation and does not transfer quantum states between IoT nodes.

## Reproducibility

Record the Qiskit version, backend, transpilation settings, shots, random seed,
and measurement counts for any experiment. Compare the teleportation output
against the expected input state using state fidelity in a simulator. Do not
interpret one measurement sample as proof of state-transfer fidelity.
