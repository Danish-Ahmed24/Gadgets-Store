"""Pydantic v2 request and response schemas with explicit SQE-grade validation."""

from __future__ import annotations

import re
from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator

from backend import bugs_config

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
POSTAL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-\s]{2,8}[A-Za-z0-9]$")
EXPIRY_RE = re.compile(r"^(0[1-9]|1[0-2])/(\d{2})$")


def cents_to_dollars(cents: int) -> float:
    return round(cents / 100.0, 2)


def format_currency(cents: int) -> str:
    return f"${cents / 100.0:,.2f}"


class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2 or len(cleaned) > 50:
            raise ValueError("Full name must be between 2 and 50 characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not EMAIL_RE.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8 or len(v) > 64:
            raise ValueError("Password must be between 8 and 64 characters.")
        if not any(ch.isalpha() for ch in v) or not any(ch.isdigit() for ch in v):
            raise ValueError("Password must contain at least one letter and one number.")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if not cleaned or not EMAIL_RE.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not v:
            raise ValueError("Password is required.")
        return v


class CartItemAddRequest(BaseModel):
    product_id: int
    quantity: int = Field(default=1)


class CartItemUpdateRequest(BaseModel):
    quantity: int


class PromoApplyRequest(BaseModel):
    code: str


class CheckoutRequest(BaseModel):
    full_name: str
    shipping_address: str
    city: str
    postal_code: str
    phone: str
    card_number: str
    card_expiry: str
    card_cvv: str

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2 or len(cleaned) > 80:
            raise ValueError("Full name must be between 2 and 80 characters.")
        return cleaned

    @field_validator("shipping_address")
    @classmethod
    def validate_address(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 5 or len(cleaned) > 200:
            raise ValueError("Shipping address must be between 5 and 200 characters.")
        return cleaned

    @field_validator("city")
    @classmethod
    def validate_city(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2 or len(cleaned) > 60:
            raise ValueError("City must be between 2 and 60 characters.")
        return cleaned

    @field_validator("postal_code")
    @classmethod
    def validate_postal(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 4 or len(cleaned) > 10 or not POSTAL_RE.match(cleaned):
            raise ValueError("Postal code must be 4 to 10 alphanumeric characters.")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        stripped = re.sub(r"[\s\-\(\)\+]", "", v.strip())
        if not stripped.isdigit() or not (10 <= len(stripped) <= 15):
            raise ValueError("Phone number must contain 10 to 15 digits.")
        return stripped

    @field_validator("card_number")
    @classmethod
    def validate_card_number(cls, v: str) -> str:
        digits = re.sub(r"[\s\-]", "", v.strip())
        if not digits.isdigit() or len(digits) != 16:
            raise ValueError("Card number must be exactly 16 digits.")
        return digits

    @field_validator("card_expiry")
    @classmethod
    def validate_card_expiry(cls, v: str) -> str:
        cleaned = v.strip()
        match = EXPIRY_RE.match(cleaned)
        if not match:
            raise ValueError("Expiry date must be in MM/YY format.")
        month = int(match.group(1))
        year = 2000 + int(match.group(2))

        # BUG-03 (FR-16): When enabled, skips checking if card expiry is in the past.
        if not bugs_config.BUG_CHECKOUT_ALLOWS_EXPIRED_CARD_DATE:
            now = datetime.now(timezone.utc)
            if (year, month) < (now.year, now.month):
                raise ValueError("Card has expired. Please use a valid future expiry date.")
        return cleaned

    @field_validator("card_cvv")
    @classmethod
    def validate_cvv(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned.isdigit() or len(cleaned) not in (3, 4):
            raise ValueError("CVV must be 3 or 4 digits.")
        return cleaned


class BugFlagsUpdateRequest(BaseModel):
    bug_01: bool | None = None
    bug_02: bool | None = None
    bug_03: bool | None = None
