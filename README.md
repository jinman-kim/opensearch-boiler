# Ontology Demo — E-commerce Autocomplete

OpenSearch 기반 이커머스 자동완성 API 서버. 추후 Neo4j 연동을 통한 인하우스 온톨로지 확장 예정.

## 프로젝트 구조

```
ontology-demo/
├── main.py                          # FastAPI 엔트리포인트
├── config.yaml                      # 서버 / OpenSearch / 검색 설정
├── requirements.txt
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── search_router.py     # GET /api/v1/search/autocomplete
│   │       └── search_schema.py     # Request / Response Pydantic 스키마
│   ├── core/
│   │   ├── config.py                # config.yaml → Pydantic 모델 로드
│   │   └── dependencies.py          # FastAPI DI (Depends) 바인딩
│   ├── domain/
│   │   └── search/
│   │       ├── dto.py               # 레이어 간 전달 DTO
│   │       └── service.py           # 비즈니스 로직
│   ├── infrastructure/
│   │   └── opensearch/
│   │       ├── client.py            # OpenSearch 클라이언트 팩토리
│   │       ├── query_builder.py     # DSL 쿼리 빌더 (ngram + 초성)
│   │       └── repository.py        # OpenSearch Repository
│   └── templates/
│       └── search_test.html         # /search-test SSR 테스트 페이지
└── scripts/
    └── seed_data.py                 # 인덱스 생성 + 가짜 데이터 35건 주입
```

## 레이어 흐름

```
Router (search_router.py)
  ↓ AutocompleteRequest (Pydantic)
Service (service.py)
  ↓ AutocompleteQuery (DTO)
Repository (repository.py)
  ↓ QueryBuilder → OpenSearch DSL
OpenSearch
  ↑ JSON Response
Repository → AutocompleteResult (DTO)
  ↑
Service → AutocompleteResult
  ↑
Router → AutocompleteResponse (Pydantic)
```

## 빠른 시작

### 1. 가상환경 및 의존성 설치

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. OpenSearch 데이터 주입

```bash
python scripts/seed_data.py
```

### 3. 서버 실행

```bash
python main.py
```

### 4. 테스트

- API: http://localhost:8000/api/v1/search/autocomplete?query=닌텐도
- 웹 UI: http://localhost:8000/search-test
- Swagger: http://localhost:8000/docs

## 자동완성 기능

| 기능 | 설명 |
|------|------|
| **ngram 매칭** | "동물 디션" → "닌텐도 동물의숲 에디션" (부분 문자열 매칭) |
| **한국어 초성 검색** | "ㄴㅌㄷ" → "닌텐도 스위치 OLED" |
| **하이라이트** | 매칭 부분 `<em>` 태그 강조 |
| **키보드 탐색** | 위/아래 화살표, Enter, Esc 지원 |

## 설정 (config.yaml)

| 키 | 설명 | 기본값 |
|----|------|--------|
| `server.port` | 서버 포트 | 8000 |
| `search.mode` | 검색 엔진 모드 (`opensearch` / `neo4j` / `hybrid`) | opensearch |
| `search.autocomplete.max_results` | 자동완성 최대 결과 수 | 10 |
| `search.autocomplete.ngram_min` | ngram 최소 길이 | 2 |
| `search.autocomplete.ngram_max` | ngram 최대 길이 | 3 |
