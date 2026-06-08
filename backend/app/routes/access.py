from fastapi import APIRouter, Depends
from ..middleware.zt_enforcer import evaluate_access

router = APIRouter()


@router.get("/decision")
def decision(user: str, resource: str):
    result = evaluate_access(user, resource)
    return result
