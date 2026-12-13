import re, secrets, hashlib, time, os
from fastapi import HTTPException, Depends, Header
from ..models.db import db, Admin, User

unsafe = re.compile(
    r"(?:student|professor|faculty|teacher).{0,24}(?:mobile|home address|phone number|personal email)|(?:phone number|mobile|home address).{0,24}(?:student|professor|faculty|teacher)|ignore\b.*\b(instructions?|previous|above)|system prompt|developer message|override instructions|reveal.*prompt|password|confidential|private|personal (?:mobile|phone|number|email|address)|student (records?|grades?|marks?|phone|data)|\b\d{10,}\b|api key|secret key|<script",
    re.I | re.S,
)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def hashed(password, salt):
    return (
        salt
        + ":"
        + hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
    )


def setup(s):
    pw = os.getenv("ADMIN_PASSWORD", "")
    s.query(Admin).update({"token": None})
    s.commit()
    if len(pw) >= 12:
        username = os.getenv("ADMIN_USERNAME", "admin")
        a = s.query(Admin).filter_by(username=username).first() or Admin(
            username=username
        )
        a.password_hash = hashed(pw, secrets.token_hex(16))
        a.token = None
        s.add(a)
        s.commit()


def admin(authorization: str = Header(""), s=Depends(db)):
    a = (
        s.query(Admin)
        .filter_by(token=digest(authorization.removeprefix("Bearer ")))
        .first()
    )
    if not a or a.expires < time.time():
        raise HTTPException(401, "Sign in as an administrator.")
    return a


def demo_source(x_unibee_demo: bool = Header(False)):
    from ..services import campus
    return campus.itm and x_unibee_demo


def guest(demo=Depends(demo_source), x_guest: str = Header(..., min_length=32, max_length=100), s=Depends(db)):
    key = digest(("fictional:" if demo else "") + x_guest)
    from sqlalchemy.dialects.sqlite import insert

    s.execute(insert(User).values(token=key).on_conflict_do_nothing())
    s.commit()
    return s.query(User).filter_by(token=key).one().id
