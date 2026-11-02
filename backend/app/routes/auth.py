import os
import uuid
import secrets
import hashlib
import hmac
import smtplib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from pwdlib import PasswordHash

from app.database import get_db
from app.models.user import User


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    if os.getenv("APP_ENV", "development").lower() == "production":
        raise RuntimeError("SECRET_KEY must be configured in production")

    SECRET_KEY = secrets.token_urlsafe(48)
    print("WARNING: Using temporary development SECRET_KEY")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

APP_ENV = os.getenv("APP_ENV", "development").lower()
IS_PRODUCTION = APP_ENV == "production"

OTP_EXPIRY_SECONDS = 300
OTP_COOLDOWN_SECONDS = 60
OTP_MAX_ATTEMPTS = 5

security = HTTPBearer()

# Temporary storage for development.
# Use Redis or another shared, expiring store for production deployments.
pending_otps = {}


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


class SendOTPRequest(RegisterRequest):
    phone_number: str = Field(min_length=10, max_length=20)


class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^\d{6}$")


def generate_user_id():
    return "ADP-" + str(uuid.uuid4())[:8].upper()


def create_access_token(user_id: str):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    return jwt.encode(
        {"sub": user_id, "exp": expire},
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        )

    user = db.query(User).filter(User.user_id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


def check_duplicates(db, username, email, phone_number):
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="Username already exists")

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    if db.query(User).filter(
        User.phone_number == phone_number
    ).first():
        raise HTTPException(status_code=400, detail="Mobile number already registered")


def send_email_otp(email, otp):
    host = os.getenv("SMTP_HOST")
    port = os.getenv("SMTP_PORT", "587")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM")

    if not all([host, username, password, sender]):
        raise HTTPException(
            status_code=503,
            detail="Email OTP delivery is not configured on this server."
        )

    message = EmailMessage()
    message["Subject"] = "AI Diet Planner - Email Verification"
    message["From"] = sender
    message["To"] = email
    message.set_content(
        f"Your AI Diet Planner verification code is {otp}.\n"
        "This code expires in five minutes. Do not share it with anyone."
    )

    try:
        with smtplib.SMTP(host, int(port), timeout=15) as server:
            server.starttls()
            server.login(username, password)
            server.send_message(message)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to send verification email. Please try again later."
        )


@router.post("/demo-otp/send")
def send_demo_otp(
    data: SendOTPRequest,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower()
    username = data.username.strip()
    phone = "".join(c for c in data.phone_number if c.isdigit())

    if len(phone) < 10 or len(phone) > 15:
        raise HTTPException(status_code=400, detail="Invalid mobile number")

    check_duplicates(db, username, email, phone)

    now = datetime.now(timezone.utc)
    previous = pending_otps.get(email)

    if previous and (now - previous["created_at"]).total_seconds() < OTP_COOLDOWN_SECONDS:
        raise HTTPException(
            status_code=429,
            detail="Please wait 60 seconds before requesting another OTP."
        )

    otp = f"{secrets.randbelow(1_000_000):06d}"

    # Store a hash of the OTP rather than the OTP itself.
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()

    pending_otps[email] = {
        "otp_hash": otp_hash,
        "created_at": now,
        "expires_at": now + timedelta(seconds=OTP_EXPIRY_SECONDS),
        "attempts": 0,
        "username": username,
        "phone_number": phone,
        "password_hash": password_hash.hash(data.password),
    }

    if IS_PRODUCTION:
        try:
            send_email_otp(email, otp)
        except Exception:
            pending_otps.pop(email, None)
            raise
        return {
            "message": "Verification code sent to your email.",
            "expires_in": OTP_EXPIRY_SECONDS,
            "delivery": "email"
        }

    return {
        "message": "Demo OTP generated successfully.",
        "demo_otp": otp,
        "expires_in": OTP_EXPIRY_SECONDS,
        "delivery": "development"
    }


@router.post("/demo-otp/verify")
def verify_demo_otp(
    data: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower()
    record = pending_otps.get(email)

    if not record:
        raise HTTPException(
            status_code=400,
            detail="OTP not found. Please request a new OTP."
        )

    now = datetime.now(timezone.utc)

    if now >= record["expires_at"]:
        pending_otps.pop(email, None)
        raise HTTPException(
            status_code=400,
            detail="OTP expired. Please request a new OTP."
        )

    if record["attempts"] >= OTP_MAX_ATTEMPTS:
        pending_otps.pop(email, None)
        raise HTTPException(
            status_code=429,
            detail="Maximum attempts exceeded. Request a new OTP."
        )

    submitted_hash = hashlib.sha256(data.otp.encode()).hexdigest()

    if not hmac.compare_digest(submitted_hash, record["otp_hash"]):
        record["attempts"] += 1

        if record["attempts"] >= OTP_MAX_ATTEMPTS:
            pending_otps.pop(email, None)
            raise HTTPException(
                status_code=429,
                detail="Maximum attempts exceeded. Request a new OTP."
            )

        raise HTTPException(
            status_code=400,
            detail=f"Incorrect OTP. {OTP_MAX_ATTEMPTS - record['attempts']} attempts remaining."
        )

    check_duplicates(
        db,
        record["username"],
        email,
        record["phone_number"]
    )

    new_user = User(
        user_id=generate_user_id(),
        username=record["username"],
        email=email,
        phone_number=record["phone_number"],
        password_hash=record["password_hash"]
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to create account. Check your registration details."
        )

    pending_otps.pop(email, None)

    return {
        "message": "Account created successfully",
        "user_id": new_user.user_id,
        "username": new_user.username,
        "email": new_user.email
    }


# Prevent bypassing OTP through the old registration endpoint.
@router.post("/register")
def register_without_otp():
    raise HTTPException(
        status_code=403,
        detail="OTP verification is required to create an account."
    )


@router.post("/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == data.username
    ).first()

    if not user or not password_hash.verify(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token(user.user_id)

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email
        }
    }


@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user)
):
    return {
        "user_id": current_user.user_id,
        "username": current_user.username,
        "email": current_user.email,
        "phone_number": current_user.phone_number,
        "created_at": current_user.created_at
    }