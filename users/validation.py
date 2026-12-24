import re

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def validate_name(value):
    name = value.strip()
    if not 2 <= len(name) <= 50:
        raise ValueError("Ime mora imeti od 2 do 50 znakov.")
    return name


def validate_email(value):
    email = value.strip().lower()
    if len(email) > 254 or not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("Vnesite veljaven e-poštni naslov.")
    return email


def validate_password(value):
    if not 8 <= len(value) <= 128:
        raise ValueError("Geslo mora imeti od 8 do 128 znakov.")
    return value