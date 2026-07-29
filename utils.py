""" 헬퍼 """
import secrets
from functools import wraps
from flask import session, redirect, url_for, current_app
import smtplib
from email.mime.text import MIMEText
from email.header import Header
from email.utils import formataddr

def generate_otp():
    return f"{secrets.randbelow(1000000):06d}"

def _send_mail(to_email, subject, body):
    cfg = current_app.config
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = formataddr(("자유게시판", cfg["MAIL_SENDER"]))
    msg["To"] = to_email

    with smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"], timeout=10) as smtp:
        smtp.starttls()
        smtp.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
        smtp.send_message(msg)

def send_otp(email, code):
    if current_app.config.get("MAIL_ENABLED"):
        try:
            _send_mail(email, "[자유게시판] 인증번호", f"인증번호는 {code} 입니다. (5분 유효)")
            return
        except Exception as e:
            print(f"[MAIL ERROR] {e}")
    print(f"[OTP] to={email} / code={code}")


def login_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("main.login"))
        return f(*args, **kwargs)
    return decorated

