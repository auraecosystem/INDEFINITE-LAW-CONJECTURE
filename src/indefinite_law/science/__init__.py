"""Aura Scientific Lab: validated computational tools for research."""
from .math_engine import evaluate_expression, solve_equations
from .physics import kinetic_energy, potential_energy, force, vector_angle
from .chemistry import parse_formula, balance_reaction
from .quantum import QuantumState, zero_state, apply_gate, apply_cnot, probabilities, measure
from .teacher import AITeacher
__all__ = ["evaluate_expression", "solve_equations", "kinetic_energy", "potential_energy", "force", "vector_angle", "parse_formula", "balance_reaction", "QuantumState", "zero_state", "apply_gate", "apply_cnot", "probabilities", "measure", "AITeacher"]
