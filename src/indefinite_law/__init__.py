"""Indefinite Law research framework and experimental SAT laboratory.

This package is not a general polynomial-time SAT solver and makes no P=NP claim.
"""
from .core import (
    Action, ActionEvaluation, ConsensusReport, IndefiniteLaw, StepRecord,
    ValidationResult, WorkState, consensus_rate, information_gain_bits,
)
from .sat import (
    CNF, DPLLStats, SATResult, SATStatus, solve_adaptive, solve_dpll,
    verify_assignment, verify_unsat_proof,
)
from .cdcl import CDCLResult, CDCLStats, solve_cdcl, verify_rup_proof
from .matrix import MatrixInputs, MatrixResult, evaluate as evaluate_matrix
from .qaoa import (
    QAOAPathResult, enumerate_simple_paths, solve_qaoa_graph, solve_qaoa_paths,
)

__all__ = [
    "Action", "ActionEvaluation", "ConsensusReport", "IndefiniteLaw",
    "StepRecord", "ValidationResult", "WorkState", "consensus_rate",
    "information_gain_bits", "CNF", "DPLLStats", "SATResult", "SATStatus",
    "solve_adaptive", "solve_dpll", "verify_assignment", "verify_unsat_proof",
    "CDCLResult", "CDCLStats", "solve_cdcl", "verify_rup_proof",
    "MatrixInputs", "MatrixResult", "evaluate_matrix",
    "QAOAPathResult", "enumerate_simple_paths", "solve_qaoa_graph", "solve_qaoa_paths",
]
