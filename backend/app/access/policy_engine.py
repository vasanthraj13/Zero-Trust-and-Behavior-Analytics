import yaml
from pathlib import Path


def load_policies():
    try:
        p = Path(__file__).resolve().parents[3] / 'policy' / 'access_policies.yaml'
        with open(p, 'r') as fh:
            return yaml.safe_load(fh) or {}
    except Exception:
        return {}


def evaluate(policies, context: dict):
    # Very small evaluator: look for blacklisted flag in context
    if context.get('blacklisted'):
        return {'effect': 'DENY', 'policy': 'deny_blacklisted'}
    if context.get('role') == 'admin':
        return {'effect': 'STEP-UP', 'policy': 'require_mfa_for_admin'}
    return {'effect': 'ALLOW', 'policy': 'default_allow_internal'}
