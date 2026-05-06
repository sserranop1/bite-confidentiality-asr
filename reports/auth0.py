import json
import requests
import jwt

from django.conf import settings
from jwt.algorithms import RSAAlgorithm


class Auth0Error(Exception):
    pass


def get_token_auth_header(request):
    auth = request.headers.get("Authorization", None)

    if not auth:
        raise Auth0Error("authorization_header_missing")

    parts = auth.split()

    if parts[0].lower() != "bearer":
        raise Auth0Error("authorization_header_must_start_with_bearer")

    if len(parts) == 1:
        raise Auth0Error("token_not_found")

    if len(parts) > 2:
        raise Auth0Error("authorization_header_malformed")

    return parts[1]


def validate_auth0_token(request):
    token = get_token_auth_header(request)

    jwks_url = f"https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json"
    jwks = requests.get(jwks_url, timeout=10).json()

    try:
        unverified_header = jwt.get_unverified_header(token)
    except jwt.exceptions.DecodeError:
        raise Auth0Error("invalid_token_header")

    rsa_key = None

    for key in jwks["keys"]:
        if key["kid"] == unverified_header["kid"]:
            rsa_key = RSAAlgorithm.from_jwk(json.dumps(key))
            break

    if rsa_key is None:
        raise Auth0Error("rsa_key_not_found")

    try:
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=settings.AUTH0_ALGORITHMS,
            audience=settings.AUTH0_AUDIENCE,
            issuer=f"https://{settings.AUTH0_DOMAIN}/",
        )
        return payload

    except jwt.ExpiredSignatureError:
        raise Auth0Error("token_expired")
    except jwt.InvalidAudienceError:
        raise Auth0Error("invalid_audience")
    except jwt.InvalidIssuerError:
        raise Auth0Error("invalid_issuer")
    except jwt.InvalidTokenError:
        raise Auth0Error("invalid_token")
    except Exception:
        raise Auth0Error("invalid_token")