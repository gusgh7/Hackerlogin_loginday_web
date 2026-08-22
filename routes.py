""" route Fn"""
from flask import Blueprint, render_template, redirect, request, url_for, session, flash, abort
from model import db, User, Post, OtpChallenge, generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
from utils import generate_otp, send_otp, login_required

bp = Blueprint("main", __name__)

def _load_challenge():
    uid = session.get('pending_user_id')
    cid = session.get('challenge_id')
    if not uid or not cid:
        return None
    challenge = db.session.get(OtpChallenge, cid)
    if challenge is None or challenge.user_id != uid:
        return None
    return challenge

@bp.app_context_processor
def inject_user():
    uid = session.get('user_id')
    user = db.session.get(User, uid) if uid else None
    return {"current_user": user}

@bp.route("/", methods=["GET"])
def index():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "").strip()
    search_type = request.args.get("type", "title")

    query = Post.query
    if q:
        if search_type == "title":
            query = query.filter(Post.title.like(f"%{q}%"))
        elif search_type == "content":
            query = query.filter(Post.content.like(f"%{q}%"))
        elif search_type == "author":
            query = query.join(User).filter(User.username.like(f"%{q}%"))

    pagination = query.order_by(Post.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template("board.html", pagination=pagination)

@bp.route("/write", methods=["GET", "POST"])
@login_required
def post_write():
    if request.method == "POST":
        title = request.form.get('post_title', '').strip()
        content = request.form.get('post_content')
        user_id = session.get('user_id')

        if not title or not content:
            return render_template('post_create.html', msg="제목과 내용을 모두 입력해주세요.", title=title, content=content)

        if len(title) > 200:
            return render_template('post_create.html', msg="제목은 200자 이내로 입력해주세요.", title=title, content=content)


        now = datetime.now(timezone.utc)
        post = Post(title=title, content=content, author_id=user_id,
                    created_at=now, updated_at=now)
        db.session.add(post)
        db.session.commit()
        return redirect(url_for('main.index'))

    if request.method == "GET":
        return render_template("post_create.html")

@bp.route("/view/<int:id>", methods=["GET"])
def post_view(id):
    post = db.session.get(Post, id)

    if post is None:
        abort(404)

    prev_post = Post.query.filter(Post.id < id).order_by(Post.id.desc()).first()
    next_post = Post.query.filter(Post.id > id).order_by(Post.id.asc()).first()

    post.views += 1
    db.session.commit()
    return render_template("post_detail.html", post=post, prev_post=prev_post, next_post=next_post)

@bp.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def post_edit(id):
    if request.method == "POST":
        post = db.session.get(Post, id)

        if post is None:
            abort(404)

        if post.author_id != session.get('user_id'):
            abort(403)

        edited_title = request.form.get("edit_title", '').strip()
        edited_content = request.form.get("edit_content")

        if not edited_title or not edited_content:
            return render_template('post_edit.html', post=post, msg="제목과 내용을 모두 입력해주세요.")

        if len(edited_title) > 200:
            return render_template('post_edit.html', msg="제목은 200자 이내로 입력해주세요.", post=post)

        post.title = edited_title
        post.content = edited_content
        post.updated_at = datetime.now(timezone.utc)
        db.session.commit()

        return redirect(url_for('main.index'))

    if request.method == "GET":
        post = db.session.get(Post, id)
        if post is None:
            abort(404)

        if post.author_id != session.get('user_id'):
            abort(403)
        return render_template("post_edit.html", post=post)

@bp.route("/delete/<int:id>", methods=["POST"])
@login_required
def post_delete(id):
    if request.method == "POST":
        post = db.session.get(Post, id)

        if post is None:
            abort(404)

        if post.author_id == session.get('user_id'):
            db.session.delete(post)
            db.session.commit()
            return redirect(url_for('main.index'))
        else:
            abort(403)

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')
        try:
            user = User.query.filter_by(username=username).first()
            # 없는 ID/비밀번호 메시지 통합
            if user is None or not user.check_password(password):
                flash("잘못된 정보 입니다.")
                return redirect(url_for('main.login'))
            else:
                session.clear()
                OtpChallenge.query.filter_by(user_id=user.id).delete()

                code = generate_otp()
                challenge = OtpChallenge(
                    user_id=user.id,
                    code_hash=generate_password_hash(code),
                    expires_at=(datetime.now(timezone.utc) + timedelta(minutes=5)).timestamp(),
                )
                db.session.add(challenge)
                db.session.commit()

                session['pending_user_id'] = user.id
                session['challenge_id'] = challenge.id
                send_otp(user.email, code) # 이메일 전송
                return redirect(url_for('main.verify_otp'))
            
        except Exception as e:
            flash("로그인 중 오류가 발생했습니다.")
            print(f"[/login] Error : {e}")
            return redirect(url_for('main.login'))

    if request.method == "GET":
        return render_template("login.html")

@bp.route("/login/otp", methods=["GET", "POST"])
def verify_otp():
    challenge = _load_challenge()

    if challenge is None:
        session.clear()
        return redirect(url_for('main.login'))

    if request.method == 'POST':
        if challenge.attempts >= 5:
            db.session.delete(challenge)
            db.session.commit()
            session.clear()
            flash("인증 시도 횟수를 초과했습니다. 다시 로그인해 주세요.")
            return redirect(url_for('main.login'))

        remaining = int(challenge.expires_at - datetime.now(timezone.utc).timestamp())

        if remaining <= 0:
            return render_template("verify_otp.html", expired=True, remaining=0,
                                   msg="인증 시간이 만료되었습니다. 새 코드를 받아주세요.")

        code = request.form.get('otp', '')
        if not check_password_hash(challenge.code_hash, code):
            challenge.attempts += 1
            db.session.commit()
            return render_template("verify_otp.html", remaining=remaining, msg=f"인증번호가 올바르지 않습니다. ({challenge.attempts}/5)")

        uid = challenge.user_id
        db.session.delete(challenge)
        db.session.commit()

        session.clear()
        session.permanent = True
        session['user_id'] = uid
        return redirect(url_for('main.index'))

    if request.method == 'GET':
        remaining = int(challenge.expires_at - datetime.now(timezone.utc).timestamp())
        return render_template("verify_otp.html", remaining=max(0, remaining))

@bp.route("/resend_otp", methods=["POST"])
def resend_otp():
    if request.method == "POST":
        challenge = _load_challenge()
        if challenge is None:
            session.clear()
            return redirect(url_for('main.login'))

        if challenge.send_count >= 5:
            db.session.delete(challenge)
            db.session.commit()
            session.clear()
            flash("인증 횟수를 초과했습니다. 다시 로그인해 주세요.")
            return redirect(url_for('main.login'))

        user = db.session.get(User, challenge.user_id)
        code = generate_otp()
        challenge.code_hash = generate_password_hash(code)
        challenge.expires_at = (datetime.now(timezone.utc) + timedelta(minutes=5)).timestamp()
        challenge.send_count += 1
        db.session.commit()

        send_otp(user.email, code)
        flash(f'인증번호를 다시보냈습니다. ({challenge.send_count}/5)')
        return redirect(url_for('main.verify_otp'))
        

@bp.route("/logout", methods=["POST"])
def logout():
    if request.method == "POST":
        session.clear()
        return redirect(url_for('main.index'))

@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')
        password_confirm = request.form.get('confirm_pw')
        email = request.form.get('email')

        if not username or not password or not email:
            flash("빈 입력창이 존재합니다.")
            return redirect(url_for('main.signup'))

        if len(username) > 50 or len(email) > 120:
            flash("입력값이 너무 깁니다.")
            return redirect(url_for('main.signup'))

        if password != password_confirm:
            flash("비밀번호가 일치하지 않습니다.")
            return redirect(url_for('main.signup'))

        if User.query.filter_by(email=email).first():
            flash("이미 가입된 이메일입니다.")
            return redirect(url_for('main.signup'))

        if User.query.filter_by(username=username).first():
            flash("이미 사용되고 있는 아이디입니다.")
            return redirect(url_for('main.signup'))
        
        try:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"[/signup] Error : {e}")
            flash("회원가입 중 오류가 발생했습니다.")
            return redirect(url_for('main.signup'))

        flash("회원가입 완료", "success")
        return redirect(url_for('main.login'))

    if request.method == "GET":
        return render_template("signup.html")