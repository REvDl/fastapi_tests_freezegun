import datetime
import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

from settings import settings

def create_access_token(username:str) -> str:
    to_encode = {"sub":username}
    iat = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    nbf = iat
    exp = iat + settings.ACCESS_TTL_SECONDS
    to_encode.update({"exp": exp, "iat":iat, "nbf":nbf,  })
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def verify_access_token(token:str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            leeway=settings.LEEWAY_SECONDS,
            algorithms=[settings.ALGORITHM],
            options={
                "verify_iat": True,
                "require": ["exp", "iat", "nbf"]
            }
        )
        return payload["sub"]
    except ExpiredSignatureError:
        raise ValueError("The token has expired")
    except InvalidTokenError:
        raise ValueError("Token is invalid")
    except Exception:
        raise ValueError("Token verification failed")