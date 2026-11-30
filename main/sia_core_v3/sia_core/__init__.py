"""CALIBRE SIA Core v3 - deterministic decision-scoped integrity engine."""
from .algebra import IntegrityState, Timeline, and_state, or_state, k_of_n_state
from .calibration import estimate_bias
from .canon import fmt_instant, jcs, normalize_hash_hex, parse_instant, sec_to_us, sha256_hex, sha256_tagged
from .contract import Contract, ContractError, load_contract_file, load_contract_yaml, parse_contract, validate_contract
from .engine import ContractRejected, IntegrityEngine
from .evaluator import EngineConfig
from .model import (EvidenceAtom, GuardFact, OriginRegistry, ReferenceFact, ScopeClass, make_atom, make_fact, make_guard)
from .timeclass import TimeClass, TypedTime
from .verdict import Assessment, explain, verify_chain
from .wal import SIAWALStore

__version__ = "3.0.0"

__all__ = [
    "Assessment",
    "Contract",
    "ContractError",
    "EngineConfig",
    "EvidenceAtom",
    "GuardFact",
    "IntegrityEngine",
    "IntegrityState",
    "OriginRegistry",
    "ContractRejected",
    "ReferenceFact",
    "SIAWALStore",
    "ScopeClass",
    "TimeClass",
    "Timeline",
    "TypedTime",
    "__version__",
    "and_state",
    "estimate_bias",
    "explain",
    "fmt_instant",
    "jcs",
    "k_of_n_state",
    "load_contract_file",
    "load_contract_yaml",
    "make_atom",
    "make_fact",
    "make_guard",
    "normalize_hash_hex",
    "or_state",
    "parse_contract",
    "parse_instant",
    "sec_to_us",
    "sha256_hex",
    "sha256_tagged",
    "validate_contract",
    "verify_chain",
]
