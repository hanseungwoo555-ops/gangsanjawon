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
FIRST_DAY = 20  # 2026-12-05 첫날 공개분 (이미 공개됨, 바꾸지 말 것)
FAST_FROM = datetime.date(2026, 12, 12)  # 2026-12-11 대표: 동별 통계를 넣고 하루 15~20편으로
FAST_PER_DAY = 18
PER_DAY = 5     # 2026-12-05 대표: 어뷰징으로 보이지 않게 천천히 (하루 12편 → 5편)

ORDER = [
    "namyangju", "mapo", "hanam", "uijeongbu", "gwangmyeong", "gimpo", "bucheon", "goyang", "eunpyeong",
    "seodaemun", "jungnang", "dongdaemun", "nowon", "dobong", "gangbuk", "seongbuk", "jongno", "seongdong",
    "yongsan", "gangseo", "gwangjin", "songpa", "seocho", "gangnam", "geumcheon", "gwanak", "dongjak",
    "yeongdeungpo", "guro", "yangcheon", "gangdong", "jung", "paju", "siheung", "anyang", "gwacheon",
    "seongnam", "guri", "pocheon", "yongin", "suwon", "hwaseong", "incheon-seo", "bupyeong", "gyeyang",
    "namdong", "songdo", "yeongjong",
]

SHORT = {"jung": "서울 중구", "incheon-seo": "인천 서해구", "songdo": "송도", "yeongjong": "영종도"}
OFFICE = {"jung": "서울 중구청", "incheon-seo": "인천 서해구청", "songdo": "연수구청", "yeongjong": "영종구청"}  # 영종: 2026-07-01 인천 중구에서 영종구로 분리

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
    "trash-house": dict(kw="쓰레기집 정리", service="trash-house",
                        h1=["{k} 쓰레기집 정리, 혼자 시작하기 어려운 이유",
                            "{k} 쓰레기집 정리, 이웃 모르게 진행할 수 있을까요",
                            "{k} 쓰레기집 정리 순서와 미리 할 일"]),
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
    """(순번, 동 이름). 순번이 주소에 들어가므로 목록 뒤에만 붙인다.
    local_data 의 동 → 행정동 전체(dong_data, 행정안전부 자료) → EXTRA_DONGS 순서, 이름이 겹치면 한 번만."""
    import dong_data
    raw, seen = [], set()
    for d in list(r["dongs"]) + dong_data.DONGS.get(r["slug"], []) + EXTRA_DONGS.get(r["slug"], []):
        n = dong_name(d)
        if n.endswith(NOT_DONG) or n in seen or n in ("검단", "교하", "배곧", "목감", "을지로", "원효로", "광교"):
            continue
        seen.add(n)
        raw.append(n)
    return list(enumerate(raw))


def path(slug, topic, dong_i=None):
    return f"column/{slug}-{topic}.html" if dong_i is None else f"column/{slug}/d{dong_i}-{topic}.html"


DONG_TOPICS = ("home-organizing", "large-waste", "estate")
REGION_MORE = ("estate", "trash-house", "furniture")


PUBLISHED_PREFIX = 30  # 2026-12-05~07 에 이미 공개된 앞부분(지역 15곳 × 대형폐기물·집정리). 순서를 바꾸지 말 것.
EXTRA = {datetime.date(2026, 12, 7): 6}  # 2026-12-07 대표 요청: 동 페이지가 바로 보이도록 마포구 동 글을 하루 더 얹음


def plan_v1(regions):
    """공개 순서대로 (지역 slug, 주제, 동 순번 또는 None, 동 이름 또는 None).
    ① 이미 공개된 30편 (지역 × 대형폐기물·집정리, ORDER 앞 15곳)
    ② 마포구 동 집정리 6편 (12/7 추가분)
    ③ 지역을 돌아가며 한 편씩. 지역마다: 아직 없는 지역 글(대형폐기물·집정리) → 동별 집정리 → 동별 대형폐기물 → 동별 유품정리,
       지역의 나머지 주제(유품정리·쓰레기집·가구)는 사이사이에."""
    rs = [regions[s] for s in ORDER if s in regions]
    base = []
    for r in rs:
        base += [(r["slug"], "large-waste", None, None), (r["slug"], "home-organizing", None, None)]
    out = base[:PUBLISHED_PREFIX]
    done = set(out)
    mapo = regions.get("mapo")
    if mapo:
        out += [("mapo", "home-organizing", i, d) for i, d in dongs(mapo)[:6]]
    done |= set(out)
    queues = []
    for r in rs:
        q = [x for x in base if x[0] == r["slug"] and x not in done]
        dq = [(r["slug"], t, i, d) for t in DONG_TOPICS for i, d in dongs(r)]
        dq = [x for x in dq if x not in done]
        for n, t in enumerate(REGION_MORE):
            dq.insert(min(len(dq), 3 + n * 8), (r["slug"], t, None, None))
        queues.append(q + dq)
    while any(queues):
        for q in queues:
            if q:
                out.append(q.pop(0))
    return out


FROZEN = 56  # 2026-12-11 까지 공개된 글 수 (plan_v1 순서). 이 앞부분은 날짜·주소를 바꾸지 않는다.


def plan(regions):
    """2026-12-11 이후 순서: 이미 공개된 FROZEN 편은 그대로 두고,
    ① 모든 동의 집정리 글을 먼저 (지역을 돌아가며 한 편씩, 아직 없는 지역 글 대형폐기물·집정리도 이 사이에)
    ② 동별 대형폐기물 + 지역 유품정리·쓰레기집·가구  ③ 동별 유품정리."""
    old = plan_v1(regions)
    out = old[:FROZEN]
    done = set(out)
    rs = [regions[s] for s in ORDER if s in regions]

    def rr(queues):
        res = []
        while any(queues):
            for q in queues:
                if q:
                    res.append(q.pop(0))
        return res
    phase1 = [[x for x in [(r["slug"], "large-waste", None, None), (r["slug"], "home-organizing", None, None)]
               + [(r["slug"], "home-organizing", i, d) for i, d in dongs(r)] if x not in done] for r in rs]
    phase2 = [[x for x in [(r["slug"], t, None, None) for t in REGION_MORE]
               + [(r["slug"], "large-waste", i, d) for i, d in dongs(r)] if x not in done] for r in rs]
    phase3 = [[x for x in [(r["slug"], "estate", i, d) for i, d in dongs(r)] if x not in done] for r in rs]
    rest = []
    for ph in (phase1, phase2, phase3):
        rest += rr(ph)
    # 2026-12-11: 실제 현장 사진 사례가 있는 동의 집정리 글을 맨 앞으로 (12/12부터 공개)
    try:
        import field_cases as _FC
        case_dongs = [(d["region"], d.get("dong")) for d in _FC.DETAILS if d.get("region") and d.get("dong")]
    except Exception:
        case_dongs = []
    first = [x for rd in case_dongs for x in rest if x[1] == "home-organizing" and (x[0], x[3]) == rd]
    first = list(dict.fromkeys(first))
    out += first + [x for x in rest if x not in first]
    assert len(set(out)) == len(out) == len(old)
    return out


def pub_date(n):
    """n 번째 글(0부터)의 공개일. 첫날 FIRST_DAY 편, 이후 하루 PER_DAY 편 (EXTRA 날은 그만큼 더)."""
    if n < FIRST_DAY:
        return START
    d, left = START + datetime.timedelta(days=1), n - FIRST_DAY
    while True:
        cap = (FAST_PER_DAY if d >= FAST_FROM else PER_DAY) + EXTRA.get(d, 0)
        if left < cap:
            return d
        left -= cap
        d += datetime.timedelta(days=1)


def schedule(regions, today):
    """오늘까지 공개된 글: (공개일, slug, 주제, 동 순번, 동 이름), 최신 순."""
    out = [(pub_date(n),) + x for n, x in enumerate(plan(regions))]
    return sorted([x for x in out if x[0] <= today], key=lambda x: x[0], reverse=True)


def total(regions):
    p = plan(regions)
    return len(p), pub_date(len(p) - 1)
