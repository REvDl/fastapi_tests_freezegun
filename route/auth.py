from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from core.security import create_access_token, verify_access_token
from models.user import UserRequest
from settings import settings
auth = APIRouter()
security = HTTPBearer()



@auth.post("/login")
async def login_user(user:UserRequest):
    if user.username == settings.USER_USERNAME and user.password == settings.USER_PASSWORD:
            token = create_access_token(user.username)
            return {"access_token": token, "token_type":"bearer"}
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password"
    )


@auth.get("/me")
async def get_token(cred:HTTPAuthorizationCredentials=Depends(security)):
    token = cred.credentials
    try:
        username = verify_access_token(token)
        return {"status":200, "user":username}
    except ValueError as e:
        raise HTTPException(
            status_code=401,
            detail=str(e)
        )