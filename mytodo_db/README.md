# 나만의 투두 리스트 (Todo List Application)

Flask와 MariaDB를 사용한 개인 할 일 관리 웹 애플리케이션입니다.

## 주요 기능

- ✅ 사용자 인증 (회원가입/로그인/로그아웃)
- ✅ 할 일 추가/수정/삭제/완료 처리
- ✅ 드래그 앤 드롭으로 할 일 순서 변경
- ✅ 할 일 내용 클릭하여 즉시 수정
- ✅ 사용자별 독립적인 할 일 관리
- ✅ 비밀번호 변경 및 회원 탈퇴 기능
- ✅ 모던한 Glassmorphism 디자인

## 기술 스택

- **Backend**: Python Flask
- **Database**: MariaDB
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Library**: SortableJS (드래그 앤 드롭)

## 사전 요구사항

다음 프로그램들이 설치되어 있어야 합니다:

- Python 3.7 이상
- MariaDB 또는 MySQL
- pip (Python 패키지 관리자)

## 설치 및 실행 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd mytodo_db
```

### 2. Python 패키지 설치

```bash
pip install flask pymysql werkzeug
```

### 3. MariaDB 설정

MariaDB 서버가 실행 중인지 확인하고, 다음 정보로 접속 가능한지 확인하세요:

- **Host**: localhost
- **User**: root
- **Password**: your_password

> ⚠️ **주의**: 실제 운영 환경에서는 보안을 위해 비밀번호를 변경하고, `app.py`의 `DB_CONFIG`를 수정해야 합니다.

데이터베이스는 애플리케이션 실행 시 자동으로 생성됩니다.

### 4. 애플리케이션 실행

```bash
python app.py
```

서버가 정상적으로 시작되면 다음과 같은 메시지가 표시됩니다:

```
데이터베이스 초기화 완료 (테이블 재생성됨)
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### 5. 웹 브라우저에서 접속

브라우저를 열고 다음 주소로 접속하세요:

```
http://127.0.0.1:5000
```

### 6. 서버 종료

터미널에서 `Ctrl + C`를 눌러 서버를 종료할 수 있습니다.

## 사용 방법

1. **회원가입**: 처음 접속 시 "계정이 없으신가요? 회원가입" 버튼을 클릭하여 계정을 생성합니다.
2. **로그인**: 생성한 계정으로 로그인합니다.
3. **할 일 추가**: 입력창에 할 일을 입력하고 `+` 버튼을 클릭하거나 Enter 키를 누릅니다.
4. **할 일 완료**: 체크박스를 클릭하여 완료 상태를 토글합니다.
5. **할 일 수정**: 할 일 텍스트를 클릭하면 수정 모드로 전환됩니다.
6. **순서 변경**: 할 일을 드래그하여 순서를 변경할 수 있습니다.
7. **할 일 삭제**: `✕` 버튼을 클릭하여 삭제합니다.
8. **내 정보 수정**: 상단의 사용자명을 클릭하여 비밀번호 변경 또는 회원 탈퇴를 할 수 있습니다.

## 프로젝트 구조

```
mytodo_db/
├── app.py                 # Flask 백엔드 서버
├── create_db.py          # 데이터베이스 생성 스크립트
├── schema.sql            # 데이터베이스 스키마 정의
├── update_schema.sql     # 스키마 업데이트 스크립트
├── templates/
│   └── index.html        # 프론트엔드 HTML
└── README.md             # 프로젝트 설명서
```

## 데이터베이스 스키마

### Users 테이블
- `user_id`: 사용자 고유 ID (Primary Key)
- `username`: 사용자명 (Unique)
- `password_hash`: 암호화된 비밀번호
- `api_token`: 인증 토큰
- `created_at`: 생성 시간

### Todos 테이블
- `todo_id`: 할 일 고유 ID (Primary Key)
- `user_id`: 사용자 ID (Foreign Key)
- `content`: 할 일 내용
- `is_completed`: 완료 여부
- `order_index`: 표시 순서
- `created_at`: 생성 시간

## API 엔드포인트

### 인증
- `POST /register` - 회원가입
- `POST /login` - 로그인
- `POST /logout` - 로그아웃

### 사용자 관리
- `PUT /users/me` - 비밀번호 변경
- `DELETE /users/me` - 회원 탈퇴

### 할 일 관리
- `GET /todos` - 할 일 목록 조회
- `POST /todos` - 할 일 추가
- `PUT /todos/<id>` - 할 일 수정
- `DELETE /todos/<id>` - 할 일 삭제
- `PUT /todos/reorder` - 할 일 순서 변경

## 보안 고려사항

- 비밀번호는 `werkzeug.security`를 사용하여 해시화되어 저장됩니다.
- 토큰 기반 인증을 사용하여 API를 보호합니다.
- 사용자는 자신의 할 일만 조회/수정/삭제할 수 있습니다.

## 주의사항

- 이 애플리케이션은 개발/학습 목적으로 제작되었습니다.
- 실제 운영 환경에서는 다음 사항들을 고려해야 합니다:
  - 환경 변수를 사용한 데이터베이스 설정
  - HTTPS 적용
  - CSRF 보호
  - 토큰 만료 시간 설정
  - 프로덕션 WSGI 서버 사용 (예: Gunicorn)

## 라이선스

MIT License

## 문의

이슈나 질문이 있으시면 메시지를 통해 문의해주세요.
