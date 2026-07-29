""" 헬퍼 """
import secrets
from functools import wraps
from flask import session, redirect, url_for, current_app

def generate_otp():
    return f"{secrets.randbelow(1000000):06d}"

def send_otp(email, code):
    if current_app.config.get("MAIL_ENABLED"):
        _send_mail(email, "[Board 인증번호]", f"인증번호는 {code} 입니다. (5분 유효)")
    else:
        print(f"[OTP] to={email} /  code={code}")


def login_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("main.login"))
        return f(*args, **kwargs)
    return decorated

