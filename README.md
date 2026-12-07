# 자유게시판 (LoginDay)

### **README.md 수정함**

이메일 OTP 2차 인증을 기반으로 한 보안 커뮤니티 게시판입니다.
회원가입부터 게시글 CRUD까지의 기본 기능에 더해, SQL Injection·XSS·CSRF 등 주요 웹 취약점 방어를 설계 단계부터 반영했습니다.

> 2026 HackerLogin 신입생 여름 프로젝트 (웹 공방전)

---

## 주요 기능

| 기능 | 설명 |
|------|------|
| 회원가입 | 아이디·이메일 중복 검사, 비밀번호 확인, scrypt 해싱 저장 |
| 로그인 | 1차 인증 후 2차 인증 대기 상태로 전환 |
| 2차 인증 | 이메일로 발송되는 6자리 OTP, 5분 유효, 남은 시간 실시간 표시 |
| 게시글 목록 | 최신순 정렬, 10개씩 페이징 |
| 검색 | 제목 / 내용 / 작성자 기준 검색 (페이지 이동 시 조건 유지) |
| 게시글 CRUD | 작성·조회·수정·삭제, 조회수 집계, 이전글/다음글 이동 |
| 권한 제어 | 로그인 사용자만 작성 가능, 본인 글만 수정·삭제 가능 |

---

## 기술 스택

| 구분 | 사용 기술 |
|------|-----------|
| Backend | Python 3.12+, Flask (Blueprint) |
| Template | Jinja2 (서버 사이드 렌더링) |
| ORM | SQLAlchemy (Flask-SQLAlchemy) |
| Database | SQLite (개발) / MySQL 8.0 (배포) |
| Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| 보안 | Werkzeug Security, Flask-WTF (CSRFProtect) |
| 배포 | Gunicorn + Nginx + Docker Compose |

---

## 실행 방법

### 1. 로컬 실행 (개발용)

```bash
# 저장소 클론
git clone https://github.com/yhh10/Hackerlogin_loginday_web.git
cd Hackerlogin_loginday_web

# 가상환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# 패키지 설치
pip install -r requirements.txt

# 환경변수 설정 (아래 '환경변수' 항목 참고)
copy .env.example .env       # Windows
cp .env.example .env         # macOS / Linux

# 실행
python app.py
```

접속: **http://localhost:8000**

> 개발 모드에서는 데이터베이스로 SQLite를 사용하며, 최초 실행 시 `instance/board.db`가 자동 생성됩니다.
> 인증번호(OTP)는 `MAIL_ENABLED=0`일 때 이메일 대신 **터미널 콘솔에 출력**됩니다.

### 2. Docker 실행 (배포용)

```bash
# 환경변수 설정 후
docker compose up --build
```

접속: **http://localhost**

```bash
docker compose logs -f web    # 애플리케이션 로그 확인
docker compose down           # 중지 (데이터 유지)
docker compose down -v        # 중지 + 데이터베이스 초기화
```

> MySQL 컨테이너가 완전히 준비된 뒤에 애플리케이션이 시작되도록 healthcheck를 설정해 두었습니다.
> 데이터는 Docker 볼륨(`db_data`)에 보존되므로 컨테이너를 재시작해도 유지됩니다.

---

## 환경변수

`.env.example`을 복사해 `.env`를 만들고 값을 채웁니다. **`.env`는 저장소에 포함되지 않습니다.**

| 변수 | 설명 | 예시 |
|------|------|------|
| `SECRET_KEY` | 세션 서명 키 (아래 명령으로 생성) | `a1b2c3...` |
| `DEBUG` | 디버그 모드 (`1` 켜기 / `0` 끄기) | `0` |
| `MYSQL_ROOT_PASSWORD` | MySQL 루트 비밀번호 (Docker) | |
| `MYSQL_DATABASE` | 사용할 데이터베이스 이름 | `board` |
| `MYSQL_USER` | MySQL 사용자 | `boarduser` |
| `MYSQL_PASSWORD` | MySQL 사용자 비밀번호 | |
| `MAIL_ENABLED` | 실제 메일 발송 여부 (`0`이면 콘솔 출력) | `1` |
| `MAIL_SERVER` | SMTP 서버 | `smtp.gmail.com` |
| `MAIL_PORT` | SMTP 포트 | `587` |
| `MAIL_USERNAME` | 발신 계정 | `example@gmail.com` |
| `MAIL_PASSWORD` | 앱 비밀번호 (일반 비밀번호 아님) | |
| `MAIL_SENDER` | 발신자 주소 | `example@gmail.com` |
| `SESSION_COOKIE_SECURE` | HTTPS 전용 쿠키 (`1` 권장, HTTP면 `0`) | `0` |

`SECRET_KEY` 생성:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

> **Gmail 사용 시**: 2단계 인증을 활성화한 뒤 발급받은 **앱 비밀번호 16자리**를 `MAIL_PASSWORD`에 입력해야 합니다. 일반 계정 비밀번호로는 로그인되지 않습니다.
> **`.env` 작성 시 주의**: 등호(`=`) 주변에 공백을 넣지 말고, 값에 따옴표를 사용하지 마세요. UTF-8로 저장해야 합니다.

---

## 프로젝트 구조

```
.
├── app.py                  애플리케이션 생성 및 실행 (앱 팩토리)
├── config.py               환경 설정 (DB, 세션, 보안, 메일)
├── model.py                DB 모델 (User, Post)
├── routes.py               라우트 함수 (Blueprint)
├── utils.py                헬퍼 (OTP 생성·발송, @login_required)
├── requirements.txt        의존 패키지
├── Dockerfile              애플리케이션 이미지 정의
├── docker-compose.yml      MySQL + Gunicorn + Nginx 구성
├── nginx.conf              리버스 프록시 설정
├── .env.example            환경변수 견본
├── templates/
│   ├── base.html           공통 레이아웃 (템플릿 상속의 부모)
│   ├── signup.html         회원가입
│   ├── login.html          로그인
│   ├── verify_otp.html     2차 인증
│   ├── board.html          게시글 목록 (검색·페이징)
│   ├── post_create.html    게시글 작성
│   ├── post_detail.html    게시글 조회
│   ├── post_edit.html      게시글 수정
│   └── error.html          오류 페이지 (403 / 404 / 500)
└── static/
    ├── style.css
    └── main.js
```

---

## 라우트

| 메서드 | 경로 | 설명 | 권한 |
|--------|------|------|------|
| GET | `/` | 게시글 목록 (검색·페이징) | 누구나 |
| GET, POST | `/signup` | 회원가입 | 누구나 |
| GET, POST | `/login` | 로그인 (1차 인증) | 누구나 |
| GET, POST | `/login/otp` | 2차 인증 | 1차 인증 통과 |
| POST | `/resend_otp` | 인증번호 재전송 | 1차 인증 통과 |
| POST | `/logout` | 로그아웃 | — |
| GET | `/view/<id>` | 게시글 조회 | 누구나 |
| GET, POST | `/write` | 게시글 작성 | 로그인 |
| GET, POST | `/edit/<id>` | 게시글 수정 | 작성자 본인 |
| POST | `/delete/<id>` | 게시글 삭제 | 작성자 본인 |

---

## 적용된 보안 조치

| 항목 | 방어 방법 |
|------|-----------|
| SQL Injection | 모든 DB 접근에 SQLAlchemy ORM 사용, 문자열 연결 쿼리 없음 |
| XSS | Jinja2 자동 이스케이프, `\|safe` 필터 미사용 |
| CSRF | Flask-WTF `CSRFProtect`, 모든 POST 폼에 토큰 삽입 |
| 비밀번호 | scrypt(N=32768, r=8, p=1) 해싱 저장, 평문 미보관 |
| 세션 | HttpOnly, Secure(HTTPS 배포 시), SameSite=Lax, 30분 만료, 로그인 시 세션 재생성 |
| 권한 | `@login_required` + 작성자 ID 대조 후 403 응답 |
| 2차 인증 | 이메일 OTP 6자리, 세션에 해시로만 저장 |
| 무차별 대입 | OTP 입력 5회 / 재전송 5회 제한 |
| 사용자 열거 | 로그인 실패 메시지 통일 |
| 정보 노출 | 403/404/500 전용 페이지, 배포 시 `DEBUG=0` |
| 보안 헤더 | X-Frame-Options, X-Content-Type-Options, Referrer-Policy |
| 요청 크기 | `MAX_CONTENT_LENGTH` 1MB, Nginx `client_max_body_size` 2M |
| 상태 변경 | 삭제·로그아웃 등은 POST 전용 (GET 부작용 없음) |

---

## 개발 시 참고

- **모델을 수정한 경우** `instance/board.db`를 삭제하고 다시 실행하면 새 스키마로 테이블이 생성됩니다. (`db.create_all()`은 기존 테이블 구조를 변경하지 않습니다.)
- **CSS·템플릿 수정 후 반영이 안 될 때**는 브라우저 강력 새로고침(`Ctrl + F5`)을 사용하세요.
- `DEBUG=1`이면 코드 수정 시 서버가 자동으로 재시작됩니다. 배포 시에는 반드시 `DEBUG=0`으로 설정하세요.
