from .policy_engine import load_policies, evaluate


def decide_access(user_ctx: dict, resource: str):
    policies = load_policies()
    decision = evaluate(policies, user_ctx)
    return decision
