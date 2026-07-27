from __future__ import annotations

from datetime import UTC, datetime, timedelta
import hashlib
import hmac
import os
import secrets

from fastapi import Depends, HTTPException, Request, Response, status
from sqlmodel import Session, select

from .db import get_session
from .models import Subscription, User, UserSession, UserStatus


SESSION_COOKIE = "scout_session"
SESSION_DAYS = 30


def normalize_email(email: str) -> str:
    return email.strip().casefold()


def hash_password(password: str) -> str:
    if len(password) < 8:
        raise HTTPException(status_code=422, detail="A senha deve ter pelo menos 8 caracteres")
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f"scrypt$16384$8$1${salt.hex()}${derived.hex()}"


def verify_password(password: str, encoded: str | None) -> bool:
    if not encoded:
        return False
    try:
        algorithm, n, r, p, salt_hex, expected_hex = encoded.split("$")
        if algorithm != "scrypt":
            return False
        actual = hashlib.scrypt(
            password.encode(),
            salt=bytes.fromhex(salt_hex),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(bytes.fromhex(expected_hex)),
        )
        return hmac.compare_digest(actual.hex(), expected_hex)
    except (ValueError, TypeError):
        return False


def register_user(session: Session, name: str, email: str, password: str) -> User:
    normalized = normalize_email(email)
    if session.exec(select(User).where(User.email == normalized)).first():
        raise HTTPException(status_code=409, detail="Já existe uma conta com este e-mail")
    user = User(name=name.strip(), email=normalized, password_hash=hash_password(password))
    session.add(user)
    session.flush()
    session.add(Subscription(user_id=user.id))
    session.commit()
    session.refresh(user)
    return user


def authenticate_user(session: Session, email: str, password: str) -> User:
    user = session.exec(select(User).where(User.email == normalize_email(email))).first()
    if user is None or user.status != UserStatus.ACTIVE or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    return user


def start_session(session: Session, user: User, response: Response) -> None:
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    expires_at = datetime.now(UTC) + timedelta(days=SESSION_DAYS)
    session.add(UserSession(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
    session.commit()
    response.set_cookie(
        SESSION_COOKIE,
        raw_token,
        max_age=SESSION_DAYS * 24 * 60 * 60,
        httponly=True,
        secure=os.getenv("SCOUT_SECURE_COOKIES", "0") == "1",
        samesite="lax",
        path="/",
    )


def end_session(session: Session, request: Request, response: Response) -> None:
    raw_token = request.cookies.get(SESSION_COOKIE)
    if raw_token:
        token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
        stored = session.exec(select(UserSession).where(UserSession.token_hash == token_hash)).first()
        if stored:
            stored.revoked_at = datetime.now(UTC)
            session.add(stored)
            session.commit()
    response.delete_cookie(SESSION_COOKIE, path="/")


def current_user_optional(request: Request, session: Session = Depends(get_session)) -> User | None:
    raw_token = request.cookies.get(SESSION_COOKIE)
    if not raw_token:
        return None
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    stored = session.exec(select(UserSession).where(UserSession.token_hash == token_hash)).first()
    now = datetime.now(UTC)
    if stored is None or stored.revoked_at is not None:
        return None
    expires_at = stored.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= now:
        return None
    user = session.get(User, stored.user_id)
    if user is None or user.status != UserStatus.ACTIVE or user.deleted_at is not None:
        return None
    return user


def require_current_user(user: User | None = Depends(current_user_optional)) -> User:
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Faça login para continuar")
    return user
