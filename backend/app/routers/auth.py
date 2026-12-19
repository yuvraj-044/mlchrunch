from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Entitlement, User, UserProgress, Workspace
from ..schemas import AccountInfo, AuthLoginRequest, AuthRegisterRequest, DemoLoginRequest, ProfileUpdateRequest
from ..security import AUTH_COOKIE_NAME, create_access_token, get_current_user, get_current_user_optional, hash_password, verify_password
from ..seed import DEMO_FREE_EMAIL, DEMO_PRO_EMAIL

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def serialize_account(user: User | None) -> AccountInfo:
    if not user:
        return AccountInfo(signed_in=False)
    paid = bool(user.entitlement and user.entitlement.paid)
    plan = "pro" if paid else "free"
    return AccountInfo(
        signed_in=True,
        user_id=user.id,
        email=user.email,
        display_name=user.display_name,
        plan=plan,
        paid=paid,
        theme=user.theme if user.theme in ("light", "dark") else "light",
        preferred_ai_provider=user.preferred_ai_provider,
        is_demo=user.is_demo,
    )


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        path="/",
        max_age=60 * 60 * 24 * 7,
    )


@router.post("/register")
def register(payload: AuthRegisterRequest, response: Response, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valid email address is required")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")

    user = User(
        email=email,
        display_name=payload.display_name.strip(),
        password_hash=hash_password(payload.password),
        theme="light",
        preferred_ai_provider="local-rag",
        is_demo=False,
    )
    db.add(user)
    db.flush()
    db.add(Entitlement(user_id=user.id, plan="free", paid=False))
    db.add(UserProgress(user_id=user.id, completed_slugs=[]))
    db.add(Workspace(user_id=user.id, name="My ML Workspace", description="Default study notes and datasets"))
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    _set_auth_cookie(response, token)
    return {"token": token, "account": serialize_account(user)}


@router.post("/login")
def login(payload: AuthLoginRequest, response: Response, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user.id, user.email)
    _set_auth_cookie(response, token)
    return {"token": token, "account": serialize_account(user)}


@router.post("/demo")
def demo_login(payload: DemoLoginRequest, response: Response, db: Session = Depends(get_db)):
    email = DEMO_PRO_EMAIL if payload.tier == "pro" else DEMO_FREE_EMAIL
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo account not seeded")
    token = create_access_token(user.id, user.email)
    _set_auth_cookie(response, token)
    return {"token": token, "account": serialize_account(user)}


@router.post("/signout")
def signout(response: Response):
    response.delete_cookie(AUTH_COOKIE_NAME, path="/")
    return {"signed_in": False}


@router.get("/me", response_model=AccountInfo)
def me(user: User | None = Depends(get_current_user_optional)):
    return serialize_account(user)


@router.patch("/profile", response_model=AccountInfo)
def update_profile(
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.display_name is not None:
        user.display_name = payload.display_name.strip()
    if payload.theme is not None:
        user.theme = payload.theme
    if payload.preferred_ai_provider is not None:
        user.preferred_ai_provider = payload.preferred_ai_provider
    db.commit()
    db.refresh(user)
    return serialize_account(user)
