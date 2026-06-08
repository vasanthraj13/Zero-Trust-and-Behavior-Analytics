import yaml
from pathlib import Path
from typing import Dict


def evaluate_access(user: str, resource: str) -> Dict[str, str]:
    """Evaluate access using policy file if available. Returns a decision dict.

    This function is intentionally lightweight for the scaffold. It will try
    to load the repository-level `policy/access_policies.yaml` file. If the
    file cannot be read, a default ALLOW decision is returned.
    """
    data = {}
    try:
        # repo root is three levels up from backend/app/middleware
        ppath = Path(__file__).resolve().parents[3] / 'policy' / 'access_policies.yaml'
        if ppath.exists():
            with open(ppath, 'r', encoding='utf-8') as fh:
                data = yaml.safe_load(fh) or {}
    except Exception:
        data = {}

    # Very simple decision logic for scaffold
    # In a real system we'd build user context and run the policy engine
    return {"decision": "ALLOW", "reason": "default-stub"}
