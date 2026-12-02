서비스 중인 URL :
https://mju-teum.kro.kr/

# teum-backend

teum (mjufinder) 프로젝트의 백엔드 API 서버입니다.

## 기술 스택

- **Python FastAPI** — API 프레임워크 (비트맵 연산 구현 고려)
- **Supabase** — DB / 인증 (PGVector 지원)
- **Pydantic** — 데이터 검증 / 설정 관리
- **Uvicorn** — ASGI 서버
- **pytest** — 테스트

## 요구사항

- Python 3.11+
- **Docker Desktop** (로컬 Supabase 실행용)
- **Supabase CLI** — `brew install supabase/tap/supabase`

## 요구사항 명세서

https://docs.google.com/spreadsheets/d/1VzEOfQZ8Nt5lVCFQjMmQyNrUs_mrJ4oEpZrA5NBR-Fk/edit?usp=sharing

## 시작하기

```bash
# 0. 로컬 Supabase 기동 (Docker 필요) — DB 스키마(migrations)가 자동 적용됩니다
supabase start

# 1. 가상환경 생성 & 활성화
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 환경변수 설정 (.env.example 의 로컬 표준값을 그대로 쓰면 됩니다)
cp .env.example .env

# 4. 개발 서버 실행
uvicorn app.main:app --reload
```

> 로컬 Supabase 접속 정보는 `supabase status` 로 확인할 수 있고,
> `.env.example` 에 들어있는 값(로컬 전용 데모 키)과 동일합니다.
> Supabase Studio(테이블 확인): http://127.0.0.1:54323 · 끄기: `supabase stop`

- API 서버: [http://localhost:8000](http://localhost:8000)
- Swagger 문서: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc 문서: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## 환경변수

| 변수 | 설명 |
| --- | --- |
| `PROJECT_NAME` | 프로젝트 이름 |
| `DEBUG` | 디버그 모드 |
| `CORS_ORIGINS` | 허용할 프론트엔드 주소 (쉼표 구분) |
| `SUPABASE_URL` | Supabase 프로젝트 URL |
| `SUPABASE_KEY` | Supabase service_role / anon 키 |

## 프로젝트 구조

```
app/
├── main.py           # FastAPI 앱 진입점, CORS, 라우터 등록
├── core/
│   ├── config.py     # 환경설정 (pydantic-settings)
│   └── supabase.py   # Supabase 클라이언트 (의존성 주입)
├── api/
│   ├── router.py     # 라우터 집약
│   └── routes/       # 기능별 엔드포인트 (모듈 단위)
│       └── health.py
├── schemas/          # Pydantic 요청/응답 모델
└── services/         # 비즈니스 로직
tests/                # pytest 테스트
```

## 모듈 단위 개발 방식

1. `app/api/routes/` 에 기능별 라우터 파일 추가 (예: `items.py`)
2. `app/schemas/` 에 요청/응답 스키마 정의
3. `app/services/` 에 비즈니스 로직 작성
4. `app/api/router.py` 에 `include_router` 로 등록
5. `/docs` 에서 자동 생성된 API 명세를 프론트엔드와 공유

## 테스트

```bash
pytest
```

## 연관 레포

- 프론트엔드: [teum-frontend](https://github.com/mjufinder/teum-frontend)
- 문서: [teum-docs](https://github.com/mjufinder/teum-docs)
