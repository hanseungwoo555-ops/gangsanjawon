# -*- coding: utf-8 -*-
"""지역·동 키워드 칼럼: '{지역} 대형폐기물', '{지역} 집정리', '{지역} {동} 집정리' 같은 글을 매일 공개한다. (2026-12-05 대표 요청)

- 공개 순서: PLAN() 이 만든 목록을 START 날에 FIRST_DAY 편, 그 뒤로 하루 PER_DAY 편씩. build.py 는 공개일이 오늘(한국 시간)
  이전인 글만 만든다. GitHub Actions 자동 업데이트가 3시간마다 돌기 때문에 날짜가 바뀌면 그날 글이 올라가고 IndexNow 로 알린다.
- 순서: ① 모든 지역 × 대형폐기물·집정리 ② 모든 동 × 집정리·대형폐기물 ③ 모든 지역 × 가구 버리기·유품정리.
  남양주(대표가 검색해 본 곳)와 마포(경쟁 글 확인한 곳)를 맨 앞에 둔다.
- 동 목록: local_data.REGIONS 의 dongs + EXTRA_DONGS. 동 순서를 바꾸지 말고 뒤에 붙이기만 한다(주소가 순번이라서).
- 사진: 강산자원 네이버 블로그(dqaslope)의 전·후 사진. 촬영 지역을 그 지역이라고 쓰지 않는다.
- 쓰지 않는 것: 확인하지 않은 지역별 수수료·배출 요일, '가져간다·실어 간다'(1층까지 내려드림까지만), 가격, 지어낸 작업 이력.
"""
import datetime

START = datetime.date(2026, 12, 5)
FIRST_DAY = 20
PER_DAY = 12

ORDER = [
    "namyangju", "mapo", "hanam", "uijeongbu", "gwangmyeong", "gimpo", "bucheon", "goyang", "eunpyeong",
    "seodaemun", "jungnang", "dongdaemun", "nowon", "dobong", "gangbuk", "seongbuk", "jongno", "seongdong",
    "yongsan", "gangseo", "gwangjin", "songpa", "seocho", "gangnam", "geumcheon", "gwanak", "dongjak",
    "yeongdeungpo", "guro", "yangcheon", "gangdong", "jung", "paju", "siheung", "anyang", "gwacheon",
    "seongnam", "guri", "pocheon", "yongin", "suwon", "hwaseong", "incheon-seo", "bupyeong", "gyeyang",
    "namdong", "songdo", "yeongjong",
]

SHORT = {"jung": "서울 중구", "incheon-seo": "인천 서구", "songdo": "송도", "yeongjong": "영종도"}
OFFICE = {"jung": "서울 중구청", "incheon-seo": "인천 서구청", "songdo": "연수구청", "yeongjong": "인천 중구청"}

# 대표가 보내 준 경쟁 페이지 화면에 나온 마포구 동 이름 (local_data 에 없는 것만 뒤에 붙인다)
EXTRA_DONGS = {
    "mapo": ["신공덕동", "용강동", "토정동", "마포동", "대흥동", "염리동", "노고산동", "신수동", "현석동", "구수동",
             "창전동", "상수동", "하중동", "신정동", "당인동", "동교동", "중동"],
}

# 동 이름이 아닌 값(구 이름, 신도시 묶음)은 동 글을 만들지 않는다
NOT_DONG = ("일대", "전역", "구", "신도시")

TOPICS = {
    "large-waste": dict(kw="대형폐기물", service="household",
                        h1=["{k} 대형폐기물, 신고만 하면 끝일까요? 집 밖까지 내놓는 일이 남습니다",
                            "{k} 대형폐기물 버리기 전에 확인할 네 가지",
                            "{k} 대형폐기물, 직접 내놓을지 맡길지 정하는 기준",
                            "{k} 대형폐기물 신고부터 배출까지 순서대로"]),
    "home-organizing": dict(kw="집정리", service="moving",
                            h1=["{k} 집정리, 버릴 짐이 한 방 이상이면 순서부터 정하세요",
                                "{k} 집정리 맡기기 전에 사진 몇 장으로 확인할 것",
                                "{k} 집정리, 남길 물건만 표시하면 나머지는 1층까지",
                                "{k} 이사 전후 집정리 순서"]),
    "furniture": dict(kw="가구 버리기", service="household",
                      h1=["{k} 가구 버리기, 큰 가구는 문을 지나가는지부터 보세요",
                          "{k}에서 장롱·침대·소파 버리는 순서",
                          "{k} 가구 버리기 전에 사진 몇 장으로 확인할 것"]),
    "estate": dict(kw="유품정리", service="estate",
                   h1=["{k} 유품정리, 남길 물건을 먼저 정하고 시작하세요",
                       "{k} 유품정리 순서와 가족이 미리 할 일",
                       "{k} 유품정리, 멀리 사는 가족도 사진으로 확인하며 진행"]),
}


def short(r):
    if r["slug"] in SHORT:
        return SHORT[r["slug"]]
    return r["aliases"][1] if len(r["aliases"]) > 1 and len(r["aliases"][1]) >= 2 else r["name"]


def office(r):
    return OFFICE.get(r["slug"]) or (r["name"] + "청")


def dong_name(d):
    return d.split()[-1]  # '덕양구 화정동' → '화정동'


def dongs(r):
    """(순번, 동 이름). 순번이 주소에 들어가므로 목록 뒤에만 붙인다."""
    raw = list(r["dongs"]) + [d for d in EXTRA_DONGS.get(r["slug"], []) if d not in r["dongs"]]
    return [(i, dong_name(d)) for i, d in enumerate(raw) if not dong_name(d).endswith(NOT_DONG)]


def path(slug, topic, dong_i=None):
    return f"column/{slug}-{topic}.html" if dong_i is None else f"column/{slug}/d{dong_i}-{topic}.html"


def plan(regions):
    """공개 순서대로 (지역 slug, 주제, 동 순번 또는 None, 동 이름 또는 None)."""
    rs = [regions[s] for s in ORDER if s in regions]
    out = []
    for r in rs:
        out += [(r["slug"], "large-waste", None, None), (r["slug"], "home-organizing", None, None)]
    for r in rs:
        for i, d in dongs(r):
            out += [(r["slug"], "home-organizing", i, d), (r["slug"], "large-waste", i, d)]
    for r in rs:
        out += [(r["slug"], "furniture", None, None), (r["slug"], "estate", None, None)]
    return out


def pub_date(n):
    """n 번째 글(0부터)의 공개일."""
    if n < FIRST_DAY:
        return START
    return START + datetime.timedelta(days=1 + (n - FIRST_DAY) // PER_DAY)


def schedule(regions, today):
    """오늘까지 공개된 글: (공개일, slug, 주제, 동 순번, 동 이름), 최신 순."""
    out = [(pub_date(n),) + x for n, x in enumerate(plan(regions))]
    return sorted([x for x in out if x[0] <= today], key=lambda x: x[0], reverse=True)


def total(regions):
    p = plan(regions)
    return len(p), pub_date(len(p) - 1)
