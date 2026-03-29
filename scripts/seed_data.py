"""
OpenSearch 인덱스 생성 및 가짜 이커머스 상품 데이터 주입 스크립트.

사용법:
    python scripts/seed_data.py
"""
from __future__ import annotations

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from opensearchpy import OpenSearch
from app.core.config import load_config

PRODUCTS = [
    {"name": "닌텐도 스위치 OLED", "category": "게임기", "brand": "닌텐도"},
    {"name": "닌텐도 동물의숲 에디션", "category": "게임기", "brand": "닌텐도"},
    {"name": "닌텐도 스위치 프로 컨트롤러", "category": "게임 액세서리", "brand": "닌텐도"},
    {"name": "플레이스테이션 5 디지털 에디션", "category": "게임기", "brand": "소니"},
    {"name": "플레이스테이션 듀얼센스 컨트롤러", "category": "게임 액세서리", "brand": "소니"},
    {"name": "삼성 갤럭시 S25 울트라", "category": "스마트폰", "brand": "삼성"},
    {"name": "삼성 갤럭시 버즈3 프로", "category": "이어폰", "brand": "삼성"},
    {"name": "삼성 갤럭시 탭 S10", "category": "태블릿", "brand": "삼성"},
    {"name": "삼성 갤럭시 워치7 클래식", "category": "스마트워치", "brand": "삼성"},
    {"name": "애플 아이폰 16 프로맥스", "category": "스마트폰", "brand": "애플"},
    {"name": "애플 에어팟 프로 3세대", "category": "이어폰", "brand": "애플"},
    {"name": "애플 맥북 프로 M4", "category": "노트북", "brand": "애플"},
    {"name": "애플 아이패드 에어 M3", "category": "태블릿", "brand": "애플"},
    {"name": "애플 워치 울트라 3", "category": "스마트워치", "brand": "애플"},
    {"name": "LG 그램 17인치 2025", "category": "노트북", "brand": "LG"},
    {"name": "LG 올레드 TV 65인치", "category": "TV", "brand": "LG"},
    {"name": "다이슨 에어랩 멀티스타일러", "category": "헤어기기", "brand": "다이슨"},
    {"name": "다이슨 V15 디텍트 무선청소기", "category": "청소기", "brand": "다이슨"},
    {"name": "나이키 에어포스 1 로우 화이트", "category": "신발", "brand": "나이키"},
    {"name": "나이키 줌 페가수스 41", "category": "신발", "brand": "나이키"},
    {"name": "나이키 드라이핏 반팔 티셔츠", "category": "의류", "brand": "나이키"},
    {"name": "아디다스 울트라부스트 24", "category": "신발", "brand": "아디다스"},
    {"name": "아디다스 스탠스미스 클래식", "category": "신발", "brand": "아디다스"},
    {"name": "스타벅스 텀블러 스테인리스 473ml", "category": "텀블러", "brand": "스타벅스"},
    {"name": "레고 테크닉 포르쉐 911 GT3", "category": "완구", "brand": "레고"},
    {"name": "레고 스타워즈 밀레니엄 팔콘", "category": "완구", "brand": "레고"},
    {"name": "로지텍 MX Master 3S 마우스", "category": "PC주변기기", "brand": "로지텍"},
    {"name": "로지텍 MX Keys S 키보드", "category": "PC주변기기", "brand": "로지텍"},
    {"name": "소니 WH-1000XM5 헤드폰", "category": "헤드폰", "brand": "소니"},
    {"name": "보스 QuietComfort 울트라 이어버드", "category": "이어폰", "brand": "보스"},
    {"name": "샤오미 로봇 청소기 S20 프로", "category": "청소기", "brand": "샤오미"},
    {"name": "쿠팡 로켓배송 생수 2L 12입", "category": "생활용품", "brand": "쿠팡"},
    {"name": "무인양품 아로마 디퓨저", "category": "생활용품", "brand": "무인양품"},
    {"name": "이케아 말름 서랍장 6칸", "category": "가구", "brand": "이케아"},
    {"name": "필립스 소닉케어 전동칫솔", "category": "생활가전", "brand": "필립스"},
]

INDEX_SETTINGS = {
    "settings": {
        "analysis": {
            "tokenizer": {
                "ngram_tokenizer": {
                    "type": "ngram",
                    "min_gram": 1,
                    "max_gram": 3,
                    "token_chars": ["letter", "digit"],
                }
            },
            "analyzer": {
                "ngram_analyzer": {
                    "type": "custom",
                    "tokenizer": "ngram_tokenizer",
                    "filter": ["lowercase"],
                },
                "standard_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": ["lowercase"],
                },
            },
        },
        "index": {
            "max_ngram_diff": 2,
        },
    },
    "mappings": {
        "properties": {
            "name": {
                "type": "text",
                "analyzer": "standard_analyzer",
                "fields": {
                    "ngram": {
                        "type": "text",
                        "analyzer": "ngram_analyzer",
                        "search_analyzer": "standard_analyzer",
                    },
                    "keyword": {
                        "type": "keyword",
                    },
                },
            },
            "category": {"type": "keyword"},
            "brand": {"type": "keyword"},
        }
    },
}


def main():
    config = load_config()
    host = config.opensearch.hosts[0]
    client = OpenSearch(
        hosts=[{"host": host.host, "port": host.port}],
        http_compress=True,
        use_ssl=False,
        verify_certs=False,
        timeout=config.opensearch.timeout,
    )

    index = config.opensearch.index

    # 기존 인덱스 삭제
    if client.indices.exists(index=index):
        print(f"기존 인덱스 '{index}' 삭제 중...")
        client.indices.delete(index=index)

    # 인덱스 생성
    print(f"인덱스 '{index}' 생성 중...")
    client.indices.create(index=index, body=INDEX_SETTINGS)

    # 데이터 주입
    print(f"상품 데이터 {len(PRODUCTS)}건 주입 중...")
    for i, product in enumerate(PRODUCTS, 1):
        client.index(index=index, id=i, body=product)

    # 인덱스 리프레시
    client.indices.refresh(index=index)
    time.sleep(1)

    # 검증
    count = client.count(index=index)["count"]
    print(f"완료! 총 {count}건 색인됨.")


if __name__ == "__main__":
    main()
