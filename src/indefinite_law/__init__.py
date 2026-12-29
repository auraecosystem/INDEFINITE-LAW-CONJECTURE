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
from .cdcl import (
    CDCLResult, CDCLStats, export_drup_proof, parse_drup_proof,
    run_external_drat_trim, solve_cdcl, verify_drup_text, verify_rup_proof,
    write_drup_proof,
)
from .formal_kernel import ResolutionProof, ResolutionStep, verify_resolution_proof
from .matrix import MatrixInputs, MatrixResult, evaluate as evaluate_matrix

__all__ = [
    "Action", "ActionEvaluation", "ConsensusReport", "IndefiniteLaw",
    "StepRecord", "ValidationResult", "WorkState", "consensus_rate",
    "information_gain_bits", "CNF", "DPLLStats", "SATResult", "SATStatus",
    "solve_adaptive", "solve_dpll", "verify_assignment", "verify_unsat_proof",
    "CDCLResult", "CDCLStats", "solve_cdcl", "verify_rup_proof",
    "export_drup_proof", "parse_drup_proof", "verify_drup_text",
    "write_drup_proof", "run_external_drat_trim",
    "ResolutionStep", "ResolutionProof", "verify_resolution_proof",
    "MatrixInputs", "MatrixResult", "evaluate_matrix",
]
