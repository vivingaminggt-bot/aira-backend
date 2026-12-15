import hmac
import os

from fastapi import Header, HTTPException

ROLE_RANK = {"viewer": 1, "editor": 2, "approver": 3}


def load_tokens():
    # Format: AIRA_API_TOKENS="viewer:some-secret,approver:other-secret"
    raw = os.environ.get("AIRA_API_TOKENS", "")
    tokens = {}
    for pair in raw.split(","):
        if ":" in pair:
            role, token = pair.split(":", 1)
            role, token = role.strip(), token.strip()
            if role in ROLE_RANK and token:
                tokens[token] = role
    return tokens


def require_role(min_role):
    def checker(authorization: str | None = Header(default=None)):
        tokens = load_tokens()
        if not tokens:
            raise HTTPException(503, "Admin access is not configured. Set AIRA_API_TOKENS.")
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(401, "Missing bearer token.")

        presented = authorization[len("Bearer "):].strip()
        role = None
        for token, token_role in tokens.items():
            # Compare every token so timing does not reveal which one matched.
            if hmac.compare_digest(presented, token):
                role = token_role
        if role is None:
            raise HTTPException(401, "Invalid token.")
        if ROLE_RANK[role] < ROLE_RANK[min_role]:
            raise HTTPException(403, f"This action needs the '{min_role}' role.")
        return role

    return checker