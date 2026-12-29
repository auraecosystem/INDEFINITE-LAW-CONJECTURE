"""Classical statevector simulator; qubit 0 is the most-significant tensor factor."""
from dataclasses import dataclass
import math,random
@dataclass(frozen=True)
class QuantumState:
    amplitudes: tuple
    num_qubits: int
    def __post_init__(self):
        if not 1<=self.num_qubits<=10: raise ValueError("supports 1..10 qubits")
        if len(self.amplitudes)!=2**self.num_qubits: raise ValueError("statevector length mismatch")
        if any(not math.isfinite(complex(a).real) or not math.isfinite(complex(a).imag) for a in self.amplitudes): raise ValueError("amplitudes must be finite")
        if not math.isclose(sum(abs(a)**2 for a in self.amplitudes),1,rel_tol=1e-9,abs_tol=1e-9): raise ValueError("state must be normalized")
def zero_state(n=1):
    if not 1<=n<=10: raise ValueError("supports 1..10 qubits")
    return QuantumState((1+0j,)+(0j,)*(2**n-1),n)
def _apply(state,gate,q):
    n=state.num_qubits
    if not 0<=q<n: raise ValueError("qubit index out of range")
    if len(gate)!=2 or any(len(r)!=2 for r in gate): raise ValueError("gate must be 2x2")
    out=list(state.amplitudes); mask=1<<(n-1-q)
    for base in range(2**n):
        if base&mask: continue
        j=base|mask; a,b=state.amplitudes[base],state.amplitudes[j]
        out[base]=gate[0][0]*a+gate[0][1]*b; out[j]=gate[1][0]*a+gate[1][1]*b
    return QuantumState(tuple(out),n)
def apply_gate(state,name,qubit=0):
    s=1/math.sqrt(2); gates={"H":((s,s),(s,-s)),"X":((0,1),(1,0)),"Y":((0,-1j),(1j,0)),"Z":((1,0),(0,-1)),"S":((1,0),(0,1j)),"T":((1,0),(0,complex(math.cos(math.pi/4),math.sin(math.pi/4))))}
    if name not in gates: raise ValueError(f"unsupported gate: {name}")
    return _apply(state,gates[name],qubit)
def apply_cnot(state,control,target):
    n=state.num_qubits
    if control==target or not(0<=control<n and 0<=target<n): raise ValueError("invalid CNOT qubits")
    cm=1<<(n-1-control); tm=1<<(n-1-target); out=list(state.amplitudes)
    for i in range(2**n):
        if i&cm and not i&tm:
            j=i|tm; out[i],out[j]=state.amplitudes[j],state.amplitudes[i]
    return QuantumState(tuple(out),n)
def probabilities(state): return [abs(a)**2 for a in state.amplitudes]
def measure(state,seed=None):
    ps=probabilities(state); r=random.Random(seed).random(); total=0; chosen=len(ps)-1
    for i,p in enumerate(ps):
        total+=p
        if r<total: chosen=i; break
    return {"outcome":format(chosen,f"0{state.num_qubits}b"),"index":chosen,"probabilities":ps,"collapsed_state":tuple(1+0j if i==chosen else 0j for i in range(len(ps)))}
