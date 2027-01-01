# -*- coding: utf-8 -*-
"""강산자원 정적 홈페이지 생성기.

사용법:  python3 build.py            (블로그·인스타 최신 글을 받아온 뒤 생성)
         python3 build.py --offline  (저장된 data/ 만으로 생성)
결과물:  ../dist  (웹호스팅에 그대로 올리면 되는 파일들)
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from urllib.parse import urljoin

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat

import blog_cases as BCX
import case_data as CDT
import case_item_index as CIX
import field_cases as FC
import blog_records as BRC
import columns as CL
import content as C
import content_more as M
import insta_cases as IC
import insta_seo as ISEO
import page_seo as PS
import search_intent as SI
import priority_intent as PI
PS.PAGE_TITLE.update(SI.TITLES)
PS.PAGE_DESC.update(SI.DESCRIPTIONS)
import pickup_seo as PU
import pickup_detail as PD
import region_info as RI
import region_seo as RS
import soften as SF
import topic_qa as QA

SRC = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(SRC), "dist")
DATA = os.path.join(SRC, "data")
TODAY = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
RFC_DATE = date.fromisoformat(TODAY).strftime("%a, %d %b %Y 00:00:00 +0900")
B = C.BIZ
e = html.escape
HOME_PICKUP_CSS = """

/* Home-only full-width credibility strip and moved pickup panels. */
.home-credibility-band { background: #174b36; color: #fff; }
.home-credibility-band .wrap { padding-block: clamp(22px,3vw,38px); }
.home-credibility-band .ledger { background: transparent; border: 0; border-radius: 0; overflow: visible; grid-template-columns: repeat(5, minmax(0,1fr)); }
.home-credibility-band .ledger div { border-color: #ffffff38; text-align: center; align-content: center; padding: 18px 12px; }
.home-credibility-band .ledger div:first-child { padding: 18px 12px; }
.home-credibility-band .ledger dt { color: #e0eee5; font-weight: 600; font-size: .95rem; }
.home-credibility-band .ledger dt a { color: inherit; text-underline-offset: 3px; }
.home-credibility-band .ledger dd { color: #fff; font-weight: 700; font-size: clamp(1.45rem, 2.1vw, 2.15rem); line-height: 1.3; word-break: keep-all; }
.home-credibility-band .ledger a:focus-visible { outline: 3px solid var(--signal); outline-offset: 3px; }
.home-pickup-stack { background: var(--bg); }
.home-pickup-stack .hero-grid { display: grid; }
@media (max-width: 760px) {
  .home-credibility-band .wrap { padding-block: 14px; }
  .home-credibility-band .ledger { grid-template-columns: repeat(2,minmax(0,1fr)); }
  .home-credibility-band .ledger div, .home-credibility-band .ledger div:first-child, .home-credibility-band .ledger div:nth-child(3), .home-credibility-band .ledger div:nth-child(5) { padding: 14px 10px; }
  .home-credibility-band .ledger div:nth-child(n+3) { border-top-color: #ffffff38; }
  .home-credibility-band .ledger dt { font-size: .82rem; }
  .home-credibility-band .ledger dd { font-size: clamp(1.35rem,4.5vw,1.8rem); }
}
.hero-grid { row-gap: 28px !important; }
.home-pickup-nav { grid-column: 1 / -1; min-width: 0; background: var(--bg); border: 1px solid var(--line); border-radius: 20px; padding: clamp(16px, 3vw, 32px); }
.home-pickup-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 16px; margin-bottom: 20px; }
.home-pickup-head h2 { margin: 0; font-size: clamp(1.55rem, 1.15rem + 1.6vw, 2.2rem); letter-spacing: -.04em; }
.home-pickup-head p { margin: 0; color: var(--muted); font-size: .94rem; }
.home-pickup-nav .pickup-category { margin: 0 0 10px; font-size: 1.03rem; color: var(--brand); font-weight: 700; }
.home-pickup-nav .pickup-featured, .home-pickup-nav .pickup-list { display: grid; gap: 10px; margin: 0; padding: 0; list-style: none; }
.home-pickup-nav .pickup-featured { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.home-pickup-nav .pickup-featured li, .home-pickup-nav .pickup-list li { min-width: 0; }
.home-pickup-nav .pickup-card { display: flex; align-items: center; gap: 10px; min-width: 0; height: 100%; min-height: 72px; padding: 13px; border: 1px solid var(--line); border-radius: 14px; background: var(--surface); color: var(--ink); text-decoration: none; transition: background-color .15s, border-color .15s, box-shadow .15s; }
.home-pickup-nav .pickup-card:hover { border-color: var(--brand); background: var(--brand-soft); box-shadow: 0 3px 10px #16271b12; }
.home-pickup-nav a:focus-visible { outline: 3px solid var(--brand); outline-offset: 3px; }
.home-pickup-nav .pickup-icon { display: grid; place-items: center; color: var(--brand); background: var(--brand-soft); border-radius: 10px; width: 38px; height: 38px; flex: 0 0 38px; }
.home-pickup-nav .pickup-icon svg { width: 23px; height: 23px; }
.home-pickup-nav .pickup-text { display: grid; gap: 3px; min-width: 0; flex: 1; word-break: keep-all; overflow-wrap: anywhere; line-height: 1.35; font-size: .94rem; }
.home-pickup-nav .pickup-text b { font-weight: 700; }
.home-pickup-nav .pickup-text small { color: var(--muted); font-size: .77rem; }
.home-pickup-nav .pickup-arrow { margin-left: auto; flex: none; color: var(--brand); width: 16px; height: 16px; }
.home-pickup-nav .pickup-featured .pickup-card { min-height: 94px; }
.home-pickup-nav .pickup-featured .pickup-text { font-size: 1.02rem; }
.home-pickup-nav .pickup-featured .pickup-icon { width: 45px; height: 45px; flex-basis: 45px; }
.home-pickup-nav .pickup-categories { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px 20px; margin-top: 22px; }
.home-pickup-nav .pickup-section { min-width: 0; padding-top: 16px; border-top: 1px solid var(--line); }
.home-pickup-nav .pickup-list { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.home-pickup-nav .pickup-list .pickup-card { min-height: 62px; padding: 10px; }
.home-pickup-nav .pickup-list .pickup-icon { width: 29px; height: 29px; flex-basis: 29px; }
.home-pickup-nav .pickup-list .pickup-icon svg { width: 19px; height: 19px; }
.home-pickup-nav .pickup-all { display: flex; justify-content: center; align-items: center; min-height: 48px; padding: 10px; margin-top: 20px; border: 1px solid var(--brand); border-radius: 12px; color: var(--brand); font-weight: 700; text-decoration: none; }
.home-pickup-nav .pickup-all:hover { background: var(--brand-soft); }
@media (max-width: 860px) {
  .home-pickup-nav .pickup-featured { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .home-pickup-nav .pickup-categories { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 420px) {
  .home-pickup-nav { padding: 15px 11px; border-radius: 16px; }
  .home-pickup-nav .pickup-featured, .home-pickup-nav .pickup-list { gap: 7px; }
  .home-pickup-nav .pickup-card, .home-pickup-nav .pickup-list .pickup-card { padding: 9px 7px; gap: 7px; }
  .home-pickup-nav .pickup-featured .pickup-card { flex-wrap: wrap; position: relative; align-content: flex-start; padding-right: 19px; min-height: 105px; }
  .home-pickup-nav .pickup-featured .pickup-text { flex-basis: 100%; font-size: .94rem; }
  .home-pickup-nav .pickup-featured .pickup-icon { width: 36px; height: 36px; flex-basis: 36px; }
  .home-pickup-nav .pickup-featured .pickup-arrow { position: absolute; right: 8px; top: 19px; }
  .home-pickup-nav .pickup-list .pickup-text { font-size: .89rem; }
  .home-pickup-nav .pickup-list .pickup-icon { width: 25px; height: 25px; flex-basis: 25px; }
  .home-pickup-nav .pickup-list .pickup-arrow { width: 13px; }
}
@media (prefers-reduced-motion: reduce) { .home-pickup-nav .pickup-card { transition: none; } }

/* Home-only styles for the two approved sections. Existing media and shared CSS are unchanged. */
.hero-grid .home-pickup-nav.home-cost-v2 { padding: clamp(20px, 3vw, 32px) !important; border-radius: 12px !important; background: var(--surface) !important; border: 1px solid var(--line); }
.home-cost-v2 .home-pickup-head { margin-bottom: 20px; }
.home-cost-v2 .home-pickup-head h2 { font-size: clamp(1.5rem, 1.18rem + 1.3vw, 2.15rem); }
.home-cost-v2 .hc-quote { display: grid; grid-template-columns: minmax(0,.95fr) minmax(0,1.2fr) minmax(0,1fr); align-items: center; gap: 20px; padding: 26px 28px; background: #174b36; color: #fff; border-radius: 6px; overflow: hidden; }
.home-cost-v2 .hc-price { display: block; color: #fff; text-decoration: none; min-width: 0; padding-right: 18px; border-right: 1px solid #ffffff38; }
.home-cost-v2 .hc-price:hover .hc-number { text-decoration: underline; text-underline-offset: 4px; }
.home-cost-v2 .hc-label { display: block; font-size: .875rem; font-weight: 600; color: #dbede1; margin-bottom: 6px; }
.home-cost-v2 .hc-number { display: block; font-size: clamp(1.55rem,1.25rem + 1vw,2.05rem); font-weight: 700; line-height: 1.25; letter-spacing: -.055em; overflow-wrap: anywhere; }
.home-cost-v2 .hc-price small { display: block; color: #e0eee5; font-size: .84rem; line-height: 1.6; margin-top: 7px; word-break: keep-all; }
.home-cost-v2 .hc-contact { display: flex; align-items: center; justify-content: flex-end; gap: 10px; min-width: 0; }
.home-cost-v2 .hc-contact .char { width: clamp(56px,6vw,90px); flex: 0 0 auto; }
.home-cost-v2 .hc-contact .btn { min-height: 48px; padding: 10px 14px; font-size: .94rem; white-space: normal; text-align: center; line-height: 1.35; min-width: 0; }
.home-cost-v2 .hc-contact .btn svg { flex: 0 0 auto; }
.home-cost-v2 .hc-services { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: 0 26px; margin-top: 18px; }
.home-cost-v2 .hc-service { display: block; min-width: 0; padding: 17px 5px 17px 0; border-bottom: 1px solid var(--line); color: var(--ink); text-decoration: none; word-break: keep-all; overflow-wrap: anywhere; }
.home-cost-v2 .hc-service b { display: block; line-height: 1.45; font-size: 1rem; font-weight: 700; margin-bottom: 5px; }
.home-cost-v2 .hc-service span { color: var(--muted); display: block; font-size: .875rem; line-height: 1.6; }
.home-cost-v2 .hc-service:hover b { color: var(--brand); text-decoration: underline; text-underline-offset: 4px; }
.home-cost-v2 a:focus-visible, .home-summary-v2 a:focus-visible { outline: 3px solid var(--signal); outline-offset: 3px; }
.home-summary-v2 { background: var(--surface); padding-block: clamp(34px,5vw,66px); }
.home-summary-v2 .hs-layout { display: grid; grid-template-columns: minmax(0,1.15fr) minmax(0,.85fr); gap: clamp(28px,5vw,64px); align-items: start; }
.home-summary-v2 .hs-main, .home-summary-v2 .hs-schedule { min-width: 0; }
.home-summary-v2 .hs-kicker { color: var(--brand); font-weight: 700; font-size: .95rem; margin: 0 0 12px; }
.home-summary-v2 .hs-title { color: var(--ink); font-size: clamp(1.85rem,1.4rem + 1.9vw,2.8rem); line-height: 1.28; letter-spacing: -.05em; font-weight: 700; margin: 0 0 20px; word-break: keep-all; }
.home-summary-v2 .hs-copy p { margin: 0 0 12px; color: var(--muted); font-size: 1rem; line-height: 1.9; word-break: keep-all; }
.home-summary-v2 .hs-copy p:last-child { margin-bottom: 0; }
.home-summary-v2 .hs-copy strong, .home-summary-v2 .hs-schedule strong { color: var(--ink); font-weight: 700; }
.home-summary-v2 .hs-schedule { border-left: 1px solid var(--line); padding-left: clamp(20px,3vw,38px); }
.home-summary-v2 .hs-schedule-head { display: flex; gap: 12px; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.home-summary-v2 .hs-schedule-head h3 { margin: 0; font-size: clamp(1.15rem,1rem + .6vw,1.5rem); line-height: 1.4; letter-spacing: -.04em; word-break: keep-all; }
.home-summary-v2 .hs-schedule-head .char { width: clamp(76px,8vw,108px); flex: none; }
.home-summary-v2 .hs-schedule > p { font-size: .96rem; line-height: 1.85; margin: 0 0 18px; color: var(--muted); word-break: keep-all; }
.home-summary-v2 .hs-cases { border-top: 1px solid var(--line); padding-top: 14px; font-size: .9rem; line-height: 1.9; color: var(--muted); margin: 0; }
.home-summary-v2 .hs-cases b { display: block; color: var(--ink); margin-bottom: 4px; }
.home-summary-v2 .hs-regions { margin: 24px 0 0; padding-top: 16px; border-top: 1px solid var(--line); color: var(--muted); font-size: .9rem; line-height: 1.9; }
.home-summary-v2 .hs-cases a, .home-summary-v2 .hs-regions a { color: var(--brand); text-decoration: underline; text-underline-offset: 3px; }
@media (max-width: 960px) {
  .home-cost-v2 .hc-quote { grid-template-columns: minmax(0,1fr) minmax(0,1fr); gap: 16px; padding: 22px; }
  .home-cost-v2 .hc-price:nth-child(2) { border-right: none; padding-right: 0; }
  .home-cost-v2 .hc-contact { grid-column: 1 / -1; border-top: 1px solid #ffffff38; padding-top: 12px; justify-content: flex-end; }
  .home-cost-v2 .hc-contact .char { width: 64px; }
  .home-cost-v2 .hc-services { grid-template-columns: repeat(2,minmax(0,1fr)); gap: 0 22px; }
}
@media (max-width: 680px) {
  .hero-grid .home-pickup-nav.home-cost-v2 { padding: 18px 15px !important; }
  .home-cost-v2 .home-pickup-head { margin-bottom: 15px; }
  .home-cost-v2 .hc-quote { padding: 17px 15px; gap: 12px; }
  .home-cost-v2 .hc-price { padding-right: 10px; }
  .home-cost-v2 .hc-number { font-size: clamp(1.18rem,.92rem + 1.1vw,1.6rem); }
  .home-cost-v2 .hc-price small { font-size: .81rem; }
  .home-cost-v2 .hc-contact { justify-content: space-between; }
  .home-cost-v2 .hc-contact .btn { flex: 1; }
  .home-cost-v2 .hc-services { grid-template-columns: minmax(0,1fr); margin-top: 10px; }
  .home-cost-v2 .hc-service { padding: 14px 0; }
  .home-summary-v2 .hs-layout { grid-template-columns: minmax(0,1fr); gap: 24px; }
  .home-summary-v2 .hs-schedule { border-left: 0; border-top: 1px solid var(--line); padding: 18px 0 0; }
  .home-summary-v2 .hs-schedule-head .char { width: 84px; }
  .home-summary-v2 .hs-copy p { font-size: .98rem; }
}
"""
MASSAGE_CHAIR_MIN = "20만 원부터"
MASSAGE_CHAIR_PRICE = f"안마의자 방문수거·처리 비용은 {MASSAGE_CHAIR_MIN}입니다. 분해 범위, 층수와 엘리베이터 유무, 반출 동선에 따라 달라지며 현장 확인 후 최종 견적을 안내합니다."
MASSAGE_CHAIR_CASE = "eunpyeong-sinsa-massage-chair-disassembly-pickup"
YEOUIDO_OFFICE_CASE = "yeouido-office-closure-same-day-desk-chair-fridge"
JAMSIL_ACADEMY_CASE = "songpa-jamsil-academy-closure-stair-furniture-pickup"
SEONGSAN_VILLA_CASE = "mapo-seongsan-villa-2f-stair-desk-bookcase-drawers-pickup"
GWANGHWAMUN_BOOKS_CASE = "jongno-gwanghwamun-office-books-boxes-mixed-waste-pickup"

# ---------------------------------------------------------------- 문구 정리 (2026-11-10)
# 강산자원은 '방문수거' 업체로 소개하되 허가·처리업·최종 처리 표현은 쓰지 않는다. soften.py 참고.
for _name in ("FACTS", "SERVICES", "PROCESS_DETAIL", "PROCESS_BY_SERVICE", "PHOTO_GUIDE", "PRICE_FACTORS", "WHY",
              "AREAS", "GUIDES", "GENERAL_FAQS", "COST_GUIDE"):
    setattr(C, _name, SF.walk(getattr(C, _name)))
C.PROCESS = [(d["step"], d["desc"]) for d in C.PROCESS_DETAIL]
C.REVIEWS = [r for r in C.REVIEWS if not SF.DROP.search(r[1]) and not SF.FORBIDDEN.search(r[1])]  # 후기 원문은 고치지 않고 해당 후기만 뺀다
for _name in ("TRASH_SERVICE", "SERVICE_MORE", "ITEMS", "CASES", "TRASH_GUIDE", "CASE_CATS"):
    setattr(M, _name, SF.walk(getattr(M, _name)))
for _t in CL.CD.TOPICS:
    _t.update(SF.walk(_t))
for _q in list(QA.QA.values()) + list(QA.ITEM_QA.values()):
    _q.update(SF.walk(_q))
for _d in CDT.DETAILS:
    _keys = [(p[0], p[1]) for p in _d["photos"]]
    _cover = [_keys[i] for i in _d.get("cover", ())]
    _d.update(SF.walk(_d))
    _new = [(p[0], p[1]) for p in _d["photos"]]
    _d["cover"] = tuple(_new.index(k) for k in _cover) if _cover and all(k in _new for k in _cover) else None
RI.CHECKS = SF.walk(RI.CHECKS)
for _info in RI.REGION_INFO.values():
    for _k in ("checks", "faqs"):
        if _k in _info:
            _info[_k] = SF.walk(_info[_k])
CL.REGION_FAQ = SF.walk(CL.REGION_FAQ)
SERVICE_NAMES = {  # (이름, 한 줄 소개)
    "household": ("가구·대형 짐 수거", "장롱·침대·소파처럼 혼자 옮기기 어려운 가구를 분해해 수거합니다."),
    "appliances": ("가전 수거", "냉장고·세탁기·에어컨 등 가전을 떼어 내고 수거합니다."),
    "moving": ("이사 짐 수거", "이사 전후 남은 가구·가전·생활짐을 수거합니다."),
    "estate": ("유품정리·집정리", "가족과 남길 물건을 정한 뒤 집 안을 정리하고 수거합니다."),
    "trash-house": ("쓰레기집 정리", "쓰레기와 짐이 쌓인 집을 분류하고 수거합니다."),
    "office": ("사무실 집기 수거·철거", "책상·의자·파티션·캐비닛을 분해·철거해 수거합니다."),
    "store": ("상가 철거·원상복구", "폐업 매장의 집기와 인테리어를 철거하고 잔재를 수거합니다."),
    "demolition": ("실내철거·부분철거", "욕실·주방·칸막이 등을 철거하고 잔재를 수거합니다."),
    "business": ("창고·공사 잔재 수거", "창고와 공사 현장에 남은 자재와 짐을 수거합니다."),
    "small": ("소량 짐 수거", "가구 2~3개, 매트리스 한 장도 수거합니다."),
    "outdoor": ("화분·옥상·창고 정리", "화분과 옥상·베란다·창고 짐을 정리해 수거합니다."),
}
for _s in C.SERVICES + [M.TRASH_SERVICE]:
    if _s["slug"] in SERVICE_NAMES:
        _s["name"], _s["short"] = SERVICE_NAMES[_s["slug"]]

# ---------------------------------------------------------------- 데이터 정리
# 메뉴에서는 각 상황을 기존 관련 서비스 바로 뒤에서 찾을 수 있게 배치한다.
_service_source = {s["slug"]: s for s in C.SERVICES + [M.TRASH_SERVICE]}
SERVICES = [_service_source[k] for k in (
    "household", "stair-carry", "appliances", "moving", "studio-moveout", "emigration",
    "estate", "trash-house", "office", "store", "academy-clearout", "demolition", "business", "small", "outdoor",
)]
SERVICES.extend(s for k, s in _service_source.items() if k not in {o["slug"] for o in SERVICES})
for s in SERVICES:
    s.update({k: v for k, v in M.SERVICE_MORE.get(s["slug"], {}).items() if k in ("self", "approach")})
    s["more_faqs"] = M.SERVICE_MORE.get(s["slug"], {}).get("faqs", [])
SVC = {s["slug"]: s for s in SERVICES}
# 2026-12-17: 소비자 검색 의도(가구 방문수거·가정집 폐기물·이사 폐기물·폐가전 수거)에 맞춘 탭 제목. URL은 그대로 둔다.
SVC_TITLE = {
    "studio-moveout": "원룸·오피스텔 퇴거 짐 수거 | 서울·경기·인천 강산자원",
    "stair-carry": "엘리베이터 없는 빌라 계단 가구 수거 | 강산자원",
    "academy-clearout": "학원 폐업·이전 집기 수거 | 책상·의자·사물함 | 강산자원",
    "emigration": "이민정리·해외 이사 전 집 비우기 | 서울·경기·인천 강산자원",
    "household": "가구 방문수거·가정집 대형폐기물 수거 | 강산자원",
    "moving": "이사 폐기물 수거·이사 전후 남은 짐 방문수거 | 강산자원",
    "appliances": "폐가전 수거·냉장고·세탁기 방문수거 | 강산자원",
    "small": "소량 폐기물 수거·가구 한두 점 방문수거 | 강산자원",
}
SVC_SUB = {
    "studio-moveout": "퇴거 전 침대·가전·생활짐 반출",
    "stair-carry": "계단 폭과 가구 크기를 보고 실내에서 반출",
    "academy-clearout": "교실 책상·의자·사물함과 창고 짐 수거",
    "emigration": "해외로 보내지 않을 가구·가전과 생활짐 방문수거",
    "household": "장롱·침대·소파 분해해 방문수거", "appliances": "냉장고·에어컨·세탁기·업소용 가전",
    "moving": "이사 전후 남은 짐 한 번에", "estate": "부모님 댁·고인의 집 정리",
    "trash-house": "쓰레기와 짐이 쌓인 집 비우기", "office": "책상·파티션·캐비닛 철수",
    "store": "폐업 매장 철거부터 원상복구까지", "demolition": "욕실·주방·가벽·바닥재 철거",
    "business": "폐목재·파렛트·판넬·공사 잔재", "small": "가구 2~3개도 출동",
    "outdoor": "화분·옥상·베란다·창고 정리",
}


def has_img(cid):
    return os.path.exists(os.path.join(SRC, "images", "cases", f"{cid}-before.jpg")) and \
        os.path.exists(os.path.join(SRC, "images", "cases", f"{cid}-after.jpg"))


CASES = [dict(id=i, title=t, cat=c, service=s, desc=d) for i, t, c, s, d in M.CASES if has_img(i)]
CDT.DETAILS[:0] = FC.DETAILS  # 현장 촬영 사진 사례를 맨 앞에


def n_cases():
    """기존 전후 사진 집계. 공개 형식별 수를 합친 것이며 고유 현장 수는 아니다."""
    return len(CASES) + len(FC.DETAILS)
def category_count(k):
    return sum(1 for c in CASES if c["cat"] == k) + sum(1 for d in CDT.DETAILS if d["cat"] == k) + sum(1 for c in IC.INSTA_CASES if c["cat"] == k)


def public_record_count():
    return len(CASES) + len(CDT.DETAILS) + len(IC.INSTA_CASES) + len(RECORDS)


CDT.DETAIL.update({d['slug']: d for d in FC.DETAILS})
CASE = {c["id"]: c for c in CASES}
CATS = [(k, n, d) for k, n, d in M.CASE_CATS if any(c["cat"] == k for c in CASES)]
CAT_NAME = {k: n for k, n, _ in CATS}
ITEMS = M.ITEMS
ITEM_BY_SLUG = {i['slug']: i for i in ITEMS}
GUIDES = list(C.GUIDES) + [M.TRASH_GUIDE]


def cases_for_service(slug, n=3):
    own = [CASE[i] for i in SVC[slug].get("cases", []) if i in CASE]
    auto = [c for c in CASES if c["service"] == slug and c not in own]
    return (own + auto)[:n]


def load_json(name):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


BLOG = []
INSTA = []
PAGES = []  # (path, title, desc, images, indexable)
RSS_CASES = []  # (path, title, published, public article body)


def url(path):
    return C.SITE_URL.rstrip("/") + "/" + ("" if path == "index.html" else path)


def rel(from_path, to_path):
    return "../" * from_path.count("/") + to_path


# ---------------------------------------------------------------- 공유 썸네일(OG) 이미지
FONT_D = os.path.join(SRC, "fonts", "BlackHanSans-Regular.ttf")
FONT_B = os.path.join(SRC, "fonts", "IBMPlexSansKR-Bold.ttf")


def wrap_px(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=font) <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            while draw.textlength(word, font=font) > width:  # 아주 긴 단어는 글자 단위로 자른다
                k = len(word)
                while draw.textlength(word[:k], font=font) > width:
                    k -= 1
                lines.append(word[:k]); word = word[k:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


PAIR_RE = re.compile(r"images/cases/([A-Za-z0-9]+)-(?:before|after)\.jpg$")


def case_pair(photo):
    """사례 사진 경로면 (작업 전, 작업 후) 경로 쌍을 돌려준다."""
    if isinstance(photo, tuple):
        return photo
    m = PAIR_RE.search(photo or "")
    if not m:
        return None
    return case_photo(m.group(1), "before"), case_photo(m.group(1), "after")


def paste_pair(im, pair, box, big=False):
    """box 영역에 작업 전·후 사진을 나란히 붙이고 라벨을 단다. pair 세 번째 값이 있으면 그 라벨을 쓴다.
    big=True 면 검색 결과 작은 카드에서도 읽히도록 라벨을 크게, 가운데 선 가까이에 단다 (정사각형으로 잘려도 남게)."""
    labels = pair[2] if len(pair) > 2 else ("작업 전", "작업 후")
    pair = pair[:2]
    x0, y0, x1, y1 = box
    half = (x1 - x0) // 2
    d = ImageDraw.Draw(im)
    fl = ImageFont.truetype(FONT_D if big else FONT_B, max(18, (y1 - y0) // (11 if big else 26)))
    for i, src in enumerate(pair):
        ph = ImageOps.fit(Image.open(src).convert("RGB"), (half, y1 - y0), Image.LANCZOS)
        im.paste(ph, (x0 + i * half, y0))
    d.rectangle((x0 + half - 4, y0, x0 + half + 4, y1), fill="#f6c945")
    for i, label in enumerate(labels):
        tw = d.textlength(label, font=fl)
        pad = fl.size // 3
        bw, bh = tw + pad * 2, fl.size + pad * 2
        if big:  # 가운데 선 양옆
            bx = x0 + half - 10 - bw if i == 0 else x0 + half + 10
        else:
            bx = x0 + i * half + 16
        by = y0 + 16
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=pad, fill="#f6c945" if i else "#15211b")
        d.text((bx + pad, by + pad - fl.size // 10), label, font=fl, fill="#1b1600" if i else "#ffffff")


def photo_band(im, title, sub, band_h):
    """사진 아래쪽 밝은 띠에 제목·전화번호를 크게 넣는다 (모바일 검색 결과에서도 눈에 띄게)."""
    W, H = im.size
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - band_h, W, H), fill="#f6c945")
    t = title.split(":")[0].replace("·", ", ").replace("\n", " ").strip()  # 긴 사례 제목은 앞부분만
    maxw = min(W - 64, H - 40)  # 정사각형으로 잘려도 제목이 다 보이도록 가운데 정사각형 폭 안에
    size = int(band_h * 0.42)
    ft = ImageFont.truetype(FONT_D, size)
    while d.textlength(t, font=ft) > maxw and size > int(band_h * 0.34):
        size -= 2; ft = ImageFont.truetype(FONT_D, size)
    while d.textlength(t, font=ft) > maxw and ", " in t:  # 길면 쉼표 앞까지만 (글자를 작게 줄이기보다 크게 보이게)
        t = t.rsplit(", ", 1)[0]
    while d.textlength(t, font=ft) > maxw and size > 36:
        size -= 2; ft = ImageFont.truetype(FONT_D, size)
    if d.textlength(t, font=ft) > maxw:
        while d.textlength(t + "…", font=ft) > maxw:
            t = t[:-1]
        t += "…"
    # 검색 결과가 가운데를 정사각형으로 잘라 보여주므로 글자는 가운데 정렬
    d.text((W // 2, H - band_h + int(band_h * 0.36)), t, font=ft, fill="#15211b", anchor="mm")
    fs = ImageFont.truetype(FONT_B, int(band_h * 0.18))
    while d.textlength(sub, font=fs) > W - 64:
        fs = ImageFont.truetype(FONT_B, fs.size - 2)
    d.text((W // 2, H - int(band_h * 0.22)), sub, font=fs, fill="#3b3200", anchor="mm")


_BRIGHT = []


def bright_cases():
    """검색 결과에서 눈에 띄도록 작업 전·후 사진이 둘 다 밝은 사례만 고른다 (어두운 지하·야간 사진 제외)."""
    if not _BRIGHT:
        for c in CASES:
            try:
                m = min(ImageStat.Stat(Image.open(case_photo(c["id"], sd)).convert("L").resize((64, 64))).mean[0] for sd in ("before", "after"))
            except OSError:
                continue
            if m > 120:
                _BRIGHT.append(c)
        if not _BRIGHT:
            _BRIGHT.extend(CASES)
    return _BRIGHT


THUMB_BG, THUMB_Y, THUMB_K = "#fffdf3", "#f6c945", "#15211b"
THUMB_LOG = []
THUMB_REV = "-r2"  # stable URLs for unchanged 1080px promotion cards
SEARCH_THUMB_REV = "-r4"  # all search/share artwork is now square
SEARCH_THUMB_SIZE = 1080
SEARCH_THUMB_PHOTO_HEIGHT = 637
# Retain every previous search image URL, including the four r3 service cards.
SERVICE_PAIR_REFRESH = {"emigration", "stair-carry", "studio-moveout", "academy-clearout"}
THUMB_ASSETS = {}


def revised_image(path):
    stem, ext = os.path.splitext(path)
    rev = SEARCH_THUMB_REV if path.startswith(("images/og/", "images/thumb/")) else THUMB_REV
    return stem + rev + ext


def thumb_publish(im, path, **options):
    """Keep the previous image URL as an alias of the refreshed artwork."""
    new_path = revised_image(path)
    dest = os.path.join(DIST, new_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    im.save(dest, **options)
    stem, ext = os.path.splitext(path)
    aliases = [path]
    for rev in (THUMB_REV, "-r3"):
        if rev == "-r3" and os.path.basename(stem) not in {"services-" + k for k in SERVICE_PAIR_REFRESH}:
            continue
        alias = stem + rev + ext
        if alias != new_path:
            aliases.append(alias)
    for alias in aliases:
        shutil.copyfile(dest, os.path.join(DIST, alias))
    THUMB_ASSETS[new_path] = (im.size, aliases)
    return new_path


def resolve_thumbnail_photo(photo):
    """Resolve known local photos; never label a single or missing photo as before/after."""
    if isinstance(photo, str) and not os.path.isabs(photo):
        local = os.path.join(DIST, photo)
        if os.path.isfile(local):
            photo = local
    pair = case_pair(photo)
    if pair and all(os.path.isfile(x) for x in pair[:2]):
        return pair, None
    if isinstance(photo, str) and os.path.isfile(photo):
        return None, photo
    return None, os.path.join(DIST, "images", "logo.png")


def _runs(text, size):
    """BlackHanSans 에 없는 글자(·)는 IBM Plex 로 바꿔 그린다."""
    fd, fb = ImageFont.truetype(FONT_D, size), ImageFont.truetype(FONT_B, size)
    return [(ch, fd if ch not in "·,()~" else fb) for ch in text]


def _mixed_w(d, text, size):
    return sum(d.textlength(c, font=f) for c, f in _runs(text, size))


def _mixed(d, text, cx, cy, size, fill):
    x = cx - _mixed_w(d, text, size) / 2
    for c, f in _runs(text, size):
        d.text((x, cy), c, font=f, fill=fill, anchor="lm")
        x += d.textlength(c, font=f)


def _fit_size(d, text, maxw, size, low=34):
    while _mixed_w(d, text, size) > maxw and size > low:
        size -= 2
    return size


def thumb_lines(key, title):
    """섬네일 두 줄 문구: (위 한 줄, 노란 박스 키워드). 페이지 제목만 나눠 쓰고 새 사실은 만들지 않는다."""
    if key == "home":
        return "버리기 힘든 짐,", "한 번에 비워드려요"
    t = re.split(r"[:|]|, ", title.replace("\n", " "))[0].strip()
    t = re.sub(r"\s*(수거 )?(작업 )?전후 사진$", "", t)
    t = re.sub(r"\s+", " ", t)
    words = t.split(" ")
    kw = words.pop()
    while words and len(words[-1]) + 1 + len(kw) <= 11:
        kw = words.pop() + " " + kw
    if len(kw) <= 2 and words:  # '수거'처럼 너무 짧으면 앞 낱말을 붙인다
        kw = words.pop() + " " + kw
    l1 = " ".join(words)
    if len(l1) > 20:  # 위 줄이 너무 길면 앞쪽(지역·장소)만 남긴다
        cut = []
        for w in words:
            if len(" ".join(cut + [w])) > 20:
                break
            cut.append(w)
        l1 = " ".join(cut) or l1[:20]
    if not l1:
        if key.startswith(("local-", "cases-", "areas-")):
            l1 = "사진 한 장이면 무료 견적"
        else:
            l1 = "집 안에서 꺼내 분해까지"
    THUMB_LOG.append((key, title, l1, kw))
    return l1, kw


def _badge(d, xy, txt, size, bg, fg):
    f = ImageFont.truetype(FONT_D, size)
    tw = d.textlength(txt, font=f)
    p = size // 3
    x, y = xy
    d.rounded_rectangle((x, y, x + tw + 2 * p, y + size + 2 * p), radius=size // 2, fill=bg)
    d.text((x + p, y + p - size // 10), txt, font=f, fill=fg)
    return tw + 2 * p


def _draw_card(im, pair, single, l1, kw, ph, text_w, badge_xs):
    """위: 작업 전·후 사진과 전/후 배지, 노란 줄 / 아래: 굵은 한 줄 + 노란 박스 키워드. 글자는 칸 안에서만 줄어들어 겹치지 않는다."""
    W, H = im.size
    d = ImageDraw.Draw(im)
    if pair:
        half = W // 2
        for i, src in enumerate(pair[:2]):
            im.paste(ImageOps.fit(Image.open(src).convert("RGB"), (half - 5, ph), Image.LANCZOS), (i * (half + 5), 0))
        d.rectangle((half - 5, 0, half + 5, ph), fill=THUMB_BG)
        bs = max(60, ph // 6)
        short = {"작업 전": "전", "작업 과정": "중", "작업 후": "후"}
        labs = [short.get(x, x) for x in (pair[2] if len(pair) > 2 else ("작업 전", "작업 후"))]
        _badge(d, (badge_xs[0], 24), labs[0], bs, THUMB_K, "#ffffff")
        _badge(d, (badge_xs[1], 24), labs[1], bs, THUMB_Y, THUMB_K)
        d.polygon([(half - 22, ph // 2 - 36), (half + 26, ph // 2), (half - 22, ph // 2 + 36)], fill=THUMB_Y, outline=THUMB_K, width=4)
    elif single:
        source = Image.open(single)
        name = os.path.basename(single)
        if name.startswith("gangsani-") or name == "logo.png":
            # Brand illustrations are not evidence of a specific field case.
            d.rectangle((0, 0, W, ph), fill=("#174b36" if name.startswith("gangsani-") else THUMB_BG))
            art = ImageOps.contain(source.convert("RGBA"), (int(W * .85), int(ph * .88)), Image.LANCZOS)
            im.paste(art, ((W - art.width) // 2, (ph - art.height) // 2), art)
        else:
            im.paste(ImageOps.fit(source.convert("RGB"), (W, ph), Image.LANCZOS), (0, 0))
    d.rectangle((0, ph, W, ph + 14), fill=THUMB_Y)
    rest = H - ph - 14
    l1_h = int(rest * 0.36)
    s1 = _fit_size(d, l1, text_w, int(l1_h * 0.78))
    _mixed(d, l1, W // 2, ph + 14 + l1_h // 2 + 4, s1, THUMB_K)
    top, bot = ph + 14 + l1_h, H - 24
    s2 = _fit_size(d, kw, text_w - 80, int((bot - top) * 0.74))
    w2 = _mixed_w(d, kw, s2)
    d.rectangle((W // 2 - w2 / 2 - 40, top, W // 2 + w2 / 2 + 40, bot), fill=THUMB_Y)
    _mixed(d, kw, W // 2, (top + bot) // 2, s2, THUMB_K)


def _square_search_art(key, title, photo):
    """공유 및 검색 대표 이미지는 동일한 1080×1080 원본과 템플릿으로 제작한다."""
    pair, single = resolve_thumbnail_photo(photo)
    S = SEARCH_THUMB_SIZE
    im = Image.new("RGB", (S, S), THUMB_BG)
    l1, kw = thumb_lines(key, title)
    _draw_card(im, pair, single, l1, kw, SEARCH_THUMB_PHOTO_HEIGHT, S - 90, (24, S // 2 + 29))
    return im


def make_og(key, title, sub, photo):
    """정사각형 공유 카드. 예전 가로형 주소도 동일한 정사각형 파일로 유지한다."""
    return thumb_publish(_square_search_art(key, title, photo), f"images/og/{key}.jpg",
                         quality=86, optimize=True, progressive=True)


def make_thumb(key, title, photo):
    """정사각형 대표 썸네일. 한 장짜리 기록은 전후 표시 없는 동일 템플릿으로 생성한다."""
    return thumb_publish(_square_search_art(key, title, photo), f"images/thumb/{key}.jpg",
                         quality=86, optimize=True, progressive=True)


def case_photo(cid, side="after"):
    """사례 사진 경로. 블로그에서 자동으로 뽑은 사례(a…)는 빌드 때 dist 에 만든다."""
    if cid.startswith("a"):
        return os.path.join(DIST, "images", "cases", f"{cid}-{side}.jpg")
    return os.path.join(SRC, "images", "cases", f"{cid}-{side}.jpg")


CASE_REGION_ALL = dict(M.CASE_REGION)


def add_blog_cases():
    """블로그 글의 작업 전·후 사진 쌍을 사례 카드로 추가한다 (blog_cases.py). 새 글이 올라오면 자동으로 늘어난다."""
    global CASES, CASE, CATS, CAT_NAME
    import photo_dups
    post_date = {x["id"]: (x["date"], x["id"]) for x in BLOG}
    images = {}
    for x in BLOG:
        for bl in x["blocks"]:
            p = os.path.join(DATA, "blog_img", bl.get("src", ""))
            if bl["t"] == "img" and os.path.exists(p):
                images[bl["src"]] = (x["id"], p)
    dups = photo_dups.find(images, os.path.join(DATA, "photo_dups.json"))
    owner = {n: v[0] for n, v in images.items()}

    def is_dup(src, pid):  # 더 먼저 올라온 다른 글에 같은 사진이 있으면 중복
        return any(post_date[owner[o]] < post_date[pid] for o in dups.get(src, []))
    auto = BCX.extract(BLOG, is_dup)
    out_dir = os.path.join(DIST, "images", "cases")
    by_source = {d["source"].rsplit("/", 1)[-1]: d["slug"] for d in CDT.DETAILS}
    added = []
    for a in auto:
        ok = True
        for side in ("before", "after"):
            src, crop = a[side]
            try:
                im = Image.open(os.path.join(DATA, "blog_img", src)).convert("RGB")
            except OSError:
                ok = False
                break
            w, h = im.size
            if crop == "L":
                im = im.crop((0, 0, w // 2 - 3, h))
            elif crop == "R":
                im = im.crop((w // 2 + 3, 0, w, h))
            im = ImageOps.fit(im, (900, 1200), Image.LANCZOS)
            im.save(os.path.join(out_dir, f"{a['id']}-{side}.jpg"), quality=82, optimize=True, progressive=True)
        if not ok:
            continue
        added.append(dict(id=a["id"], title=a["title"], cat=a["cat"], service=a["service"], desc=a["desc"],
                          region=a["region"], post=a["post"], date=a["date"]))
        if a["region"]:
            CASE_REGION_ALL[a["id"]] = a["region"]
        if a["post"] in by_source:
            CDT.CARD_TO_DETAIL[a["id"]] = by_source[a["post"]]
    CASES = added + CASES
    CASE = {c["id"]: c for c in CASES}
    CATS = [(k, n, d) for k, n, d in M.CASE_CATS if any(c["cat"] == k for c in CASES)]
    CAT_NAME = {k: n for k, n, _ in CATS}
    print(f"블로그 사진 사례 {len(added)}건 추가")


DEFAULT_PHOTO = case_photo("b275")

# ---------------------------------------------------------------- 공통 조각
ICON_PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>'
ICON_CHAT = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3C6.5 3 2 6.6 2 11c0 2.8 1.8 5.3 4.6 6.7l-1 3.6c-.1.4.3.7.6.5l4.2-2.8c.5.1 1.1.1 1.6.1 5.5 0 10-3.6 10-8.1S17.5 3 12 3z"/></svg>'
ICON_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'


def btn_call(label=None, loc="본문"):
    """전화 버튼. data-loc(상단·본문·하단·고정), data-channel, data-region 은 클릭 측정에 쓰인다."""
    return (f'<a class="btn btn-call" href="tel:{B["phone"].replace("-", "")}" data-loc="{loc}" data-channel="call"'
            f'{region_attr()}>{ICON_PHONE}<span>{e(label or B["phone"])}</span></a>')


def btn_kakao(label="카톡으로 사진 견적", loc="본문"):
    return (f'<a class="btn btn-kakao" href="{B["kakao_chat"]}" target="_blank" rel="noopener" data-loc="{loc}" data-channel="kakao"'
            f'{region_attr()}>{ICON_CHAT}<span>{e(label)}</span></a>')


# 지역 페이지를 그리는 동안 그 지역 이름을 버튼에 붙인다 (지역별 클릭 측정).
PAGE_REGION = [""]


def region_attr():
    reg = PAGE_REGION[0]
    return f' data-region="{e(reg)}"' if reg else ''


def menu_groups():
    """메가메뉴 구성: (제목, 대표 링크, [(링크, 이름, 설명)], 촘촘하게 여부)"""
    col = [(f"column/{t['slug']}.html", t["title"], "") for t in CL.TOPIC.values()]
    loc = [(f"local/{r['slug']}.html", r["name"], "") for r in CL.REGION.values()]
    svc = [(f"services/{s['slug']}.html", s["name"], SVC_SUB[s["slug"]]) for s in SERVICES]
    clinic_pos = next((i + 1 for i, (link, _, _) in enumerate(svc) if link == "services/office.html"), len(svc))
    svc.insert(clinic_pos, (CLINIC_PATH, "병원·의원 가구·가전 수거", "폐업·이전·리뉴얼·일반 집기 교체"))
    return [
        ("서비스", "services/index.html", svc, False),
        ("품목별 안내", "items/index.html", [(f"items/{i['slug']}.html", i["name"], i["sub"]) for i in ITEMS], False),
        ("작업사례", "cases/index.html", [("cases/index.html", "전체 사례", f"공개 기록·사진 카드 {public_record_count()}개"), ("cases/index.html#detail", "현장 상세 기록", f"과정까지 정리한 {len(CDT.DETAILS)}건")] +
         [(f"cases/{k}.html", n, f"기록·사진 카드 {category_count(k)}개") for k, n, _ in CATS], False),
        ("폐기물 칼럼", "column/index.html", col, True),
        ("지역별 안내", "local/index.html", loc, True),
        ("소식", "videos.html", [("videos.html", "현장 영상", "인스타그램 릴스")], False),
        ("이용안내", "estimate.html", [("estimate.html", "무료견적·작업 절차", "7단계 절차와 비용 기준"), ("price.html", "폐기물 수거 비용", "기본 10만원부터, 1톤 기준"), ("areas/index.html", "출동지역", "서울·경기·인천 전 지역"),
                                    ("guide/index.html", "폐기물 배출 가이드", f"현장 경험으로 쓴 안내 {len(GUIDES) + len(PI.GUIDES)}편"), (PI.SAME_DAY, "당일·급한 수거 예약", "배차와 현장 조건 확인"), (PI.NIGHT, "24시간 상담·야간·새벽 예약", "희망 시간 예약"), (PI.REMOTE, "비대면 수거 안내", "현장 부재 시 사전 협의"), (PI.INVOICE, "세금계산서 발행 안내", "사업장 비용 증빙"), ("faq.html", "자주 묻는 질문", "견적·일정·작업 범위"),
                                    ("reviews.html", "고객 후기", "당근·플레이스 후기")], False),
        ("회사소개", "about.html", [("about.html", "강산자원 소개", "30년 경력, 근거와 운영 방식"),
                                 ("contact.html", "연락처", "전화·카카오톡 상담"), ("character.html", "강산이 소개", "강산자원 캐릭터")], False),
    ]


def fit(text, limit):
    """네이버 권장 길이(제목 40자, 설명 80자)에 맞춘다. 문장·쉼표 단위로 자르고 안 되면 단어 단위."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for sep in (". ", ", ", " · ", " "):
        i = cut.rfind(sep)
        if i >= limit * 0.6:
            return cut[:i].rstrip(" ,·") + ("." if sep == ". " else "")
    return cut.rstrip()


LASTMOD_FILE = os.path.join(DATA, "lastmod.json")
LASTMOD_OLD = {}
LASTMOD = {}


def lastmod_for(path, *parts):
    """본문이 실제로 바뀐 날짜. 내용 해시가 지난 빌드와 같으면 예전 날짜를 그대로 쓴다."""
    h = hashlib.sha1("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    old = LASTMOD_OLD.get(path)
    d = old["date"] if old and old.get("hash") == h else TODAY
    LASTMOD[path] = {"hash": h, "date": d}
    return d


def content_group(path):
    """측정 이벤트에 붙일 콘텐츠 분류 (페이지 종류, 세부 주제)."""
    top = path.split("/")[0].replace(".html", "")
    group = {"index": "home", "services": "service", "items": "item", "cases": "case", "column": "column",
             "local": "region", "estimate": "process", "guide": "guide", "areas": "area", "daily": "daily"}.get(top, top)
    topic = path.rsplit("/", 1)[-1].replace(".html", "") if "/" in path else ""
    return group, ("" if topic == "index" else topic)



PAGE_CHAR = [  # (경로 앞부분, 캐릭터, 말풍선) 위에서부터 먼저 맞는 것
    ("items/wardrobe", "wardrobe", "장롱은 분해해서 조심히 옮겨요"), ("items/bed-mattress", "bed", "침대도 분해해서 수거해요"),
    ("items/sofa", "sofa-carry", "소파도 벽에 닿지 않게"), ("items/fridge", "fridge", "큰 냉장고는 문을 떼서 옮겨요"),
    ("items/washer", "fridge", "무거운 가전도 맡겨 주세요"), ("items/aircon", "tools", "에어컨은 분리부터 확인해요"),
    ("items/fitness", "treadmill", "런닝머신도 맡겨 주세요"), ("items/office-furniture", "desk", "책상·서랍장도 한 번에"),
    ("items/partition", "tools", "칸막이는 해체해서 옮겨요"), ("items/plants", "lift", "무거운 화분도 들어 드려요"),
    ("items/pallet-wood", "lift", "무거운 짐도 직접 들어요"), ("items/index", "lift", "버리실 물건을 골라 보세요"),
    ("services/household", "lift", "가정집 짐, 수거해요"), ("services/appliances", "fridge", "큰 가전도 조심조심"),
    ("services/moving", "wardrobe", "이사 전 가구, 한 번에 정리해요"), ("services/estate", "thanks", "소중한 물건은 먼저 챙겨 드려요"),
    ("services/clinic-clearout", "desk", "병원 가구·가전도 상담해요"),
    ("services/office", "desk", "사무실 책상·집기도 정리해요"), ("services/store", "tools", "폐업 정리, 해체부터 함께해요"),
    ("services/demolition", "tools", "철거는 공구 챙겨서 출동"), ("services/business", "lift", "사업장 짐도 맡겨 주세요"),
    ("services/small", "done", "한 점만 있어도 괜찮아요"), ("services/outdoor", "clean", "작업한 자리까지 확인해요"),
    ("services/", "lift", "어떤 짐이든 상담해 보세요"),
    ("estimate", "estimate", "사진 보내면 견적 나와요"), ("price", "calc", "비용은 이렇게 정해져요"),
    ("faq", "faq", "궁금한 건 다 물어보세요"), ("reviews", "review", "고객님이 남겨 주신 후기예요"),
    ("contact", "call", "상담은 24시간 받아요"), ("about", "thanks", "강산자원을 소개합니다"),
    ("areas/", "map", "서울·경기·인천 어디든"), ("local/", "map", "우리 동네도 찾아가요"),
    ("cases/detail/", "done", "작업 과정을 확인해 보세요"), ("cases/record/", "photo", "현장 사진으로 남겼어요"),
    ("cases/instagram/", "photo", "인스타그램 현장 기록이에요"), ("cases/", "done", "작업 전후를 확인해 보세요"),
    ("column/", "measure", "현장 경험으로 정리했어요"), ("guide/", "photo", "버리기 전에 확인해 보세요"),
    ("videos", "photo", "현장 영상을 모았어요"),
]


def page_char(path):
    for pre, k, say in PAGE_CHAR:
        if path.startswith(pre):
            return k, say
    return None

# 네이버 플레이스용 강산자원 원본 안내 카드를 주제별 페이지에 한 번씩 배치한다.
PLACE_CARDS = {
    "about.html": ("강산자원의 작업 안내", (
        ("experience", "폐기물 수거·철거 30년 경력", "강산자원의 현장 경험과 기본 작업 범위를 소개합니다.", None),
        ("surface-protection", "바닥과 벽을 살피면서 옮깁니다", "좁은 현관이나 보호가 필요한 바닥이 있으면 견적 문의 때 알려 주세요.", None),
    )),
    "contact.html": ("카카오톡으로 사진 보내기", (
        ("kakao", "강산자원 카카오톡 채널 상담", "사진과 수거 지역을 보내면 가견적을 안내합니다. 작업 일정과 최종 견적은 따로 확인합니다.", "kakao"),
    )),
    "estimate.html": ("사진 견적과 방문 예약 안내", (
        ("photo-quote", "사진과 수거 지역을 보내면 견적 안내", "버릴 물건 전체와 큰 물건별 사진, 지역·층수·엘리베이터 유무, 희망 날짜를 함께 보내 주세요.", None),
        ("reservation", "방문 작업은 100% 예약제", "희망 날짜와 시간대를 알려 주시면 가능한 일정으로 잡습니다.", None),
        ("weekends", "주말·공휴일·명절·새벽·야간 출동 가능", "크리스마스·설날·추석, 토요일·일요일, 오전 7시·8시와 저녁 7시 이후에도 출동 예약 가능합니다. 희망 시간을 알려 주세요.", None),
    )),
    "areas/index.html": ("방문 수거 지역 한눈에 보기", (
        ("service-area", "서울·경기·인천 방문수거", "시·구·동을 알려 주시면 방문 일정과 반출 조건을 확인합니다.", None),
    )),
    "services/household.html": ("가구 방문수거 전에 알아두세요", (
        ("indoor-pickup", "무거운 가구는 집 안에서부터 방문수거", "장롱이나 소파를 직접 밖으로 옮겨 놓지 않아도 됩니다.", None),
        ("stairs", "엘리베이터가 없어도 계단 반출 상담", "층수와 계단 폭, 좁은 계단참이 있는지 알려 주세요.", None),
        ("pickup-steps", "가구 분해와 수거 과정", "분해와 반출 범위는 사전에 맞추고, 품목별 배출·처리 방법은 견적 상담 때 안내합니다.", None),
        ("cleanup", "가구를 비운 자리까지 마무리 확인", "수거 자리의 기본 정리 범위는 현장마다 다릅니다. 입주 청소·소독은 기본 작업에 포함되지 않습니다.", None),
    )),
    "items/wardrobe.html": ("대형 장롱 수거 전후 안내", (
        ("wardrobe", "대형 장롱을 수거하기 전과 후", "장롱 전체와 주변 통로를 찍어 보내 주세요. 분해가 필요한지 확인해 드립니다.", "cases/index.html"),
    )),
    "items/sofa.html": ("소파 수거 전후 안내", (
        ("sofa", "소파를 수거하기 전과 후", "소파 길이와 현관 폭을 함께 알려 주시면 반출 방법을 안내합니다.", "cases/index.html"),
    )),
}


# 기존 네이버 플레이스용 홍보 카드 13개: 동일한 제목·캡션·연결 주소를 유지하고
# 새 대표 썸네일 색상/키워드 박스만 공유한다. 사진 없는 안내는 기존 강산이 원본을 사용한다.
PLACE_CARD_ART = {
    "experience": ("30년 경력", "폐기물·철거", "thanks"),
    "surface-protection": ("바닥과 벽을 살피며", "조심히 수거", "floor"),
    "kakao": ("사진과 지역을 보내 주세요", "카카오톡 상담", "call"),
    "photo-quote": ("물건 사진·지역·희망 일정", "사진 무료 견적", "estimate"),
    "reservation": ("방문 일정 사전 확인", "100% 예약제", "booking"),
    "weekends": ("희망 날짜와 시간 상담", "주말·공휴일 예약", "call"),
    "service-area": ("수도권 방문수거", "서울·경기·인천", "map"),
    "indoor-pickup": ("무거운 짐도 집 안에서", "방문 수거", "lift"),
    "stairs": ("엘리베이터가 없어도", "계단 수거 상담", "stairs-carry"),
    "pickup-steps": ("작업 범위 사전 협의", "분해·수거·처리", "tools"),
    "cleanup": ("수거한 자리의", "마무리 확인", "clean"),
    "wardrobe": ("실제 작업사례", "대형 장롱 수거", "wardrobe-blue-door-10-panel"),
    "sofa": ("실제 작업사례", "소파 수거", "apartment-white-leather-corner-sofa"),
}


def make_place_cards():
    keys = {card[0] for _, cards in PLACE_CARDS.values() for card in cards}
    if keys != set(PLACE_CARD_ART):
        raise ValueError("PLACE_CARD_ART mapping must cover every public card")
    for key, (l1, kw, art) in PLACE_CARD_ART.items():
        pair = detail_pair(CDT.DETAIL[art]) if key in ("wardrobe", "sofa") else None
        single = None if pair else os.path.join(DIST, "images", "char", f"gangsani-{art}.png")
        if single and not os.path.isfile(single):
            raise ValueError(f"Missing original mascot artwork: {art}")
        inner = Image.new("RGB", (1080, 1030), THUMB_BG)
        _draw_card(inner, pair, single, l1, kw, 600, 990, (24, 569))
        im = Image.new("RGB", (1080, 1080), THUMB_BG)
        im.paste(inner, (0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 1030, 1080, 1080), fill="#174b36")
        f = ImageFont.truetype(FONT_B, 27)
        d.text((540, 1054), "강산자원 · " + B["phone"], fill="#ffffff", font=f, anchor="mm")
        thumb_publish(im, f"images/place-cards/{key}.webp", quality=86, method=4)


def place_card_section(path):
    config = PLACE_CARDS.get(path)
    if not config:
        return ""
    title, cards = config
    figures = []
    for key, heading, caption, link in cards:
        src = revised_image(f"images/place-cards/{key}.webp")
        photo = img(path, src, heading, 1080, 1080)
        if link == "kakao":
            action = f'<div class="btn-row">{btn_kakao()}</div>'
        elif link:
            action = f'<p class="place-promo-more"><a href="{rel(path, link)}">실제 작업사례 더 보기</a></p>'
        else:
            action = ""
        figures.append(f'<figure class="place-promo-card">{photo}<figcaption><strong>{e(heading)}</strong><p>{e(caption)}</p>{action}</figcaption></figure>')
    return f"""<section class="section band" id="service-cards" aria-labelledby="service-card-title"><div class="wrap">
    <div class="section-head"><h2 id="service-card-title">{e(title)}</h2></div>
    <div class="place-promo-grid">{"".join(figures)}</div>
  </div></section>"""


# 2026-12-29: customer-facing quote and field-case navigation refresh.
# Existing URLs, copy, photos, canonical rules and visual system are retained.
WAREHOUSE_PATH = "services/warehouse-clearout.html"
CLINIC_PATH = "services/clinic-clearout.html"
WAREHOUSE_CASES = ("paju-unjeong-warehouse-closure-bulk-waste-clear",
                   "jongno-office-closure-warehouse-mixed-waste-pickup")
QUOTE_PLAN = {
    "wardrobe": ("장롱·붙박이장", "장롱 통수와 문짝 수, 높이·폭, 벽·천장 고정 여부", "이동식 장롱인지 붙박이장인지, 문과 계단에서 돌릴 공간, 남길 벽·바닥",
                 "장롱 전체·내부·고정 부분과 계단 사진", ("bucheon-villa-5f-no-elevator-whole-house-clear", "yeongdeungpo-dangsan-wardrobe-shelf")),
    "storage-furniture": ("책장·수납장·서랍장", "가구별 수량과 높이, 유리·거울·벽 고정 여부", "큰 책장은 분해 필요 여부와 문 폭·계단참을 확인",
                         "각 가구 전체와 벽 고정 부분, 내용물이 남은 상태", ("mapo-seongsan-villa-2f-stair-desk-bookcase-drawers-pickup",)),
    "bed-mattress": ("침대·매트리스", "싱글·퀸·킹 규격, 매트리스와 프레임 각각의 수량, 수납형·전동형·돌침대 여부", "프레임 해체, 매트리스가 통과할 출입문·계단·엘리베이터",
                     "침대 전체와 프레임 하단, 매트리스 및 출입문", ("eunpyeong-galhyeon-household-mattress-furniture", "bed-mattress-storage-frame")),
    "mattress": ("매트리스 한 장", "규격·두께·개수와 프레임을 남기는지 여부", "큰 매트리스가 현관과 계단에 걸리는지 확인",
                 "매트리스 전체와 옆면, 남길 프레임 표시", ("eunpyeong-galhyeon-household-mattress-furniture",)),
    "sofa": ("소파·안마의자", "소파의 좌석 수·카우치·코너 구성과 안마의자 모델·무게", "전동부·등받이 분리 가능 여부, 현관·복도·계단의 회전 공간",
             "전체와 옆면, 연결부·모델명, 가장 좁은 통로", ("eunpyeong-sinsa-massage-chair-disassembly-pickup", "goyang-hwajeong-massage-chair", "apartment-white-leather-corner-sofa")),
    "fridge": ("냉장고", "용량·모델, 양문형·김치냉장고·업소용 여부, 내부 내용물", "문짝 분리 필요 여부, 통로·엘리베이터 크기 및 빌트인 여부",
              "정면·모델표·내부와 현관/엘리베이터 사진", ("building-corridor-side-by-side-fridge-disassembly", "gangdong-amsa-fridge-washer-wardrobe-clear")),
    "aircon": ("에어컨·실외기", "벽걸이·스탠드, 본체·실외기 수량, 설치 상태", "실외기 위치·높이·접근 공간과 안전한 해체 범위",
               "본체와 실외기, 배관·고정 부분 및 안전한 접근 위치", ("gangnam-sinsa-aircon-outdoor-unit-removal",)),
    "washer": ("세탁기·건조기", "통돌이·드럼·건조기 규격, 수량과 설치 상태", "배수·급수 연결, 좁은 세탁실·화장실, 적층 여부",
               "전체와 설치 공간, 배수·급수 연결, 출입문", ("gangdong-amsa-fridge-washer-wardrobe-clear", "gwanak-nakseongdae-fridge-washer-water-purifier-pickup")),
    "fitness": ("운동기구", "러닝머신·실내 자전거·운동기구 종류, 크기·수량과 전동부", "접이식·분리 가능 여부, 무게, 경사진 계단과 회전 공간",
                "제품 전체·측면·모델명과 출입 동선 사진", ("yongsan-seobinggo-apartment-emigration-whole-house-clear",)),
    "office-furniture": ("사무용 가구", "책상·의자·캐비닛·회의 테이블 수량과 규격", "대형 회의 테이블 분해, 화물 엘리베이터 및 건물 반출 가능 시간",
                        "공간별 전체·대표 집기와 차량 정차 위치", ("yeouido-office-closure-same-day-desk-chair-fridge", "gangnam-station-office-conference-table-removal")),
    "partition": ("사무실 파티션", "칸 수·너비·높이와 연결·고정 방식", "고정 시설 해체 범위와 반출 동선, 관리실 작업 허용 시간",
                  "파티션 전체·연결부·바닥 고정 부분", ()),
    "plants": ("화분·화환", "화분 크기·수량·흙 포함 여부와 화환 받침대", "무거운 흙과 도자기 화분, 엘리베이터 및 출입 시간",
               "화분·화환 전체와 개별 사진, 놓인 위치", ("mapo-hongdae-office-dead-opening-plants-same-day-pickup", "night-event-wreath-same-day-pickup")),
    "pallet-wood": ("파렛트·폐목재", "깔판·목재 수량, 길이·재질, 섞인 잔재", "차량 접근·상차 장소와 긴 자재의 반출 가능 여부",
                    "적재된 전체와 대표 재질·크기, 차량 진입로", WAREHOUSE_CASES),
    "books": ("책·헌책", "책장 칸 수, 상자·묶음 수량, 책장도 버리는지", "부피 대비 무게, 계단과 승강기, 보관 서류 구분",
              "책 더미·책장·상자 수량과 통로", ("jongno-gwanghwamun-office-books-boxes-mixed-waste-pickup", "books-stacks-empty-bookcase-clear")),
    "wreath": ("행사 화환", "화환 수량·크기와 받침대 포함 여부", "행사 종료 시간, 건물 출입 가능 시간·수거 위치",
               "화환 전체와 받침대, 출입구 사진", ("night-event-wreath-same-day-pickup",)),
}

# Each case is explicitly linked to a demonstrated condition, not inferred from an SEO keyword.
SCENARIO_GROUPS = (
    ("stair", "엘리베이터 없는 빌라·높은 층수", "services/stair-carry.html",
     ("bucheon-villa-5f-no-elevator-whole-house-clear", "mapo-seongsan-villa-2f-stair-desk-bookcase-drawers-pickup")),
    ("narrow", "좁은 계단·복도·승강기", "services/stair-carry.html",
     ("building-corridor-side-by-side-fridge-disassembly", "mangwon-villa-2nd-3rd-floor-whole-house-clear", "incheon-namdong-wardrobe-same-day-disassembly-elevator")),
    ("furniture", "대형 가구 현장 분해", "items/wardrobe.html",
     ("goyang-ilsanseo-apartment-large-bed-frame-disassembly-elevator", "incheon-namdong-wardrobe-same-day-disassembly-elevator", "bucheon-villa-5f-no-elevator-whole-house-clear", "yeongdeungpo-dangsan-wardrobe-shelf")),
    ("heavy", "안마의자·냉장고 분해 반출", "items/sofa.html#massage-chair",
     ("eunpyeong-sinsa-massage-chair-disassembly-pickup", "building-corridor-side-by-side-fridge-disassembly")),
    ("same-day", "당일 요청 후 방문수거", "guide/same-day-pickup.html",
     ("incheon-namdong-wardrobe-same-day-disassembly-elevator", "night-event-wreath-same-day-pickup", "yeouido-office-closure-same-day-desk-chair-fridge")),
    ("contactless", "비대면 수거", "guide/contactless-pickup.html",
     ("gangnam-samseong-contactless-moving-waste-2-truckloads",)),
    ("night", "주말·공휴일·새벽·야간 예약", "guide/night-pickup.html",
     ("night-event-wreath-same-day-pickup", "mapo-hongdae-office-dead-opening-plants-same-day-pickup", "paju-unjeong-warehouse-closure-bulk-waste-clear")),
    ("whole-home", "집 전체·대량 폐기물 정리", "services/moving.html",
     ("gwangjin-gunja-2f-whole-house-clear-6-truckloads", "gangnam-apgujeong-apartment-before-moving-waste-2-truckloads", "yongsan-seobinggo-apartment-emigration-whole-house-clear")),
    ("warehouse", "사업장·창고 폐업 정리", WAREHOUSE_PATH, WAREHOUSE_CASES),
)

SERVICE_PLAN = {
    "moving": ("이사 전과 이사 후, 어디에 남은 짐인가요?",
        "이사 전에는 가져갈 물건과 버릴 물건을 방마다 구분하고 이사 날짜·집 인도일을 알려 주세요. 이사 후에는 실내 반출인지 이미 1층에 내려놓은 짐인지 구분합니다. 같은 차량 2대 분량이라도 압구정동 실내 수거와 삼성동 1층 비대면 수거처럼 작업 조건·인원·시간이 다를 수 있습니다.",
        ("gangnam-apgujeong-apartment-before-moving-waste-2-truckloads","gangnam-samseong-contactless-moving-waste-2-truckloads","gwangjin-gunja-2f-whole-house-clear-6-truckloads"),
        (("price.html#one-ton-cost","차량 분량별 비용"),("guide/contactless-pickup.html","비대면 예약"),("services/emigration.html","이민 전후 정리")),
        ("1톤 트럭 2대 분량이면 이사 전후 수거 비용이 동일한가요?", "아닙니다. 삼성동 1층 비대면 현장과 압구정동 아파트 2층 실내 작업은 같은 2대 분량이지만 동선과 작업 시간이 달랐습니다. 차량 분량만으로 결제액을 계산하지 않고 사진과 현장에서 작업 범위를 확인합니다.")),
    "emigration": ("해외 출국 일정에 맞춰 집을 비우는 순서",
        "해외 운송할 짐, 국내에 보관할 짐, 폐기할 짐을 먼저 나누고 최종 포장일과 집 인도일을 알려 주세요. 이미 출국한 경우 현장 출입 권한이 있는 가족·대리인과 수거 범위를 협의합니다. 가구·가전·책과 생활짐은 함께 사진 견적을 받으세요. 강산자원은 국내 방문수거를 진행하며 해외 운송은 하지 않습니다.",
        ("yongsan-seobinggo-apartment-emigration-whole-house-clear",),
        (("items/books.html","대량 도서"),("services/moving.html","일반 이사 정리"),("guide/contactless-pickup.html","비대면 수거")),
        ("출국일 전에 집 전체를 하루에 비울 수 있나요?", "물량과 층수, 분해 및 반출 조건에 따라 필요한 시간과 차량이 달라집니다. 항공편·포장일·집 인도일보다 여유 있게 사전 예약해 주세요. 하루 작업을 보장하지 않습니다.")),
    "estate": ("부모님 댁·빈집 전체 정리는 보관 물건부터",
        "가족이 남길 사진·서류·귀중품과 수거할 가구·가전·생활짐을 먼저 구분해 주세요. 부모님 요양시설 입소나 집 매매·임대, 빈집 인도 전에도 같은 방식으로 상담합니다. 냉장고에 음식물이 남아 있거나 방마다 생활짐이 많으면 내부와 공간별 사진도 필요합니다. 큰 물량은 이틀 이상 걸릴 수 있습니다.",
        ("nowon-estate-cleanup","house-full-clear-cabinet-bed-hallway","gwangjin-gunja-2f-whole-house-clear-6-truckloads"),
        (("guide/estate-cleanup-guide.html","유품정리 준비"),("items/fridge.html","냉장고·내용물"),("price.html#one-ton-cost","대량 수거 비용")),
        ("가족이 현장에 오기 어려운 빈집도 맡길 수 있나요?", "출입 권한이 확인된 가족이나 대리인과 남길 물건, 수거 범위, 방문 시간을 먼저 정합니다. 작업 후 사진 전달을 상담할 수 있습니다. 중요한 일은 가족 확인 후 진행해 주세요.")),
    "office": ("폐업·이전 시 일반 집기와 철거를 나눠 요청하세요",
        "책상·의자·회의 테이블·캐비닛·책·박스 등 이동식 집기는 개수와 대표 사진을 보내 주세요. 병원·의원이나 학원에서 사용하는 일반 사무용 집기도 품목별로 상담할 수 있으나 의료폐기물·약품·감염성 물질·특수 의료장비는 일반 집기 수거 대상이라고 안내하지 않습니다. 보관 문서와 임대 장비는 미리 분리하고 관리실 반출 시간을 확인하세요.",
        ("yeouido-office-closure-same-day-desk-chair-fridge","jongno-gwanghwamun-office-books-boxes-mixed-waste-pickup"),
        (("items/office-furniture.html","사무용 가구"),("services/academy-clearout.html","학원 폐업"),(WAREHOUSE_PATH,"창고 정리"),("guide/business-invoice.html","사업장 견적·세금계산서")),
        ("병원 폐업 때 책상·의자 같은 일반 집기도 문의할 수 있나요?", "일반 사무용 가구와 생활 집기의 사진을 보내 수거 가능 범위를 먼저 확인하세요. 의료폐기물·약품·특수 의료장비는 일반 집기에 섞지 말고 별도 적법한 처리 방법을 확인해야 합니다.")),
    "academy-clearout": ("교실·사무실·창고별 집기 수량을 알려 주세요",
        "학생 책상·의자·사물함·책장과 교재, 소형 가전은 공간별로 정리 범위를 구분합니다. 남겨 둘 화이트보드나 시설, 임대 장비는 표시해 주세요. 수업 종료 후나 퇴거 직전이면 건물 반출 가능 시간과 엘리베이터를 확인한 뒤 예약을 잡습니다.",
        ("songpa-jamsil-academy-closure-stair-furniture-pickup","academy-office-locker-shelf-clear"),
        (("items/office-furniture.html","책상·의자 견적"),("items/books.html","책·교재 정리"),("guide/night-pickup.html","야간 예약")),
        ("집기만 수거하고 고정 시설은 그대로 둘 수 있나요?", "네. 남길 고정 시설과 가져갈 이동식 집기를 표시해 주세요. 시설 철거가 필요하다면 임대인과 합의한 범위를 확인한 뒤 별도로 상담합니다.")),
    "store": ("상가·음식점 폐업: 집기 수거와 원상복구 범위",
        "테이블·의자·진열장 같은 이동식 집기와 냉장고·쇼케이스, 고정된 가벽·간판·바닥은 작업이 다릅니다. 비울 물건과 철거 대상 사진을 구분하고 영업 종료·임대차 인도일을 알려 주세요. 여의도 음식점 사례는 홀 집기 수거이며 전체 원상복구 사례가 아닙니다.",
        ("yeouido-restaurant-closure-table-chair-removal","yeouido-office-closure-same-day-desk-chair-fridge"),
        (("services/office.html","사무실 집기 수거"),("services/demolition.html","실내철거"),(WAREHOUSE_PATH,"폐업 창고 정리")),
        ("영업을 마친 뒤 식탁과 의자만 수거할 수 있나요?", "이동식 집기 수거만 상담할 수 있습니다. 영업 종료 시간과 건물 출입 가능 시간, 집기 수량 및 사진을 보내 주세요. 당일·야간은 배차 및 건물 조건을 확인해야 합니다.")),
    "business": ("사업장·공사 잔재와 창고의 수거 범위를 구분하세요",
        "폐가구와 목재·철제 프레임, 포장재, 생활 잔짐이 섞인 경우 적재량뿐 아니라 재질·크기·상차 공간을 확인합니다. 공사 후 이미 분리된 마대·판재와 고정 시설을 철거하는 작업은 견적 범위가 다릅니다. 내용물이나 재질을 알 수 없는 마대, 유해물질 및 별도 처리 대상은 미리 알려 주세요.",
        ("paju-unjeong-warehouse-closure-bulk-waste-clear","jongno-office-closure-warehouse-mixed-waste-pickup","gangnam-office-interior-waste"),
        ((WAREHOUSE_PATH,"창고 전체 정리"),("services/demolition.html","실내철거 범위"),("items/pallet-wood.html","파렛트·목재"),("guide/business-invoice.html","사업장 견적")),
        ("정기적으로 쌓이는 기업 폐기물도 상담 가능한가요?", "일반 수거 대상 물품의 종류·발생량·장소·희망 주기를 알려 주세요. 수거 가능 품목 및 일정은 개별 확인하며, 특정 폐기물 처리나 정기 계약을 보장하는 안내는 아닙니다.")),
    "outdoor": ("창고·베란다·옥상에 오래 쌓아 둔 짐",
        "방치한 목재 선반·화분·생활용품과 포장재는 서로 다른 재질과 무게를 고려해 정리합니다. 창고가 가득 차 안쪽이 보이지 않으면 출입구부터 여러 각도로 찍고 큰 물품 위치를 알려 주세요. 대량 폐업 창고는 별도 방문견적을 상담하세요.",
        ("paju-unjeong-warehouse-closure-bulk-waste-clear","jongno-office-closure-warehouse-mixed-waste-pickup"),
        ((WAREHOUSE_PATH,"창고 폐업·전체 정리"),("items/plants.html","화분"),("items/pallet-wood.html","폐목재")),
        ("사진만으로 창고 전체 견적이 어렵다면?", "공간 깊은 곳의 짐까지 확인하기 어려울 때는 무료 사진 가견적 후 필요하면 방문 견적으로 물량과 작업 범위를 확인합니다.")),
    "stair-carry": ("사다리차를 설치할 수 없는 건물도 계단 반출 상담",
        "5층 빌라처럼 엘리베이터도 사다리차 설치 공간도 없는 건물에서는 가구를 분해하고 계단으로 안전하게 옮길 수 있는지 확인합니다. 계단 폭과 층수, 가장 좁게 꺾이는 공간, 물건 크기가 인원과 시간에 영향을 미칩니다. 사다리차 사용 여부는 현장 조건으로 결정합니다.",
        ("bucheon-villa-5f-no-elevator-whole-house-clear","mapo-seongsan-villa-2f-stair-desk-bookcase-drawers-pickup","gwangjin-gunja-2f-whole-house-clear-6-truckloads"),
        (("items/wardrobe.html","장롱 분해"),("items/sofa.html#massage-chair","안마의자"),("items/fridge.html","냉장고 반출")),
        ("엘리베이터 없는 5층도 무조건 방문수거할 수 있나요?", "모든 현장의 반출을 보장하지 않습니다. 물건·계단참·현관과 차량 접근 사진을 보내 주시면 분해·계단 반출이 가능한지, 필요한 인원과 일정을 확인합니다.")),
    "appliances": ("대형 냉장고·세탁기가 문이나 복도에 걸릴 때",
        "제품 용량과 모델, 냉장고 문짝이나 세탁기 설치 상태를 보여 주세요. 엘리베이터 문 및 내부 크기가 제품보다 작거나 세탁기가 좁은 공간에 놓이면 분리 가능 범위와 반출 동선을 먼저 확인합니다. 고객이 무리해서 분해할 필요는 없습니다.",
        ("building-corridor-side-by-side-fridge-disassembly","gangdong-amsa-fridge-washer-wardrobe-clear"),
        (("items/fridge.html","냉장고"),("items/washer.html","세탁기"),("services/stair-carry.html","계단 반출")),
        ("엘리베이터에 냉장고가 안 들어가면 추가 작업이 필요한가요?", "제품 구조와 문·복도 폭을 확인해 분리가 필요한지 안내합니다. 분해와 반출 조건에 따라 견적이 달라질 수 있습니다. 사진과 실제 조건이 다르면 작업 전 변경 내용을 안내합니다.")),
}

REGION_PLAN = {
    "eunpyeong": ("안마의자 한 대부터 생활가구까지", "신사동에서는 무거운 안마의자 한 대를 실내 분해했고, 갈현동에서는 매트리스·책상·유아용품을 한 번에 수거했습니다. 큰 물건의 모델과 크기, 집 안에서 출입구까지 통과할 공간을 보여 주세요.",
                 ("eunpyeong-sinsa-massage-chair-disassembly-pickup","eunpyeong-galhyeon-household-mattress-furniture"),
                 (("items/sofa.html#massage-chair","안마의자"),("items/mattress.html","매트리스"),("services/small.html","소량 방문수거"))),
    "gangdong": ("암사동 가전·가구를 한 번에 정리한 현장", "암사동에서 대형 냉장고, 좁은 화장실 안 통돌이 세탁기와 장롱·서랍장을 4명이 3시간 작업했습니다. 냉장고뿐 아니라 세탁실 문 폭과 함께 버릴 가구를 사진으로 보내 주세요.",
                 ("gangdong-amsa-fridge-washer-wardrobe-clear",),
                 (("items/fridge.html","냉장고"),("items/washer.html","세탁기"),("items/wardrobe.html","장롱"))),
    "seongbuk": ("장위동 행사 뒤 야간 방문과 실내 가구 정리", "장위동에서는 당일 요청으로 밤 9시에 화환 3개를 수거했습니다. 행사 종료 시간과 건물 출입 마감, 짐이 놓인 층을 알려 주세요. 희망 일정이 이미 예약되면 다른 날짜를 조율합니다.",
                ("night-event-wreath-same-day-pickup","seongbuk-anam-bed-frame"),
                (("items/wreath.html","화환"),("guide/night-pickup.html","야간 예약"),("items/bed-mattress.html","침대"))),
    "incheon": ("인천에서 큰 가전 반출 동선을 확인할 때", "부평구에서는 양문형 냉장고가 엘리베이터에 들어가지 않아 문짝과 부품을 분리해 수거했습니다. 승강기 문뿐 아니라 내부 깊이, 복도 회전 공간과 주차 조건을 함께 알려 주세요.",
                ("building-corridor-side-by-side-fridge-disassembly",),
                (("local/bupyeong.html","부평구 안내"),("items/fridge.html","냉장고"),("services/stair-carry.html","반출 조건"))),
    "paju": ("운정 창고 전체 정리와 대량 견적", "운정 폐업 창고에서는 사전 방문견적 후 오전 7시부터 6명이 약 8시간 작업했습니다. 창고 입구부터 내부 깊은 곳까지 보여 주고 폐가전·목재·포장재·생활짐을 구분해 주세요.",
             ("paju-unjeong-warehouse-closure-bulk-waste-clear",),
             ((WAREHOUSE_PATH,"창고 전체 정리"),("services/business.html","사업장 폐기물"),("price.html#one-ton-cost","차량 분량 비용"))),
    "goyang": ("화정1동 대형 안마의자 수거", "고양시 덕양구 화정1동 아파트 거실에서 대형 안마의자를 수거했습니다. 고양시에서 안마의자나 크고 무거운 가구를 맡기실 때 제품 사진과 현관·엘리베이터 크기를 함께 보여 주세요.",
               ("goyang-hwajeong-massage-chair",),
               (("items/sofa.html#massage-chair","안마의자"),("items/wardrobe.html","장롱"),("services/household.html","가정집 방문수거"))),
}

def gs_link(path, target, label):
    return f'<a href="{e(rel(path,target))}">{e(label)}</a>'

def gs_links(path, links):
    return " · ".join(gs_link(path, target, label) for target, label in links)

def gs_case_list(path, slugs):
    rows = []
    for slug in dict.fromkeys(slugs):
        d = CDT.DETAIL[slug]
        # Exact published title and summary only; no fabricated time, price or location.
        rows.append(f'<li>{gs_link(path, "cases/detail/" + slug + ".html", d["title"])}</li>')
    return '<ul class="checklist">' + "".join(rows) + '</ul>' if rows else ""

def gs_scenario_cards(path, slugs):
    """Existing case titles and square field-photo thumbnails, linked as one accessible card."""
    cards = []
    for slug in dict.fromkeys(slugs):
        d = CDT.DETAIL[slug]
        target = "cases/detail/" + slug + ".html"
        key = re.sub(r"[^a-z0-9]+", "-", target.replace(".html", "").lower()).strip("-")
        photo = revised_image(f"images/thumb/{key}.jpg")
        cards.append(f'<a class="gs-scenario-card" href="{e(rel(path,target))}">{img(path, photo, d["title"] + " 현장 사진", 1080, 1080)}<span>{e(d["title"])}</span></a>')
    return '<div class="gs-scenario-grid">' + "".join(cards) + '</div>' if cards else ""

GS_SCENARIO_CSS = """
#gs-scenarios .prose { max-width: none; gap: 0; }
#gs-scenarios .more-list { margin: 0; padding: 8px 0; border-bottom: 1px solid var(--line); min-width: 0; }
#gs-scenarios .more-list > summary { cursor: pointer; padding-block: 12px; min-height: 44px; }
#gs-scenarios .more-list > summary:focus-visible { outline: 2px solid var(--brand); outline-offset: 3px; }
#gs-scenarios .gs-scenario-grid { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: 12px; margin: 8px 0 12px; }
#gs-scenarios a.gs-scenario-card { display: flex; flex-direction: column; min-width: 0; overflow: hidden; border: 1px solid var(--line); border-radius: 10px; background: var(--surface); color: var(--ink); text-decoration: none; }
#gs-scenarios a.gs-scenario-card:hover { border-color: var(--brand); }
#gs-scenarios a.gs-scenario-card:focus-visible { outline: 2px solid var(--brand); outline-offset: 3px; }
#gs-scenarios .gs-scenario-card img { display: block; width: 100%; height: auto; aspect-ratio: 1; object-fit: contain; margin: 0; border-radius: 0; }
#gs-scenarios .gs-scenario-card span { display: block; padding: 10px 12px 12px; font-size: .92rem; font-weight: 600; line-height: 1.45; word-break: keep-all; overflow-wrap: anywhere; }
#gs-scenarios .more-list > p { margin: 8px 0; font-size: .88rem; }
@media(max-width: 760px) {
  #gs-scenarios .gs-scenario-grid { grid-template-columns: repeat(2,minmax(0,1fr)); gap: 9px; }
  #gs-scenarios .gs-scenario-card span { padding: 8px 8px 10px; font-size: .86rem; line-height: 1.4; }
}
@media(max-width: 300px) { #gs-scenarios .gs-scenario-grid { grid-template-columns: minmax(0,1fr); } }
"""

def gs_cta():
    return f'<div class="btn-row">{btn_kakao("사진으로 무료 견적", "정보 안내")}{btn_call(loc="정보 안내")}</div>'

def gs_add_faq(ld, pair):
    if not pair:
        return
    node = next((x for x in ld if x.get("@type") == "FAQPage"), None)
    if node is None:
        ld.append(faq_ld([pair]))
    elif pair[0] not in {q.get("name") for q in node["mainEntity"]}:
        node["mainEntity"] = list(node["mainEntity"]) + faq_ld([pair])["mainEntity"]

def gs_insert_summary(main, chunk):
    m = re.search(r'<p class="note"><strong>요약</strong>.*?</p>', main, re.S)
    if m:
        return main[:m.end()] + chunk + main[m.end():]
    marker = '<article class="prose">'
    if marker in main:
        return main.replace(marker, marker + chunk, 1)
    return chunk + main

def gs_price_table(path):
    rows = []
    for slug,label,anchor in [
        ("sofa","소파","#sofa-pickup"), ("sofa","안마의자","#massage-chair"), ("wardrobe","장롱·붙박이장","#wardrobe-built-in"),
        ("mattress","매트리스 한 장","#gs-quote-plan"), ("fridge","냉장고","#oversized-fridge"), ("fitness","운동기구","#gs-quote-plan")]:
        _, quantity, access, _, _ = QUOTE_PLAN[slug]
        if label == "안마의자":
            quantity = "모델·크기·무게, 등받이와 전동부 분리 여부"
            access = "현장 분해, 계단 폭과 회전 공간, 엘리베이터 규격"
        elif label == "소파":
            quantity = "좌석 수, 코너형·카우치·리클라이너 구성"
            access = "연결부 분리, 현관·복도·계단과 엘리베이터"
        cost = MASSAGE_CHAIR_MIN if label == "안마의자" else "기본 배차비 " + C.PRICE["base"] + " · 개별 견적"
        rows.append(f'<tr><th scope="row">{gs_link(path,"items/"+slug+".html"+anchor,label)}</th><td>{e(cost)}</td><td>{e(quantity)}. {e(access)}.</td></tr>')
    rows.append(f'<tr><th scope="row">{gs_link(path,"price.html#one-ton-cost","1톤 트럭 한 대 분량")}</th><td>{e(C.PRICE["ton1"])} (참고 기준)</td><td>차량 적재량·인원·분해·층수·반출 동선</td></tr>')
    return '<section id="gs-cost-comparison"><h2>품목별 비용 한눈에 비교</h2><p>실제 방문수거 비용은 아래 조건으로 달라집니다. 출동 기본 기준과 차량 분량 참고 비용은 품목별 확정 가격이 아닙니다.</p><div class="table-wrap"><table><thead><tr><th scope="col">품목</th><th scope="col">비용 안내</th><th scope="col">견적 확인 조건</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>' + gs_cta() + '</section>'

def gs_enhance_page(path, main, ld):
    """Only the listed content routes change; no alteration of home, old photos or interface."""
    slug = path.rsplit("/", 1)[-1].removesuffix(".html")
    if path.startswith("items/") and slug in QUOTE_PLAN:
        label, quantity, access, photos, slugs = QUOTE_PLAN[slug]
        cost = "기본 배차비 " + C.PRICE["base"] + "이며 " + label + "의 정액 비용은 아닙니다."
        if slug == "sofa":
            cost = "일반 소파는 기본 배차비 " + C.PRICE["base"] + " 기준으로 개별 견적, 안마의자는 방문수거·처리 " + MASSAGE_CHAIR_MIN + "입니다."
        if not slugs:
            slugs = tuple(d["slug"] for d in item_photo_matches(slug)[0][:2])
        faq = (f"{label} 사진 견적과 현장 조건이 달라지면 어떻게 하나요?",
               "사진과 같은 물량·현장 조건이면 안내한 견적대로 진행합니다. 사진에 없던 짐, 다른 층수나 승강기 조건, 추가 분해·반출 작업이 필요하면 작업 전에 달라지는 범위와 금액을 알려 드리고 동의받은 뒤 진행합니다.")
        block = f"""<section class="note" id="gs-quote-plan"><h2>{e(label)} 수거 비용과 사진 견적 체크</h2>
          <p><strong>{e(cost)}</strong> 수거하기로 한 물건의 운반비와 폐기물 처리비가 확정 견적에 포함됩니다.</p>
          <dl class="facts"><dt>규격·수량</dt><dd>{e(quantity)}</dd><dt>분해·반출</dt><dd>{e(access)}</dd>
          <dt>층수·엘리베이터</dt><dd>건물 층수, 계단 폭·회전 공간, 엘리베이터 유무와 차량 정차 위치를 확인합니다. 실내에서 분해·계단 반출이 가능한지 사진으로 상담하세요.</dd>
          <dt>보내실 사진</dt><dd>{e(photos)}. 동네(동까지), 희망 날짜·층수도 알려 주세요.</dd></dl>
          {faq_html([faq])}{('<p><strong>관련 현장 사진</strong></p>' + gs_case_list(path, slugs)) if slugs else ''}
          <p>{gs_links(path, [("price.html#gs-cost-comparison","품목별 비용 비교"),("services/stair-carry.html","계단 반출"),("estimate.html","무료견적·예약 절차")] + ([(CLINIC_PATH,"병원·의원 가구·가전 정리")] if slug == "office-furniture" else []))}</p>{gs_cta()}</section>"""
        main = gs_insert_summary(main,block); gs_add_faq(ld,faq)
    elif path == "price.html":
        main = main.replace('<h2 id="one-ton-cost">', gs_price_table(path) + '<h2 id="one-ton-cost">',1)
        block = f'<div class="note" id="gs-volume-comparison"><h3>같은 2대 분량도 작업 조건이 다릅니다</h3><p>압구정동 아파트 실내와 삼성동 주상복합 1층은 각각 1톤 트럭 2대 분량이었지만, 실제 작업 시간은 압구정동 5명 3시간, 삼성동 5명 약 1시간 40분이었습니다. 군자동 주택 전체 정리는 6대 분량을 5명이 이틀간 작업했습니다. 분량만으로 개별 결제액을 추정하지 않습니다.</p>{gs_case_list(path,("gangnam-apgujeong-apartment-before-moving-waste-2-truckloads","gangnam-samseong-contactless-moving-waste-2-truckloads","gwangjin-gunja-2f-whole-house-clear-6-truckloads"))}</div>'
        main = main.replace('<h2 id="quote-included">',block+'<h2 id="quote-included">',1)
    elif path.startswith("services/") and slug in SERVICE_PLAN:
        title,answer,slugs,links,faq = SERVICE_PLAN[slug]
        if slug in ("office", "business", "appliances", "store"):
            links = links + ((CLINIC_PATH, "병원·의원 폐업·이전 가구·가전 수거"),)
        block = f'<section class="note" id="gs-service-plan"><h2>{e(title)}</h2><p>{e(answer)}</p><p>기본 배차비 {e(C.PRICE["base"])}는 방문수거 기준이며, 대량 물량·분해·반출과 별도 철거 조건에 따라 개별 견적을 안내합니다. 합의한 수거 물품의 운반비와 폐기물 처리비가 포함됩니다.</p>{gs_case_list(path,slugs)}{faq_html([faq])}<p>{gs_links(path,links)}</p>{gs_cta()}</section>'
        main = gs_insert_summary(main,block); gs_add_faq(ld,faq)
    elif path.startswith("local/") and slug in REGION_PLAN:
        title,answer,slugs,links = REGION_PLAN[slug]
        block = f'<section class="note" id="gs-local-examples"><h2>{e(title)}</h2><p>{e(answer)}</p>{gs_case_list(path,slugs)}<p>{gs_links(path,links)}</p>{gs_cta()}</section>'
        main = gs_insert_summary(main,block)
    elif path == "cases/index.html":
        parts = []
        for key,title,target,slugs in SCENARIO_GROUPS:
            parts.append(f'<details id="gs-case-{key}" class="more-list"><summary>{e(title)}</summary>{gs_scenario_cards(path,slugs)}<p>{gs_link(path,target,"관련 수거·예약 안내")}</p></details>')
        main = '<section class="section" id="gs-scenarios"><div class="wrap"><div class="prose"><h2>내 상황과 비슷한 작업 사례 찾기</h2><p>반출 조건과 방문 일정, 정리 범위별로 실제 작업 전후 사진을 확인하세요. 당일·야간은 예약 가능 여부에 따라 안내합니다.</p>' + "".join(parts) + '</div></div></section>' + main
    elif path.startswith("cases/detail/"):
        groups = [(f"cases/index.html#gs-case-{key}", title) for key,title,_,slugs in SCENARIO_GROUPS if slug in slugs]
        if groups:
            block = '<p id="gs-scenario-links"><strong>비슷한 현장 더 보기:</strong> ' + gs_links(path,groups) + '</p>'
            if slug in WAREHOUSE_CASES: block += '<p>' + gs_link(path,WAREHOUSE_PATH,"창고 폐업·전체 정리와 비용 기준") + '</p>'
            main = main.replace('<h2>관련 서비스·품목·지역</h2>', '<h2>관련 서비스·품목·지역</h2>'+block, 1)
    elif path == "services/index.html":
        main += '<section class="section"><div class="wrap"><h2>창고·사업장 전체 정리</h2>' + link_cards(path,[(WAREHOUSE_PATH,"창고 폐업·대량 폐기물 방문수거","운정·종로 창고 작업 사례와 비용 및 준비사항"),(CLINIC_PATH,"병원·의원 폐업 가구·가전 수거","피부과·정형외과·치과·한의원·내과 폐업, 이전, 일반 집기 정리")]) + '</div></section>'
    elif path == "items/index.html":
        main += '<section class="section"><div class="wrap prose">' + gs_price_table(path) + '</div></section>'
    elif path == "local/index.html":
        main += '<section class="section"><div class="wrap prose"><h2>지역별 작업 사례와 견적</h2><p>서울 25개 자치구별 안내와 경기·인천의 방문 가능 지역은 기존 지역 목록에서 확인하세요. 지역의 실제 현장 사진은 각 지역별 페이지에서 확인할 수 있습니다.</p><p>' + gs_links(path, [(f"local/{slug}.html#gs-local-examples",CL.REGION[slug]["name"]) for slug in REGION_PLAN]) + '</p></div></section>'
    if any(t in main for t in ('id="gs-quote-plan"', 'id="gs-service-plan"', 'id="gs-local-examples"')) or path in (WAREHOUSE_PATH, CLINIC_PATH):
        for node in ld:
            if node.get("@type") == "Service":
                node.setdefault("availableChannel", {"@type":"ServiceChannel","serviceUrl":B["kakao_chat"],"servicePhone":{"@type":"ContactPoint","telephone":B["phone_intl"],"contactType":"customer service"}})
    return main,ld

def build_warehouse_clearout():
    path = WAREHOUSE_PATH
    title = "창고 폐업·대량 폐기물 방문수거"
    desc = "서울·경기·인천 창고 폐업·이전 전 폐가구·폐가전·폐목재·포장재·생활짐 정리. 운정·종로 실제 현장과 견적 조건, 사진 무료 상담."
    cases = [CDT.DETAIL[slug] for slug in WAREHOUSE_CASES]
    faqs = [
      ("창고 안의 가구·가전·생활짐을 한 번에 수거할 수 있나요?", "목재 선반과 가구, 폐가전, 포장재와 생활용품 등 수거 대상 물품을 함께 상담합니다. 재질, 설치 상태와 수거 가능 여부를 확인하며 별도 처리 기준이 필요한 물질은 먼저 알려 주세요."),
      ("창고가 가득 차 있어 사진으로 견적을 알기 어렵다면?", "출입구부터 내부까지 여러 각도의 사진과 큰 물품·재질을 보내 주세요. 물량 확인이 어려우면 무료 방문 견적으로 수거 대상과 반출 방법을 확인합니다."),
      ("창고 폐기물 수거 비용은 어떻게 정하나요?", f"기본 배차비 {C.PRICE['base']}, 1톤 트럭 한 대 분량 {C.PRICE['ton1']}는 참고 기준입니다. 물량·차량 대수·작업 인원·재질·상차 및 반출 조건에 따라 현장 확인 후 실견적을 확정합니다."),
      ("사무실도 함께 폐업하면 집기와 창고 짐을 같이 정리할 수 있나요?", "사무실 책상·의자·캐비닛과 창고의 폐가구·박스·재질별 짐을 각각 사진으로 보내 주세요. 남길 물품, 반납할 임대품과 별도 철거 대상은 구분해 범위를 협의합니다."),
      ("당일이나 이른 아침에도 방문할 수 있나요?", "상담은 24시간이며 작업은 100% 예약제입니다. 희망 방문 시간과 건물 출입·차량 진입 조건을 보내 주세요. 예약이 이미 차 있으면 다른 일정으로 조율합니다."),
    ]
    main = f"""<section class="section"><div class="wrap split"><article class="prose">
    <p class="note"><strong>요약</strong> {e(desc)} 창고 전체에 쌓인 물건은 방문 전 사진과 현장 조건을 바탕으로 수거 범위 및 일정을 정합니다.</p>{gs_cta()}
    <h2>폐업·이전·장기 보관 창고에서 맡길 수 있는 물건</h2><ul class="checklist"><li>목재 선반·폐가구, 철제 프레임·플라스틱 깔판</li><li>선풍기·분리된 폐가전, 의류·이불·생활용품</li><li>상자·비닐·포장재와 여러 재질의 잔짐</li></ul>
    <p>수거 가능 품목과 재질을 먼저 확인합니다. 내용물을 모르는 통·마대, 유해물질, 의료폐기물 등 별도 처리 기준이 있는 품목은 일반 폐기물에 섞지 말고 별도로 알려 주세요. 고정 시설 해체나 원상복구는 수거와 구분해 협의합니다.</p>
    <h2>창고 수거 견적 조건</h2><p>기본 배차비 {e(C.PRICE["base"])} · 1톤 트럭 한 대 분량 {e(C.PRICE["ton1"])}는 참고 기준입니다. 수거 물량, 재질과 길이, 차량 대수, 필요한 인원, 분해·반출 동선, 층수·엘리베이터, 상차 공간에 따라 견적을 안내합니다. 확정한 물품의 운반비와 폐기물 처리비가 포함됩니다. 사진과 다른 조건이면 작업 전에 달라지는 범위와 금액을 안내하고 동의를 받습니다.</p>
    <h2>예약부터 작업까지</h2><ol class="plain-steps"><li>창고 입구와 내부를 여러 각도로 촬영하고 큰 물건과 보관할 물품을 구분합니다.</li><li>무료 사진 가견적을 받습니다. 물량 확인이 어려우면 방문 무료 견적을 상담합니다.</li><li>차량 정차 위치, 출입 가능 시간, 퇴거일과 작업 범위를 확인해 예약합니다.</li><li>확정한 수거 대상 물품을 반출하고 전후 사진을 확인합니다.</li></ol>
    <h2>실제 창고 폐업 현장 비교</h2><p>파주 운정은 폐업 창고 전체 물량을 사전 방문견적으로 확인한 뒤 6명이 오전 7시부터 약 8시간 작업했습니다. 종로구 사무실 폐업 창고에서는 폐목재·철제 프레임·상자와 잔짐을 2명이 1시간 30분에 수거했습니다. 동일한 소요 시간이나 비용을 보장하지 않습니다.</p>
    {gs_case_list(path,WAREHOUSE_CASES)}
    <h2>사진 무료견적을 위해 준비해 주세요</h2><ul class="checklist"><li>창고 전체와 출입구·적재된 짐의 깊이, 큰 가구와 자재 사진</li><li>동네(동까지), 층수, 화물 엘리베이터 또는 계단, 주차·상차 가능 위치</li><li>희망 날짜, 열쇠·관리실 출입 및 남겨야 할 물건</li></ul>{gs_cta()}
    <h2>자주 묻는 질문</h2>{faq_html(faqs,open_first=True)}
    <h2>함께 확인할 안내</h2><p>{gs_links(path,[("services/business.html","사업장·공사 잔재"),("services/office.html","사무실 폐업"),("services/outdoor.html","옥상·베란다·창고"),("items/pallet-wood.html","파렛트·폐목재"),("local/paju.html","파주 방문수거"),("price.html","비용 안내"),("estimate.html","견적·예약"),("cases/index.html#gs-case-warehouse","창고 작업 사례")])}</p>
    </article><aside class="aside">{cta_card()}</aside></div></section>
    <section class="section band"><div class="wrap"><h2>창고 작업 전후 사진</h2><div class="cases">{"".join(detail_card(path,d) for d in cases)}</div></div></section>"""
    page(path,title,desc,main,head(title,"창고 전체 물량과 상차 조건을 확인해 예약 · 사진 무료견적"),
         crumbs=[("services/index.html","서비스"),("services/business.html","사업장 폐기물"),(path,title)],
         ld=[{"@type":"Service","name":title,"description":desc,"serviceType":"창고 폐업·대량 폐기물 방문수거"},faq_ld(faqs)],
         og_photo=detail_pair(cases[0]),og_sub="운정·종로 실제 창고 정리 사례",images=[x["src"] for d in cases for x in DETAIL_PHOTOS[d["slug"]]],lead_thumb=False)


def clinic_faqs():
    return [
      ("피부과 폐업 폐기물 중 가구와 가전도 수거 상담이 가능한가요?", "네. 대기실 소파·의자, 상담실 책상·수납장, 직원 휴게실의 일반 냉장고·전자레인지 등 오염되지 않은 일반 집기의 사진과 수량을 보내 주시면 수거 범위를 확인합니다. 시술 장비나 의료폐기물은 별도 대상입니다."),
      ("정형외과 폐업 시 접수대나 대기실 의자를 한꺼번에 정리할 수 있나요?", "일반 가구의 고정 여부와 수량, 통로를 확인해 견적을 안내합니다. 고정 시설 철거는 별도 상담이며 치료기기·의료용 침대 등은 일반 집기 수거로 안내하지 않습니다."),
      ("치과·한의원·내과에서 쓰던 일반 가구와 가전도 정리할 수 있나요?", "네. 접수·대기실 의자와 소파, 상담실 책상·수납장, 직원 공간의 일반 생활가전 등 오염되지 않은 집기 사진을 보내 주세요. 의료용 장비, 약품 및 의료폐기물은 이 수거 안내에 포함되지 않습니다."),
      ("폐업하지 않고 병원에서 쓰던 냉장고와 소파만 버릴 수도 있나요?", "네. 폐업뿐 아니라 이전, 리뉴얼, 노후 가구·가전 교체 등 소량 수거도 상담할 수 있습니다. 일반 사용 제품인지, 임대품인지와 상태를 확인합니다. 기본 배차비는 10만원부터입니다."),
      ("병원 의료폐기물도 함께 수거해 주시나요?", "아니요. 강산자원의 이 안내는 오염되지 않은 일반 가구·가전 등 수거 가능 품목에 한합니다. 주사침·혈액이나 체액에 오염된 물품·의료폐기물·약품·의료용 냉장고와 특수 의료장비 등은 일반 짐에 섞지 말고 적절한 별도 처리 방법을 확인해 주세요."),
      ("병원 폐업 가구·가전 수거 비용은 얼마인가요?", f"기본 배차비는 {C.PRICE['base']}이며 1톤 트럭 한 대 분량 {C.PRICE['ton1']}는 참고 기준입니다. 수량·크기·분해·층수·엘리베이터·차량 접근 조건에 따라 견적이 달라집니다. 확정한 일반 물품의 운반비와 처리비를 포함해 안내합니다."),
      ("병원 영업 종료 후나 휴진일에 수거할 수 있나요?", "상담은 24시간이며 작업은 100% 예약제입니다. 진료 종료 후 야간이나 휴진일·주말·공휴일도 일정과 건물 출입·배차 조건이 맞으면 예약할 수 있습니다. 당일은 예약 여유 여부에 따라 조율합니다."),
      ("진료기록이 있는 서류나 컴퓨터도 수거 대상인가요?", "환자정보가 있는 서류·저장장치 및 임대 물품은 먼저 분리해 안전하게 처리해 주세요. 정보 삭제나 의료기록 폐기는 이 서비스의 범위가 아닙니다. 사진에 환자 이름이나 진료기록이 나오지 않도록 유의해 주세요."),
    ]


def build_clinic_clearout():
    path = CLINIC_PATH
    title = "병원 폐업 가구·가전 폐기물 수거"
    desc = "서울·경기·인천 피부과·정형외과·치과·한의원·내과 폐업·이전·교체 시 일반 가구·가전 방문수거. 의료폐기물·의료장비 제외."
    faqs = clinic_faqs()
    case_slugs = ("yeouido-office-closure-same-day-desk-chair-fridge", "gangnam-station-office-conference-table-removal")
    main = f"""<section class="section" id="gs-clinic"><div class="wrap split"><article class="prose">
    <div class="note"><h2>병원에서 버리기 힘든 일반 가구와 가전</h2>
      <p>피부과·정형외과·치과·한의원·내과 등 병원과 의원에서 폐업·이전 또는 내부 리뉴얼로 일반 가구와 가전 폐기물 수거를 문의하실 수 있습니다. <strong>의료폐기물이 아닌, 오염되지 않은 수거 가능 일반 집기에 한합니다.</strong></p>
      <ul class="checklist"><li>대기실 소파·대기 의자·테이블</li><li>접수·상담실 책상, 의자, 이동식 수납장·캐비닛</li><li>직원 휴게실의 일반 냉장고·전자레인지·생활가전</li><li>오염되지 않은 일반 사무용 집기 및 포장재</li></ul>{gs_cta()}</div>
    <p>{gs_links(path,[(CLINIC_PATH+"#dermatology","피부과 폐업 폐기물"),(CLINIC_PATH+"#orthopedic","정형외과 폐업 폐기물"),(CLINIC_PATH+"#dental","치과 폐업 폐기물"),(CLINIC_PATH+"#korean-medicine","한의원 폐업 폐기물"),(CLINIC_PATH+"#internal-medicine","내과 폐업 폐기물"),(CLINIC_PATH+"#clinic-replacement","병원 가구·가전 교체"),(CLINIC_PATH+"#clinic-scope","수거 가능 범위"),(CLINIC_PATH+"#clinic-quote","비용·예약")])}</p>
    <h2 id="dermatology">피부과 폐업 폐기물 수거</h2>
    <p>폐업이나 인테리어 변경으로 대기실·상담실·직원 공간을 비울 때는 소파, 안내 테이블, 사무용 책상, 수납장, 일반 생활가전을 공간별로 구분해 주세요. 시술실 집기는 의료용 여부와 오염 여부를 먼저 확인해야 하며 레이저·시술 장비 등 의료기기는 일반 가구 수거 대상이 아닙니다.</p>
    <h2 id="orthopedic">정형외과 폐업 폐기물 수거</h2>
    <p>접수·대기 공간의 대형 소파와 의자, 일반 책상·캐비닛, 직원 휴게 공간의 가전을 정리할 때 수량과 고정 여부를 알려 주세요. 대형 일반 가구는 출입문과 엘리베이터 크기에 따라 분해·반출을 상담합니다. 치료기기, 의료용 침대 등은 별도 전문 처리 범위를 확인해 주세요.</p>
    <h2 id="dental">치과 폐업 폐기물 수거</h2>
    <p>치과 대기실 소파·의자, 상담 공간의 책상·수납장, 직원 공간의 일반 냉장고와 생활가전 등 이동식 일반 집기를 정리할 때 사진을 보내 주세요. 치과 유닛체어, 엑스레이 장비, 진료용 기구와 오염된 물품은 일반 가구와 구분하고 별도 처리 방법을 확인해 주세요.</p>
    <h2 id="korean-medicine">한의원 폐업 폐기물 수거</h2>
    <p>한의원 이전이나 내부 리뉴얼 시 대기 의자, 상담실 일반 책상, 이동식 수납장과 직원 휴게실 가전을 정리할 수 있습니다. 침, 약품·한약재 및 의료용 치료 장비는 일반 집기로 안내하지 않습니다. 고정 선반은 해체 조건을 별도로 협의합니다.</p>
    <h2 id="internal-medicine">내과 폐업 폐기물 수거</h2>
    <p>내과 대기실 의자와 소파, 접수·사무 공간의 일반 캐비닛과 책상, 직원용 전자레인지·냉장고 등을 교체하거나 정리할 때 수거 가능 여부를 상담합니다. 검체 보관 냉장고, 주사침·검사 장비와 의료폐기물은 일반 생활가전과 별도로 구분해 주세요.</p>
    <h2 id="clinic-replacement">병원 폐업이 아니어도 가구·가전 교체 수거 상담</h2>
    <ul class="checklist"><li>의원 이전 또는 확장으로 더 이상 사용하지 않는 가구 정리</li><li>대기실·접수 공간 리뉴얼 전에 기존 가구 수거</li><li>휴게실 냉장고, 전자레인지, 일반 생활가전 교체</li><li>업무 공간 정리로 남은 책상·의자·수납장 수거</li></ul>
    <h2 id="clinic-scope">일반 집기와 의료폐기물은 구분해 주세요</h2>
    <div class="table-wrap"><table><thead><tr><th scope="col">구분</th><th scope="col">품목·조건</th></tr></thead><tbody>
      <tr><th scope="row">수거 상담 대상</th><td>오염되지 않은 일반 가구, 대기실·상담실 집기, 생활용 가전과 일반 포장재. 수량·재질·설치 상태 확인 후 안내합니다.</td></tr>
      <tr><th scope="row">별도 처리 대상</th><td>주사침, 혈액·체액에 오염된 물품, 의료폐기물, 약품, 검체, 의료용 냉장고, 치료·시술·검사 등 특수 의료장비.</td></tr>
      <tr><th scope="row">사전에 분리할 것</th><td>환자정보가 담긴 진료기록과 저장 장치, 임대·렌탈 장비, 의료용 여부가 불분명한 물품, 고정 시설. 관련 별도 처리 및 계약 범위를 먼저 확인해 주세요.</td></tr>
    </tbody></table></div>
    <p>강산자원은 이 페이지에서 의료폐기물 자체의 처리나 의료기기 폐기를 안내하지 않습니다. <a href="https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1031022121" target="_blank" rel="noopener">폐기물관리법상 의료폐기물의 구분</a>을 확인하고 별도 대상은 적절한 처리 방법을 알아보세요.</p>
    <h2 id="clinic-quote">병원 가구·가전 수거 비용과 예약</h2>
    <p><strong>기본 배차비 {e(C.PRICE['base'])}</strong> · 1톤 트럭 한 대 분량 {e(C.PRICE['ton1'])}는 참고 기준입니다. 개별 품목의 고정 단가가 아닙니다.</p>
    <dl class="facts"><dt>수량·크기</dt><dd>공간별 물품 수량, 큰 가구와 가전의 크기, 여러 층에 있는지 여부</dd>
    <dt>분해·반출</dt><dd>고정 여부, 엘리베이터 크기, 계단 폭과 건물의 출입 가능 시간</dd>
    <dt>비용 범위</dt><dd>합의한 일반 물품의 운반비와 폐기물 처리비 포함. 추가 물량·다른 현장 조건 등 비용이 달라지는 사항은 작업 전 협의합니다.</dd>
    <dt>예약</dt><dd>상담 24시간, 100% 예약제. 진료 종료 후·휴진일·주말·야간은 예약 및 현장 조건 확인.</dd></dl>
    <h2>사진으로 견적받기</h2><ol class="plain-steps"><li>수거할 일반 물품의 전체 사진과 각 대형 물품의 사진을 준비합니다. 환자 개인정보는 사진에서 제외해 주세요.</li><li>동네(동까지), 층수, 엘리베이터 유무, 희망 일정과 차량 상차 위치를 알려 주세요.</li><li>수거 가능한 물품과 작업 범위를 확인하고 무료 견적을 받습니다. 필요하면 방문 견적을 상담합니다.</li><li>건물의 반출 가능 시간을 확인해 예약한 날짜에 작업합니다.</li></ol>
    {gs_cta()}
    <h2>일반 가구·가전 반출 관련 실제 작업 사례</h2>
    <p>병원 현장 사진이 아니라, 일반 책상·의자·냉장고 및 대형 가구 수거 방식과 반출 조건을 참고할 수 있는 실제 사무실 작업 사례입니다.</p>
    {gs_case_list(path,case_slugs)}
    <h2 id="clinic-faq">병원·의원 수거 자주 묻는 질문</h2>{faq_html(faqs,open_first=True)}
    <h2>관련 수거 안내</h2>{link_cards(path,[("services/office.html","사무실 집기 수거","일반 업무 공간과 책상·의자"),("services/appliances.html","폐가전 방문수거","일반 냉장고·생활가전"),("items/office-furniture.html","책상·의자·캐비닛 비용","품목별 수량·반출 조건"),("items/sofa.html","소파 방문수거","대기실 소파의 크기와 반출 동선"),("price.html","수거 비용 안내","기본 배차비와 차량 분량별 안내"),("guide/business-invoice.html","사업장 비용 증빙","세금계산서 발행 상담"),("local/index.html","서울·경기·인천 지역별 안내","지역별 방문수거 사례")])}
    </article><aside class="aside">{cta_card()}</aside></div></section>"""
    page(path,title,desc,main,head(title,"피부과·정형외과·치과·한의원·내과 이전, 폐업, 일반 가구·가전 교체 · 사진 무료견적"),
         crumbs=[("services/index.html","서비스"),("services/office.html","사무실 집기 수거"),(path,title)],
         ld=[{"@type":"Service","name":title,"description":desc,"serviceType":"병원·의원 일반 가구와 생활가전 방문수거"},faq_ld(faqs)],
         head_title="병원 폐기물 수거·피부과·정형외과 폐업 가구·가전",
         og_photo=os.path.join(DIST,"images","char","gangsani-desk.png"),og_sub="병원 일반 집기·가전 수거 상담",lead_thumb=False)



def page(path, title, desc, main, head_html="", crumbs=None, ld=None, head_title=None,
         og_photo=None, og_sub=None, indexable=True, canonical=None, images=None, lead_thumb=True):
    full_title = PS.meta_title(path, title, head_title)
    desc = PS.meta_description(path, title, desc, fit) if indexable else fit(PS.PAGE_DESC.get(path) or desc, 80)
    canonical_url = canonical or url(path)
    # 기존 noindex/외부 canonical 정책은 유지. OG와 canonical은 같은 대표 URL을 가리킨다.
    if indexable and canonical_url != url(path):
        raise ValueError(f"Indexable page with non-self canonical: {path}")
    og_key = "home" if path == "index.html" else re.sub(r"[^a-z0-9]+", "-", path.replace(".html", "").lower()).strip("-")
    if not og_photo and path != "index.html" and CASES and lead_thumb:  # 대표 사진이 없는 페이지는 페이지마다 다른 실제 전후 사진을 쓴다
        pool = bright_cases()
        og_photo = case_photo(pool[int(hashlib.md5(path.encode()).hexdigest(), 16) % len(pool)]["id"], "after")
    og_rel = make_og(og_key, title if path != "index.html" else "버리기 힘든 짐,\n한 번에 비워드립니다",
                     og_sub or desc[:70], og_photo or DEFAULT_PHOTO)
    # Both public preview URLs use the same square artwork; preserve the prior body layout and
    # only insert a before/after figure on pages where one was already intended.
    thumb_rel = make_thumb(og_key, title if path != "index.html" else "버리기 힘든 짐, 한 번에", og_photo or DEFAULT_PHOTO)
    old_lead_eligible = (path.startswith(("services/", "items/", "cases/", "guide/", "column/", "local/"))
                         and not path.endswith("index.html") and (lead_thumb or not path.startswith("column/")))
    pair, _ = resolve_thumbnail_photo(og_photo or DEFAULT_PHOTO)
    if lead_thumb and old_lead_eligible and pair and '<article class="prose">' in main and path != "index.html" and "pair-gallery" not in main:
        fig = (f'<figure class="lead-thumb"><img src="{rel(path, thumb_rel)}" alt="{e(title)} 작업 전후 사진 - 강산자원" width="1080" height="1080" decoding="async">'
               f'<figcaption>{e(title)} 실제 작업 전과 후</figcaption></figure>')
        main = main.replace('<article class="prose">', '<article class="prose">' + fig, 1)
    if path in PLACE_CARDS:
        main += place_card_section(path)
        images = list(images or []) + [revised_image(f"images/place-cards/{c[0]}.webp") for c in PLACE_CARDS[path][1]]
    if path in SI.BLOCKS:
        focus_title, focus_answer, focus_links = SI.BLOCKS[path]
        focus_html = "".join(f'<li><a href="{rel(path, dest)}">{e(label)}</a></li>' for dest, label in focus_links)
        main = (f'<section class="wrap inquiry-strip" aria-labelledby="search-intent-answer"><div class="note">'
                f'<h2 id="search-intent-answer">{e(focus_title)}</h2><p>{e(focus_answer)}</p>'
                f'<ul class="checklist">{focus_html}</ul></div></section>') + main
    if path in PI.CONTEXT:
        context_title, context_answer, context_links = PI.CONTEXT[path]
        main += priority_context(path, context_title, context_answer, context_links)
    ld = [dict(item) for item in (ld or [])]
    if indexable:
        main, ld = gs_enhance_page(path, main, ld)
    business = business_ld()
    for item in ld:
        kind = item.get("@type")
        if kind in ("FAQPage", "Article", "Service"):
            item.setdefault("@id", url(path) + "#" + {"FAQPage": "faq", "Article": "article", "Service": "service"}[kind])
            if kind == "Service":
                item.setdefault("url", url(path))
                item.setdefault("provider", {"@id": url("index.html") + "#business"})
                item.setdefault("areaServed", business["areaServed"])
                item["offers"] = {
                    "@type": "Offer",
                    "description": "현장 사진을 보고 무료 견적 안내. 수거 기본 배차비 10만원부터, 1톤 트럭 한 대 분량 기준 30~40만원 정도. 개별 작업의 고정 총액은 아니며 철거 등 작업 조건에 따라 현장 확인 후 확정합니다.",
                    "priceCurrency": "KRW",
                    "priceSpecification": {"@type": "PriceSpecification", "minPrice": 100000, "priceCurrency": "KRW", "description": "수거 기본 배차비 최소 기준"},
                }
            if kind == "FAQPage":
                item.setdefault("url", url(path))
                item.setdefault("inLanguage", "ko-KR")
                item.setdefault("isPartOf", {"@id": url(path)})
    # Article dateModified is added after the content hash. Actual editorial dates are
    # kept in the hash; no global replacement of today's date in real content.
    mod = lastmod_for(path, full_title, desc, main, head_html, canonical_url, str(indexable),
                      og_rel, thumb_rel,
                      json.dumps([business, *ld], ensure_ascii=False, sort_keys=True))
    for item in ld:
        if item.get("@type") == "Article":
            item["dateModified"] = mod
    PAGES.append((path, title, desc, [og_rel] + ([thumb_rel] if thumb_rel else []) + (images or []), indexable))
    crumbs = crumbs or []
    graph = [business, website_ld(), {
        "@type": "WebPage", "@id": url(path), "url": url(path), "name": full_title,
        "description": desc, "inLanguage": "ko-KR", "dateModified": mod,
        "primaryImageOfPage": {"@type": "ImageObject", "url": url(thumb_rel), "width": SEARCH_THUMB_SIZE, "height": SEARCH_THUMB_SIZE},
        "image": [url(og_rel)] + ([url(thumb_rel)] if thumb_rel else []),
        "isPartOf": {"@id": url("index.html") + "#website"},
        "about": {"@id": url("index.html") + "#business"},
    }]
    faq = next((item for item in ld if item.get("@type") == "FAQPage"), None)
    if faq:
        graph[2]["mainEntity"] = {"@id": faq["@id"]}
    if crumbs:
        graph.append(crumbs_ld([("index.html", "홈")] + crumbs))
    graph += ld
    cg, ct = content_group(path)
    ld_json = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    r = lambda p: rel(path, p)
    top = path.split("/")[0] if "/" in path else path

    nav_items = []
    for gname, glink, links, compact in menu_groups():
        cur = ' aria-current="page"' if (glink.split("/")[0] == top or any(l.split("#")[0] == path for l, _, _ in links)) else ""
        if links:
            panel = "".join(f'<a href="{r(l)}"><b>{e(n)}</b>' + (f'<span>{e(s)}</span>' if s else "") + "</a>" for l, n, s in links)
            nav_items.append(f'<li class="has-mega"><a href="{r(glink)}"{cur}>{e(gname)}</a><div class="mega"><div class="mega-inner"><p class="mega-title">{e(gname)}</p><div class="mega-grid{" compact" if compact else ""}">{panel}</div></div></div></li>')
        else:
            nav_items.append(f'<li><a href="{r(glink)}"{cur}>{e(gname)}</a></li>')
    mob = [f'<a href="{r("index.html")}">홈</a>']
    for gname, glink, links, _ in menu_groups():
        if links:
            mob.append(f'<details><summary>{e(gname)}</summary><div>' + "".join(f'<a href="{r(l)}">{e(n)}</a>' for l, n, _ in links) + "</div></details>")
        else:
            mob.append(f'<a href="{r(glink)}">{e(gname)}</a>')

    crumb_html = ""
    if crumbs:
        items = [f'<li><a href="{r("index.html")}">홈</a></li>'] + [
            (f'<li><a href="{r(p)}">{e(n)}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{e(n)}</li>')
            for i, (p, n) in enumerate(crumbs)]
        crumb_html = f'<nav aria-label="현재 위치"><ol class="crumbs">{"".join(items)}</ol></nav>'
    pc = page_char(path)
    ph_char = (f'<div class="ph-char" aria-hidden="true"><span class="ph-say">{e(pc[1])}</span>{char_img(path, pc[0], lazy=False)}</div>' if pc else "")
    page_head = (f'<div class="page-head{" has-char" if pc else ""}"><div class="wrap">{crumb_html}{head_html}{ph_char}</div></div>' if head_html else "")
    svc_links = "".join(f'<li><a href="{r("services/" + s["slug"] + ".html")}">{e(s["name"])}</a></li>' for s in SERVICES)
    robots = "index,follow,max-image-preview:large" if indexable else "noindex,follow"
    doc = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(full_title)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{e(canonical_url)}">
<meta property="og:type" content="{'article' if any(item.get('@type') == 'Article' for item in ld) else 'website'}">
<meta property="og:site_name" content="강산자원">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical_url)}">
<meta property="og:image" content="{url(og_rel)}">
<meta property="og:image:width" content="{SEARCH_THUMB_SIZE}">
<meta property="og:image:height" content="{SEARCH_THUMB_SIZE}">
<meta property="og:image:alt" content="{e(title)} {("관련 현장 사진" if not (isinstance(og_photo, str) and og_photo.endswith("/logo.png")) else "업체 안내")} - 강산자원">
{f'<meta property="og:image" content="{url(thumb_rel)}"><meta property="og:image:width" content="{SEARCH_THUMB_SIZE}"><meta property="og:image:height" content="{SEARCH_THUMB_SIZE}">' if thumb_rel else ''}
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{e(full_title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{url(og_rel)}">
<meta name="thumbnail" content="{url(thumb_rel)}">
<meta name="theme-color" content="#1c5a3e">
<meta name="format-detection" content="telephone=no">
<!-- 네이버 서치어드바이저 / 구글 서치콘솔 소유확인 코드를 받으면 content.py 의 VERIFY 값에 넣으세요 -->
{''.join(f'<meta name="{k}" content="{v}">' for k, v in getattr(C, 'VERIFY', {}).items() if v)}
<link rel="icon" href="{r("favicon.ico")}" sizes="48x48">
<link rel="icon" href="{r("favicon-32.png")}" type="image/png" sizes="32x32">
<link rel="icon" href="{r("icon-192.png")}" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{r("apple-touch-icon.png")}">
<link rel="alternate" type="text/plain" title="LLM summary" href="{r("llms.txt")}">
<link rel="alternate" type="application/rss+xml" title="강산자원" href="{r("rss.xml")}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=IBM+Plex+Sans+KR:wght@400;600;700&display=swap">
<link rel="stylesheet" href="{r("assets/site.css")}">
{("<style>" + HOME_PICKUP_CSS + HOME_REVIEW_CSS + HOME_BRAND_CSS + "</style>") if path == "index.html" else ""}
{("<style>" + GS_SCENARIO_CSS + "</style>") if path == "cases/index.html" else ""}
<script type="application/ld+json">{ld_json}</script>
{analytics_html()}
</head>
<body data-group="{cg}" data-topic="{e(ct)}">
<a class="skip" href="#main">본문 바로가기</a>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="{r("index.html")}" aria-label="강산자원 홈"><b>강산자원</b><span>수거·철거 30년</span></a>
    <nav class="nav" aria-label="주 메뉴"><ul>{"".join(nav_items)}</ul></nav>
    <div class="header-call">{btn_call(loc="상단")}</div>
    <details class="menu"><summary>메뉴</summary><nav class="menu-panel" aria-label="모바일 메뉴">{"".join(mob)}</nav></details>
  </div>
</header>
<main id="main">
{page_head}{main}
<section class="closing" aria-labelledby="closing-title">
  <div class="wrap">
    <div>
      <h2 id="closing-title">사진 몇 장이면 견적이 나옵니다</h2>
      <p>버릴 물건과 현장 사진을 카카오톡으로 보내주세요. 상담은 24시간 받고 견적은 무료입니다. 작업은 예약한 날짜에 진행합니다.</p>
      <p class="ai-line">{e(AI_SHORT)} <a href="{r("estimate.html")}#ai-agent">AI 비서 문의 안내</a></p>
    </div>
    <div class="btn-row">{btn_kakao(loc="하단")}{btn_call(loc="하단")}</div>
    <div class="char-closing"><span class="cc-say">사진만 보내 주세요!</span>{char_img(path, "thumb")}</div>
  </div>
</section>
</main>
<footer class="site-footer">
  <div class="wrap">
    <div>
      <h2>강산자원</h2>
      <p>30년 경력 폐기물 수거·실내철거 전문<br>대표전화 <span class="tel">{B["phone"]}</span><br>상담 24시간·연중무휴 · 작업은 100% 예약제</p>
    </div>
    <div>
      <h2>서비스</h2>
      <ul>{svc_links}</ul>
    </div>
    <div>
      <h2>안내</h2>
      <ul>
        <li><a href="{r("items/index.html")}">품목별 안내</a></li>
        <li><a href="{r("cases/index.html")}">작업사례 (전후 사진)</a></li>
        <li><a href="{r("videos.html")}">작업 영상</a></li>
        <li><a href="{r("estimate.html")}">무료견적·작업 절차</a></li>
        <li><a href="{r("price.html")}">폐기물 수거 비용</a></li>
        <li><a href="{r("guide/index.html")}">폐기물 배출 가이드</a></li>
        <li><a href="{r("faq.html")}">자주 묻는 질문</a></li>
        <li><a href="{r("reviews.html")}">고객 후기</a></li>
        <li><a href="{r("areas/index.html")}">출동지역</a></li>
        <li><a href="{r("contact.html")}">연락처·오시는 길</a></li>
        <li><a href="{r("privacy.html")}">개인정보처리방침(안내)</a></li>
        {f'<li><a href="{r("contact.html")}#visit-measurement">방문 통계 안내</a></li>' if C.ANALYTICS.get("ga4") else ''}
      </ul>
    </div>
    <div>
      <h2>채널</h2>
      <ul>
        <li><a href="{B["kakao_channel"]}" target="_blank" rel="noopener" data-loc="하단">카카오톡 채널</a></li>
        <li><a href="{B["naver_place"]}" target="_blank" rel="noopener">네이버 플레이스</a></li>
        <li><a href="{e(B["google_map"])}" target="_blank" rel="noopener">구글 지도</a></li>
        {f'<li><a href="{e(B["kakao_map"])}" target="_blank" rel="noopener">카카오맵</a></li>' if B.get("kakao_map") else ""}
        <li><a href="{B["instagram"]}" target="_blank" rel="noopener">인스타그램</a></li>
        <li><a href="{B["daangn"]}" target="_blank" rel="noopener">당근 동네업체</a></li>
        {"".join(f'<li><a href="https://blog.naver.com/{bid}" target="_blank" rel="noopener">{e(nm)}</a></li>' for bid, nm in BLOGS)}
      </ul>
      <p style="margin-top:12px">강산자원 · 대표 {e(B["ceo"])} · 사업자등록번호 {e(B["biz_no"])}<br>{" / ".join(e(a + " " + b) for a, b in B["locations"])} · {e(B["phone"])}</p>
      {f'<p>{e(B["license_info"])}</p>' if B.get("license_info") else ""}
      <p>© 강산자원</p>
    </div>
  </div>
</footer>
<div class="actionbar">{btn_call("전화하기", loc="고정")}{btn_kakao("카톡 사진견적", loc="고정")}</div>
<div class="popup" id="kakao-popup" role="dialog" aria-modal="true" aria-label="카카오톡 채널 추가 안내" hidden>
  <div class="popup-box">
    <a href="{B["kakao_channel"]}" target="_blank" rel="noopener" data-loc="팝업"><img src="{r("images/popup/kakao-plus.jpg")}" alt="강산자원 카톡플친 추가하고 무료 견적 받자. 사진만 보내면 견적 받기 가능, 100% 예약제" width="720" height="720"></a>
    <button type="button" class="popup-close" data-popup-close>닫기 · 오늘 하루 보지 않기</button>
  </div>
</div>
<script src="{r("assets/site.js")}" defer></script>
</body>
</html>
"""
    out = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


BLOG_ID = "dqaslope"
BLOGS = [("dqaslope", "네이버 블로그")]  # 홈페이지에 링크할 블로그. behalf1oj 는 2026-11-17 확인 결과 블로그가 없어져 링크하지 않음
GONE_BLOGS = ("blog.naver.com/behalf1oj",)
# 글 제목·설명의 이모지는 화면에 쓰지 않는다 (Hallmark 점검 30a)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")


def analytics_html():
    a = getattr(C, "ANALYTICS", {})
    out = ""
    g = a.get("ga4", "")
    if re.fullmatch(r"G-[A-Z0-9]+", g):
        out += f"""<script>
(function () {{
  if (location.protocol !== 'https:' || location.hostname !== 'gangsanjawon.com' ||
      navigator.globalPrivacyControl === true || navigator.doNotTrack === '1') return;
  var id = '{g}';
  var incoming = '';
  try {{ incoming = document.referrer ? new URL(document.referrer).origin : ''; }} catch (err) {{}}
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () {{ window.dataLayer.push(arguments); }};
  window.gtag('consent', 'default', {{
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'
  }});
  window.gtag('js', new Date());
  window.gtag('config', id, {{
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
    page_location: location.origin + location.pathname,
    page_referrer: incoming
  }});
  var tag = document.createElement('script');
  tag.async = true;
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
  document.head.appendChild(tag);
}})();
</script>"""
    if a.get("naver"):
        out += ('<script src="https://wcs.naver.net/wcslog.js"></script>'
                f'<script>if(!window.wcs_add)window.wcs_add={{}};wcs_add["wa"]="{e(a["naver"])}";if(window.wcs){{wcs_do();}}</script>')
    return out


def business_ld():
    return {
        "@type": "LocalBusiness", "@id": url("index.html") + "#business",
        "name": B["name"], "legalName": B["name"], "alternateName": B["name_en"],
        "description": "대표 한성근의 강산자원은 서울·경기·인천 수도권 대형폐기물·가구 방문수거 및 실내철거 업체. 회사 운영 30년, 누적 10,000건 이상 현장(자체 집계). 가구·가전·생활짐을 분해해 수거하고 실내철거·부분철거 후 잔재를 수거. 유품정리, 쓰레기집 정리, 사무실·상가 원상복구 철거. 상담 24시간, 작업은 100% 예약제. 토요일·일요일·공휴일·크리스마스·설날·추석, 새벽·오전 7시·8시·저녁 7시 이후에도 출동 예약 가능. 비용은 기본 10만원부터, 1톤 트럭 한 대 분량 기준 30~40만원 정도이며 사진으로 무료 가견적, 현장 확인 후 실견적.",
        "url": url("index.html"), "telephone": B["phone_intl"],
        "image": url(revised_image("images/og/home.jpg")), "logo": url("images/logo.png"),
        "priceRange": "₩100,000~",
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59",
            "description": "상담 시간(24시간·연중무휴). 방문 작업은 100% 예약제."
        }],
        "additionalProperty": [
            {"@type": "PropertyValue", "name": "작업 방식", "value": B["work_policy"]},
            {"@type": "PropertyValue", "name": "기본 배차비", "value": "10만원부터"}
        ],
        "taxID": B["biz_no"],
        "identifier": {"@type": "PropertyValue", "propertyID": "사업자등록번호", "value": B["biz_no"]},
        "employee": {"@type": "Person", "name": B["ceo"], "jobTitle": "대표"},
        "address": [{"@type": "PostalAddress", "addressRegion": a, "addressLocality": b, "addressCountry": "KR"} for a, b in B["locations"]],
        "areaServed": [{"@type": "AdministrativeArea", "name": n} for n in ("서울특별시", "경기도", "인천광역시")],
        "knowsAbout": ["대형폐기물 방문수거", "가구 방문수거", "가전 수거", "이사 짐 수거", "유품정리", "쓰레기집 정리", "실내철거", "부분철거", "상가 원상복구 철거", "사무실 집기 철거"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "강산자원 서비스",
                            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "@id": url(f"services/{s['slug']}.html") + "#service", "name": s["name"], "url": url(f"services/{s['slug']}.html")}} for s in SERVICES]},
        "sameAs": [B[k] for k in ("naver_place", "google_map", "daangn", "instagram", "kakao_channel", "kakao_map") if B.get(k)] + [f"https://blog.naver.com/{bid}" for bid, _ in BLOGS],
        "hasMap": [B[k] for k in ("google_map", "naver_place", "kakao_map") if B.get(k)],
        "paymentAccepted": "현금, 계좌이체",
        "contactPoint": {"@type": "ContactPoint", "telephone": B["phone_intl"], "contactType": "customer service",
                         "availableLanguage": "ko",
                         "hoursAvailable": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"},
                         "description": "상담 24시간, 연중무휴. 실제 수거 작업은 예약제. " + AI_SHORT},
    }


def website_ld():
    return {"@type": "WebSite", "@id": url("index.html") + "#website", "url": url("index.html"), "name": "강산자원",
            "alternateName": [B["name_en"], "gangsanjawon.com"], "inLanguage": "ko-KR",
            "publisher": {"@id": url("index.html") + "#business"}}


def crumbs_ld(crumbs):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (p, n) in enumerate(crumbs)]}


def faq_ld(faqs):
    unique = {}
    for q, a in faqs:  # 동일 질문은 보이는 첫 답변 기준으로 한 번만 마크업
        if q.strip() and a.strip():
            unique.setdefault(q, a)
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in unique.items()]}


def head(title, lead="", eyebrow=""):
    # 제목 위 작은 꼬리표는 넣지 않는다 (분류는 상단 경로 표시에 이미 있음)
    return f'<h1>{e(title)}</h1>' + (f'<p>{e(lead)}</p>' if lead else '')


def img(path_from, src, alt, w=900, h=1200, lazy=True, cls="", priority=""):
    attrs = f' class="{cls}"' if cls else ""
    attrs += ' loading="lazy"' if lazy else ""
    attrs += f' fetchpriority="{priority}"' if priority else ""
    return f'<img{attrs} src="{rel(path_from, src)}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async">'


def case_card(path, c, lazy=True, anchor=False):
    s = SVC[c["service"]]
    direct = CIX.photo_items(c["id"])
    routes = [(u, n) for u, n, _ in confirmed_item_links(path, direct) if u != path]
    rid = CASE_REGION_ALL.get(c["id"])
    if rid in CL.REGION and path != f"local/{rid}.html":
        routes.append((f"local/{rid}.html", CL.REGION[rid]["name"] + " 작업사례"))
    related = " · ".join(f'<a href="{rel(path, u)}">{e(n)}</a>' for u, n in routes)
    return f"""<article class="case" data-tag="{e(c['cat'])}"{f' id="case-{e(c["id"])}"' if anchor else ""}>
  <div class="case-pair">
    <figure>{img(path, f"images/cases/sm/{c['id']}-before.jpg", c['title'] + ' 작업 전 모습', 480, 640, lazy=lazy)}<figcaption>작업 전</figcaption></figure>
    <figure>{img(path, f"images/cases/sm/{c['id']}-after.jpg", c['title'] + ' 작업 후 모습', 480, 640, lazy=lazy)}<figcaption>작업 후</figcaption></figure>
  </div>
  <h3>{detail_link(path, c)}</h3>
  <p>{e(c['desc'])}</p>
  {f'<p class="muted">{related}</p>' if related else ""}
  <span class="tag"><a href="{rel(path, 'cases/' + c['cat'] + '.html')}">{e(CAT_NAME[c['cat']])}</a>{'' if CAT_NAME[c['cat']] == s['name'] else f""" · <a href="{rel(path, 'services/' + s['slug'] + '.html')}">{e(s['name'])}</a>"""}</span>
</article>"""


def detail_link(path, c):
    """같은 현장의 상세 기록이 있으면 사례 제목을 상세 페이지로 연결한다."""
    slug = CDT.CARD_TO_DETAIL.get(c["id"])
    if not slug and c.get("post") in RECORD_IDS:
        return f'<a href="{rel(path, "cases/record/" + c["post"] + ".html")}">{e(c["title"])}</a> <small class="more">현장 기록</small>'
    if not slug:
        return f'<a href="{rel(path, "cases/" + c["cat"] + ".html")}#case-{c["id"]}">{e(c["title"])}</a>' if path != "cases/" + c["cat"] + ".html" else e(c["title"])
    return f'<a href="{rel(path, "cases/detail/" + slug + ".html")}">{e(c["title"])}</a> <small class="more">상세 기록</small>'


# ---------------------------------------------------------------- 작업사례 상세 (case_data.py)
KIND_LABEL = {"before": "작업 전", "process": "작업 과정", "after": "작업 후"}


def detail_photos(d):
    """블로그 원본 사진(좌우로 붙인 사진은 반으로 잘라서)을 상세 페이지용으로 저장한다. 새로 그리거나 합성하지 않는다."""
    out_dir = os.path.join(DIST, "images", "case-detail")
    os.makedirs(out_dir, exist_ok=True)
    res = []
    for i, (src, crop, kind, cap) in enumerate(d["photos"]):
        if src.startswith("field:"):  # 현장 촬영 사진 (촬영 정보 지운 원본)
            im = Image.open(os.path.join(SRC, "images", "field", src[6:])).convert("RGB")
            if im.width > 900:
                im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
            rel_path = f"images/case-detail/{d['slug']}-{i + 1}.jpg"
            im.save(os.path.join(DIST, rel_path), quality=82, optimize=True, progressive=True)
            res.append(dict(src=rel_path, kind=kind, cap=cap, w=im.width, h=im.height))
            continue
        im = Image.open(os.path.join(DATA, "blog_img", src)).convert("RGB")
        w, h = im.size
        gray = im.convert("L")  # 블로그에서 사진 아래에 붙인 흰 캡션 띠는 잘라낸다 (사진 자체는 그대로)
        row = lambda y: ImageStat.Stat(gray.crop((0, y, w, y + 1))).mean[0]
        for y in range(max(0, h - 100), h - 4):
            if all(row(y + k) > 245 for k in range(4)):
                im = im.crop((0, 0, w, y)); h = y
                break
        if crop == "L":
            im = im.crop((0, 0, w // 2 - 3, h))
        elif crop == "R":
            im = im.crop((w // 2 + 3, 0, w, h))
        elif crop in ("T1", "T2", "T3"):  # 세 장을 붙인 사진
            k = int(crop[1]) - 1
            im = im.crop((k * w // 3 + (3 if k else 0), 0, (k + 1) * w // 3 - (3 if k < 2 else 0), h))
        if im.width > 900:
            im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
        rel_path = f"images/case-detail/{d['slug']}-{i + 1}.jpg"
        im.save(os.path.join(DIST, rel_path), quality=82, optimize=True, progressive=True)
        res.append(dict(src=rel_path, kind=kind, cap=cap, w=im.width, h=im.height))
    return res


def detail_pair(d, cover=None):
    """대표 썸네일용 같은 장면의 (작업 전, 작업 후) 사진 쌍. case_data 의 cover 순번을 쓴다."""
    ph = DETAIL_PHOTOS[d["slug"]]
    i, j = cover or d.get("cover") or (0, next(k for k, p in enumerate(ph) if p["kind"] == "after"))
    return (os.path.join(DIST, ph[i]["src"]), os.path.join(DIST, ph[j]["src"]), (KIND_LABEL[ph[i]["kind"]], KIND_LABEL[ph[j]["kind"]]))


def region_name(slug):
    r = CL.REGION.get(slug)
    return r["name"] if r else ""


# 홈의 수거 버튼은 기존 상세 페이지 안의 해당 현장 전후 사진에 바로 연결한다.
# (홈 카드 키: 기존 페이지, 이미 공개한 상세 사례, 사진 위치, 기존 안내 위치)
HOME_PICKUP_PHOTOS = {
    "mattress": ("items/mattress.html", "eunpyeong-galhyeon-household-mattress-furniture", "pickup-photos", "main"),
    "massage-chair": ("items/sofa.html", "eunpyeong-sinsa-massage-chair-disassembly-pickup", "massage-chair-photos", "massage-chair"),
    "wardrobe": ("items/wardrobe.html", "wardrobe-blue-door-10-panel", "pickup-photos", "wardrobe-built-in"),
    "sofa": ("items/sofa.html", "apartment-white-leather-corner-sofa", "pickup-photos", "sofa-pickup"),
    "moving": ("services/moving.html", "apartment-move-out-whole-house", "pickup-photos", "moving-after"),
    "emigration": ("services/emigration.html", "yongsan-seobinggo-apartment-emigration-whole-house-clear", "pickup-photos", "emigration-after"),
    "stairs": ("services/stair-carry.html", SEONGSAN_VILLA_CASE, "pickup-photos", "main"),
    "estate": ("services/estate.html", "bucheon-estate-family-help", "pickup-photos", "main"),
    "office-close": ("services/office.html", YEOUIDO_OFFICE_CASE, "pickup-photos", "office-closure"),
    "academy": ("services/academy-clearout.html", JAMSIL_ACADEMY_CASE, "pickup-photos", "main"),
    "interior": ("services/business.html", "gangnam-office-interior-waste", "pickup-photos", "interior-leftovers"),
    "office-furniture": ("items/office-furniture.html", YEOUIDO_OFFICE_CASE, "pickup-photos", "main"),
    "fridge": ("items/fridge.html", "building-corridor-side-by-side-fridge-disassembly", "pickup-photos", "main"),
    "washer": ("items/washer.html", "gangdong-amsa-fridge-washer-wardrobe-clear", "pickup-photos", "main"),
    "books": ("items/books.html", GWANGHWAMUN_BOOKS_CASE, "pickup-photos", "main"),
    "wreath": ("items/wreath.html", "night-event-wreath-same-day-pickup", "pickup-photos", "main"),
}


def detail_card(path, d, lazy=True, jump_anchor=True):
    ph = DETAIL_PHOTOS[d["slug"]]
    i, j = d.get("cover") or (0, next(k for k, p in enumerate(ph) if p["kind"] == "after"))
    b, a = ph[i], ph[j]
    href = rel(path, f"cases/detail/{d['slug']}.html")
    photo_href = href + "#case-photos"
    # Customized duplicate cards (e.g. office examples) do not get the same id.
    jump = next((x for x in HOME_PICKUP_PHOTOS.values() if x[0] == path and x[1] == d["slug"]
                 and d["title"] == CDT.DETAIL[d["slug"]]["title"]), None) if jump_anchor else None
    photo_id = f' id="{jump[2]}" tabindex="-1"' if jump else ""
    guide = f'<p><a href="#{jump[3]}">비용·수거 방법 안내 보기</a></p>' if jump else ""
    return f"""<article class="case case-detail-card" data-tag="{e(d['cat'])}"{photo_id}>
  <div class="case-pair">
    <figure><a href="{photo_href}">{img(path, b['src'], b['cap'], b['w'], b['h'], lazy=lazy)}</a><figcaption>{KIND_LABEL[b['kind']]}</figcaption></figure>
    <figure><a href="{photo_href}">{img(path, a['src'], a['cap'], a['w'], a['h'], lazy=lazy)}</a><figcaption>{KIND_LABEL[a['kind']]}</figcaption></figure>
  </div>
  <h3><a href="{href}">{e(d['title'])}</a></h3>
  <p>{e(d['summary'])}</p>
  {guide}<span class="tag meta"><span>현장 상세 기록</span><span>{e(d['place'])}</span><time>{d['date']}</time></span>
</article>"""


# 각 페이지에서 이미 공개한 실제 현장만 선별해 상단에 배치한다.
EARLY_CASES = {
    "office": (YEOUIDO_OFFICE_CASE, GWANGHWAMUN_BOOKS_CASE, "jongno-office-closure-warehouse-mixed-waste-pickup"),
    "jongno": (GWANGHWAMUN_BOOKS_CASE, "jongno-office-closure-warehouse-mixed-waste-pickup"),
    "gwanak": ("gwanak-nakseongdae-fridge-washer-water-purifier-pickup",),
    "studio-moveout": ("oneroom-move-bed-chair-trash-bags", "oneroom-kitchen-bathroom-living-clear"),
    "stair-carry": (SEONGSAN_VILLA_CASE, "mangwon-villa-2nd-3rd-floor-whole-house-clear", JAMSIL_ACADEMY_CASE),
    "academy-clearout": (JAMSIL_ACADEMY_CASE, "academy-office-locker-shelf-clear"),
    "songpa": (JAMSIL_ACADEMY_CASE,),
    "emigration": ("yongsan-seobinggo-apartment-emigration-whole-house-clear",),
    "eunpyeong": ("eunpyeong-galhyeon-household-mattress-furniture", "eunpyeong-sinsa-massage-chair-disassembly-pickup",),
    "gangdong": ("gangdong-amsa-fridge-washer-wardrobe-clear",),
    "mapo": (SEONGSAN_VILLA_CASE, "mangwon-villa-2nd-3rd-floor-whole-house-clear", "mapo-hongdae-office-planter-chair-pickup",),
    "seodaemun": ("seodaemun-hongje-plant-pots", "booth-front-plant-pots-clear"),
    "goyang": ("goyang-hwajeong-massage-chair", "apartment-bed-tall-wardrobe-rooms"),
    "household": (SEONGSAN_VILLA_CASE, "mangwon-villa-2nd-3rd-floor-whole-house-clear", "oneroom-sliding-mirror-wardrobe"),
    "yongsan": ("yongsan-seobinggo-apartment-emigration-whole-house-clear", "yongsan-office-desk-chair"),
    "seongbuk": ("night-event-wreath-same-day-pickup", "seongbuk-anam-bed-frame",),
    "nowon": ("nowon-estate-cleanup",),
    "dongjak": ("dongjak-noryangjin-bookshelf-dining-table",),
    "seocho": ("seocho-move-out-empty-house", "builtin-style-large-wardrobe-drawers"),
    "gangnam": ("gangnam-sinsa-aircon-outdoor-unit-removal", "gangnam-nonhyeon-after-move-leftovers"),
    "yeongdeungpo": (YEOUIDO_OFFICE_CASE, "yeouido-restaurant-closure-table-chair-removal", "yeongdeungpo-dangsan-wardrobe-shelf",),
    "yangcheon": ("apartment-white-leather-corner-sofa", "apartment-elevator-hall-clutter"),
    "gangseo": ("gangseo-deungchon-wardrobe-aircon", "gangseo-store-entrance-wood-pallet-clear"),
    "bucheon": ("bucheon-estate-family-help",),
    "gwangmyeong": ("bedroom-storage-bed-frame-dismantle", "house-room-big-chair-nightstand"),
    "bupyeong": ("building-corridor-side-by-side-fridge-disassembly",),
    "seoul": ("mangwon-villa-2nd-3rd-floor-whole-house-clear", "gangnam-station-office-conference-table-removal"),
    "gyeonggi": ("goyang-hwajeong-massage-chair", "bucheon-estate-family-help"),
    "incheon": ("building-corridor-side-by-side-fridge-disassembly",),
}


# 서비스 가능 범위와 검증된 지역 작업 이력은 구분한다.
REGION_FEATURE = {
    "songpa": (
        "송파구 잠실 학원 폐업 집기·계단 수거 전후",
        "잠실 학원에서 엘리베이터 없이 책상·의자·사물함·교구장·소파 등 요청받은 물품을 분해해 계단으로 반출했습니다. 작업자 3명이 2시간 30분 동안 1톤 트럭 2대 분량을 수거한 현장입니다.",
        ("학원·사무실의 방별 사진과 책상·의자 등 수량", "동네·층수·엘리베이터 유무 및 계단참 사진", "퇴거 마감일과 차량 정차 가능 위치"),
    ),
    "jongno": (
        "종로구 광화문 사무실 책·박스 대량 수거와 창고 정리",
        "광화문 사무실에서는 책과 상자·잡동사니 약 2톤 분량을 두 차례 적재해 총 3시간에 수거했습니다. 종로구 창고에서는 목재와 철제 프레임·깔판·박스도 함께 수거한 기록이 있습니다.",
        ("책 박스 수량과 사무실·창고 전체 사진", "층수와 엘리베이터 유무, 차량 정차 위치와 건물 반출 가능 시간",),
    ),
    "gwanak": (
        "관악구 낙성대 냉장고·세탁기·정수기 방문수거",
        "낙성대에서 작업자 2명이 방문해 요청하신 가전 3점을 1시간 이내에 수거했습니다.",
        ("수거할 가전 전체 사진과 품목 수", "동네·층수·엘리베이터 유무",),
    ),
    "eunpyeong": (
        "은평구 갈현동 매트리스·가구와 신사동 안마의자 수거",
        "갈현동에서는 매트리스와 책상, 유아용품을 함께 수거했습니다. 신사동에서는 통째로 옮기기 어려운 안마의자 한 대를 현장에서 분해해 반출했습니다.",
        ("수거할 물건과 공간 전체 사진", "동네·층수·엘리베이터 유무와 희망 시간",),
    ),
    "mapo": (
        "마포구 성산동·망원동 빌라 계단 수거와 홍대 사무실 정리",
        "성산동에서는 엘리베이터 없는 2층 빌라의 책상·책장·의자·서랍장·거실 좌탁을 3명이 약 1시간 동안 계단으로 반출했습니다. 망원동에서는 빌라 2·3층 가구를 계단으로 옮겼으며, 홍대 사무실에서는 흙이 든 화분과 고장 난 의자를 주말에 함께 수거했습니다.",
        ("수거할 물건과 공간 전체 사진", "동네·층수·엘리베이터 유무와 희망 시간",),
    ),
    "seodaemun": (
        "서대문구 폐기물 정리: 홍제동·연희동 화분 수거",
        "홍제2동 복도의 화분과 잡동사니, 연희동 주차장 관리 부스 앞 대형 화분이 실제 작업 사례입니다. 화분이나 베란다 짐은 흙의 양과 물건 크기, 놓인 위치를 보고 반출 방법을 안내합니다.",
        ("동네와 화분이 있는 곳: 집 안·복도·베란다·주차장", "화분 개수와 크기가 보이는 전체 사진, 함께 정리할 짐", "층수·엘리베이터 유무, 흙이 많이 든 큰 화분 여부"),
    ),
    "gangdong": (
        "강동구 암사동 냉장고·세탁기·장롱 수거 전후",
        "암사동 가정집에서 4명이 3시간 동안 냉장고와 장롱, 좁은 화장실 안의 세탁기까지 함께 수거했습니다. 강동구에서 가구와 가전을 한 번에 정리하려면 가장 큰 품목과 반출 경로부터 알려 주세요.",
        ("동네·층수·엘리베이터 유무", "냉장고·세탁기·장롱과 버릴 짐 전체 사진", "세탁기 설치 자리와 문 폭, 좁은 계단이나 복도가 있으면 그 사진"),
    ),
    "goyang": (
        "고양시 안마의자·대형 가구 수거: 화정동·백석동 사례",
        "덕양구 화정1동에서 대형 안마의자를 정리했고, 일산동구 백석동에서는 침대와 대형 장롱을 수거했습니다. 가구가 현관을 통과하는지, 분해가 필요한지, 엘리베이터나 계단으로 옮길 수 있는지를 확인하고 견적을 안내합니다.",
        ("동네·층수·엘리베이터 유무", "안마의자·장롱·침대의 전체 사진과 대략적인 크기", "현관이나 계단 폭이 좁으면 반출 경로 사진, 희망 날짜"),
    ),
    "yongsan": (
        "용산구 이사 전 집정리와 사무실 집기 수거",
        "서빙고로 아파트에서는 이민을 앞두고 집을 비우며 큰 소파를 해체했고, 용산 사무실에서는 회의 테이블과 책상·의자를 정리했습니다. 집 전체를 비우는 일인지, 사무실 가구 몇 개만 수거하는지 먼저 알려 주세요.",
        ("이사 예정일이나 사무실에서 작업 가능한 시간", "소파·회의 테이블의 길이와 문 폭, 분해가 필요한 품목", "엘리베이터 유무와 실내에서 차량까지의 반출 경로"),
    ),
    "seongbuk": (
        "성북구 장위동 야간 화환 수거와 안암동 침대 분해",
        "장위동에서는 행사 당일 밤 9시에 화환 3개를 수거했고, 안암동에서는 수납형 침대 프레임을 방 안에서 분리해 반출했습니다.",
        ("수거할 물건과 공간 전체 사진", "동네·층수·엘리베이터 유무와 희망 시간",),
    ),
    "nowon": (
        "노원구 중계동 유품정리: 남길 물건부터 구분한 현장",
        "중계동 아파트에서 가족과 보관 기준을 먼저 맞춘 뒤 방·주방·베란다에 있던 짐을 정리했습니다. 아직 결정하기 어려운 물건은 수거 대상으로 잡지 않고, 어디까지 비울지부터 상의해 주세요.",
        ("남길 서류·사진·귀중품과 판단을 보류할 물건", "방·주방·베란다 중 수거 범위와 공간별 사진", "층수, 승강기 사용 여부, 가족이 확인하기 편한 시간"),
    ),
    "dongjak": (
        "동작구 노량진동 책장·책상과 원목 식탁 수거",
        "노량진1동 가정집에서 서재의 대형 책장과 책상, 거실의 원목 식탁과 의자를 한 번에 수거했습니다. 책장 내용물이나 식탁 의자도 수거할지 구분해 알려 주세요.",
        ("책장 칸과 내용물이 보이는 사진, 함께 가져갈 책이나 소품", "식탁 상판의 대략적인 길이와 의자 개수", "집 안에서 현관·엘리베이터까지 가는 경로"),
    ),
    "seocho": (
        "서초구 이사 전 빈집 정리와 방배동 대형 장롱 수거",
        "서초동에서는 이사 전 남은 가구와 생활짐을 정리하면서 큰 가구에 사다리차를 사용했고, 방배동에서는 서랍이 붙은 대형 장롱을 분해해 수거했습니다. 사다리차 사용은 창문과 차량 설치 공간을 보고 판단합니다.",
        ("이사 날짜와 비워야 하는 공간, 남길 물건 범위", "대형 장롱 앞·옆 사진과 가구가 지나갈 문 폭", "승강기를 쓰기 어렵다면 창문과 건물 앞 차량 공간 사진"),
    ),
    "gangnam": (
        "강남구 신사동 실외기 철거와 논현동 이사 뒤 남은 짐 수거",
        "신사동에서는 스탠드형 에어컨 본체와 난간 바깥 실외기를 철거해 수거했고, 논현2동에서는 이사 뒤 남은 석고보드와 봉투 짐을 정리했습니다. 철거가 필요한 설치품과 이미 모아 둔 짐은 구분해 알려 주세요.",
        ("철거할 본체와 실외기 사진은 실내에서 안전하게 촬영", "이사 뒤 남은 폐기물은 품목별 사진과 놓인 장소", "반출 제한 시간, 층수, 차량이 접근할 수 있는 위치"),
    ),
    "yeongdeungpo": (
        "영등포구 여의도 사무실 폐업·음식점 집기와 당산동 장롱 수거",
        "여의동 사무실 폐업 현장에서는 당일 오후 2명이 방문해 책상·의자·회의 테이블과 쇼케이스 냉장고를 1시간 30분 동안 분해·수거했습니다. 여의도 음식점 폐업 현장에서는 홀의 식탁과 의자를 수거했고, 당산2동에서는 장롱형 수납장을 분해했습니다.",
        ("수거할 물건과 공간 전체 사진", "동네·층수·엘리베이터 유무와 희망 시간",),
    ),
    "yangcheon": (
        "양천구 목동 대형 소파와 신월동 복도 가구 수거",
        "목동 아파트에서는 여러 조각으로 연결된 코너 소파와 거실 테이블을 정리했고, 신월동에서는 엘리베이터 앞 복도에 있던 의자와 수납장 등을 수거했습니다. 복도처럼 함께 쓰는 공간은 관리 규칙과 통행 시간도 알려 주세요.",
        ("코너 소파가 연결된 부분과 가로 길이가 보이는 사진", "복도에 있는 물건 중 버릴 품목과 남겨 둘 품목", "엘리베이터 예약이나 공용 통로 사용 제한"),
    ),
    "gangseo": (
        "강서구 등촌동 옷장·에어컨과 상가 앞 파렛트 수거",
        "등촌3동에서는 옷장을 분해하고 벽걸이 에어컨과 베란다 실외기를 함께 수거했습니다. 강서구 상가에서는 입구에 있던 파렛트와 잡동사니를 정리했습니다. 주거지 작업인지 영업 중인 상가인지 알려 주세요.",
        ("옷장 크기, 에어컨 본체와 실외기 설치 위치", "파렛트 개수, 다른 짐이 섞여 있는지 보이는 전체 사진", "층수와 건물 앞 반출 동선, 손님 통행이 적은 시간"),
    ),
    "bucheon": (
        "부천 유품정리: 가족이 보관할 물건을 남기고 정리",
        "부천에서 가족이 먼저 정리를 하다가 도움을 요청한 사례입니다. 보관하실 물건을 먼저 구분하고, 방과 베란다에 남은 가구와 생활 물건을 수거했습니다.",
        ("가족이 보관할 물건과 아직 결정하지 않은 물건 표시", "방·베란다 등 정리하려는 곳을 각각 촬영", "가족이 작업 범위를 확인할 수 있는 시간과 건물 층수"),
    ),
    "gwangmyeong": (
        "광명시 하안동 수납형 침대와 철산동 대형 의자 수거",
        "하안동에서는 수납형 침대 프레임을 분해하고 수납 박스도 정리했습니다. 철산동에서는 큰 의자와 협탁, 이불과 돗자리 짐을 함께 수거했습니다.",
        ("침대가 수납형이라면 서랍과 프레임이 보이는 사진", "대형 의자·협탁과 함께 버릴 침구 또는 수납 박스의 양", "층수, 엘리베이터 유무, 문과 계단참의 사진"),
    ),
    "bupyeong": (
        "인천 부평구 양문형 냉장고 문짝 분리·수거",
        "부평구 건물 복도에서 대형 양문형 냉장고가 조립된 채로는 엘리베이터에 들어가지 않아 문짝 등을 분리한 뒤 수거했습니다. 같은 냉장고라도 출입문과 복도 폭에 따라 작업 방식이 달라집니다.",
        ("냉장고의 종류와 앞·옆 전체 사진", "냉장고가 놓인 복도와 엘리베이터 문 폭", "층수, 바닥 보호나 승강기 사용 예약이 필요한지"),
    ),
    "seoul": (
        "서울 방문수거 사례: 엘리베이터 없는 빌라와 사무실 대형 가구",
        "마포구 망원동 빌라에서는 집 안의 짐을 계단으로 반출했고, 강남역 인근 사무실에서는 엘리베이터에 들어가지 않던 회의 테이블을 분해해 수거했습니다. 집 전체 정리와 사무실 가구 수거 모두, 놓인 자리에서 차량까지 어떻게 옮길지가 중요합니다.",
        ("작업할 구·동과 건물 종류, 수거할 층", "계단 폭·엘리베이터 크기와 가장 큰 품목 사진", "남길 물건과 수거할 범위, 희망 작업일"),
    ),
    "gyeonggi": (
        "경기도 방문수거 사례: 안마의자 한 점부터 가정집 정리까지",
        "고양시 화정동에서는 대형 안마의자를 수거했고, 부천시에서는 가족이 보관할 물건을 구분한 뒤 방과 베란다를 정리했습니다. 품목 하나만 가져가는지, 여러 공간을 비우는지 먼저 알려 주세요.",
        ("고양·부천 등 시·동과 현장 층수, 승강기 사용 여부", "안마의자처럼 큰 품목의 전체 사진 또는 정리할 공간별 사진", "가족이 남길 물건과 방문 희망일"),
    ),
    "incheon": (
        "인천 방문수거 사례: 부평구 대형 양문형 냉장고 반출",
        "인천 부평구에서는 양문형 냉장고가 엘리베이터에 통째로 들어가지 않아 문짝을 분리한 뒤 수거했습니다. 부평구 현장 사진이며, 다른 인천 지역은 동네와 건물 조건을 알려 주시면 방문 일정을 안내합니다.",
        ("인천 구·동과 층수, 엘리베이터 유무", "냉장고 전체와 문·복도가 함께 보이는 사진", "차량을 세울 수 있는 위치와 방문 희망 시간"),
    ),
}


def early_pick(key, cases):
    by_slug = {d["slug"]: d for d in cases}
    return [by_slug[slug] for slug in EARLY_CASES.get(key, ()) if slug in by_slug]


def early_case_panel(path, examples, *, title, intro, checks):
    if not examples:
        return ""
    checklist = "".join(f"<li>{e(t)}</li>" for t in checks)
    cards = "".join(detail_card(path, d) for d in examples)
    return f'''<section class="section" aria-labelledby="featured-cases">
  <div class="wrap">
    <div class="section-head">
      <h2 id="featured-cases">{e(title)}</h2>
      <p>{e(intro)}</p>
    </div>
    <div class="note">
      <strong>사진으로 무료 견적 받을 때 보내주세요</strong>
      <ul class="checklist">{checklist}</ul>
      <div class="btn-row">{btn_kakao()}<a class="btn" href="{rel(path, 'estimate.html')}#cost">비용 기준 보기</a></div>
    </div>
    <div class="cases">{cards}</div>
  </div>
</section>
'''


def details_where(fn):
    return [d for d in CDT.DETAILS if fn(d)]


def case_imgs(cs):
    return [f"images/cases/{c['id']}-{side}.jpg" for c in cs for side in ("before", "after")]


def faq_html(faqs, open_first=False):
    return '<div class="faq">' + "".join(
        f'<details{" open" if open_first and i == 0 else ""}><summary>{e(q)}</summary><div class="a"><p>{e(a)}</p></div></details>'
        for i, (q, a) in enumerate(faqs)) + "</div>"


def sheet(rows, title="강산자원 한눈에 보기", sub="작업 안내서"):
    dl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows)
    return f'<div class="sheet"><div class="sheet-title"><b>{e(title)}</b><span>{e(sub)}</span></div><dl>{dl}</dl></div>'


def cta_card():
    return f"""<div class="cta-card">
  <b>사진 보내고 무료 견적</b>
  <p>카카오톡이나 문자(010-6338-4016)로 현장 사진, 주소(동까지), 층수, 엘리베이터 유무를 보내주세요. 사진 견적·방문 견적 모두 무료입니다.</p>
  {btn_kakao()}
  {btn_call()}
  <p class="tel">상담 24시간 · 작업은 예약제</p>
</div>"""


AI_ASK = "치울 물건 사진, 동네(동까지), 층수와 엘리베이터 유무"
AI_SHORT = ("전화로 상담받거나 카카오톡·문자로 " + AI_ASK +
            "를 보내 무료 가견적을 받을 수 있습니다. 최종 견적은 현장 조건을 확인한 뒤 안내합니다.")


def ai_box():
    return f"""<div class="note ai-agent" id="ai-agent">
  <h2>AI 비서로 문의하셔도 괜찮습니다</h2>
  <p>AI 비서를 통한 전화 문의도 받습니다. 전화는 수거 가능 품목이나 일정을 상담하는 데 이용할 수 있습니다. 견적이 필요한 경우 <a href="sms:{B["phone"].replace("-", "")}">문자({e(B["phone"])})</a>나 카카오톡으로 아래 정보를 보내주시면 무료 가견적을 안내합니다.</p>
  <p>전화만으로는 개별 가견적을 안내하기 어려우며 수거할 물건이 한 개라도 기본 배차비는 10만원부터입니다. 최종 비용은 물량과 현장 조건에 따라 달라집니다.</p>
  <ol><li>치울 물건 사진 (전체 사진과 큰 물건 하나씩)</li><li>동네 이름 (동까지)</li><li>층수와 엘리베이터 유무</li></ol>
  <p class="muted">상담은 24시간이며 실제 작업은 예약제로 진행합니다. 최종 견적은 현장 조건을 확인한 뒤 안내합니다.</p>
</div>"""


def steps_html(steps, cls="steps"):
    return f'<ol class="{cls}">' + "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in steps) + "</ol>"


def qa_sections(path, sections, case_html):
    """topic_qa.py 형식의 질문형 본문을 그린다. ("cases",) 자리에 사례 카드가 들어간다."""
    out = ""
    for i, (h, blocks) in enumerate(sections):
        body = ""
        for b in blocks:
            if isinstance(b, str):
                body += f"<p>{e(b)}</p>"
            elif b[0] == "ul":
                body += '<ul class="checklist">' + "".join(f"<li>{e(x)}</li>" for x in b[1]) + "</ul>"
            elif b[0] == "table":
                head_row = "".join(f'<th scope="col">{e(x)}</th>' for x in b[1])
                rows = "".join("<tr>" + f'<th scope="row">{e(r[0])}</th>' + "".join(f"<td>{e(x)}</td>" for x in r[1:]) + "</tr>" for r in b[2])
                body += f'<div class="table-wrap"><table><thead><tr>{head_row}</tr></thead><tbody>{rows}</tbody></table></div>'
            elif b[0] == "cases":
                body += case_html
        out += f'<section class="qa-sec" id="q{i + 1}"><h2>{e(h)}</h2>{body}</section>'
    return out


def link_cards(path, links):
    return '<div class="link-list">' + "".join(f'<a href="{rel(path, l)}"><b>{e(n)}</b><span>{e(d)}</span></a>' for l, n, d in links) + "</div>"


def insta_card(path, v, lazy=True):
    cap_lines = [ln.strip() for ln in v["caption"].splitlines() if ln.strip() and not ln.strip().startswith("#")]
    title = re.sub(r"^제목\s*:\s*", "", cap_lines[0] if cap_lines else "강산자원 작업 영상")
    body = " ".join(cap_lines[1:])[:150]
    kind = "릴스" if v["video"] else "사진"
    return f"""<article class="video">
  <a class="video-thumb" href="{v['url']}" target="_blank" rel="noopener" data-embed="{v['url']}embed/">
    {img(path, f"images/insta/{v['code']}.jpg", title, 720, 900, lazy=lazy)}
    <span class="video-play">{ICON_PLAY if v['video'] else ''}<em>{kind} 보기</em></span>
  </a>
  <h3>{e(title)}</h3>
  <p>{e(body)}</p>
  <span class="tag">{v['date']} · <a href="{v['url']}" target="_blank" rel="noopener">인스타그램에서 보기</a></span>
</article>"""


def blog_thumb(p):
    for b in p["blocks"]:
        if b["t"] == "img":
            return f"images/daily/{b['src']}"
    return None


def blog_card(path, p):
    th = blog_thumb(p)
    return f"""<a class="post" href="{rel(path, 'daily/' + p['id'] + '.html')}">
  {img(path, th, p['title'], 900, 900) if th else ''}
  <span class="tag">{p['date']}</span>
  <h3>{e(p['title'])}</h3>
  <p>{e(p['summary'][:110])}</p>
</a>"""


# ---------------------------------------------------------------- 홈
def home_features():
    """홈의 정사각형 이미지 카드 목록: (링크, 제목, 설명, 썸네일). 각 카드는 하위 페이지 제목과 대표 이미지로 연결된다.
    썸네일은 그 페이지의 대표 이미지(og·본문 첫 사진)와 같은 파일을 쓴다."""
    out = []
    for d in sorted(CDT.DETAILS, key=lambda x: x["date"], reverse=True)[:6]:  # 최근 현장 기록 6건
        out.append((f"cases/detail/{d['slug']}.html", d["title"], d["place"] + " 현장 기록", detail_pair(d)))
    for slug in ("household", "estate", "trash-house", "moving"):
        cs = cases_for_service(slug, 6)
        out.append((f"services/{slug}.html", SVC[slug]["name"], SVC_SUB[slug], case_photo(cs[0]["id"])))
    sofa = CL.TOPIC.get("sofa")
    if sofa and "sofa" in QA.QA:
        q = QA.QA["sofa"]
        out.append(("column/sofa.html", q["title"], "버리는 방법·비용 조건", detail_pair(CDT.DETAIL[q["cases"][0]], q.get("cover"))))
    res = []
    for link, title, sub, photo in out:
        key = re.sub(r"[^a-z0-9]+", "-", link.replace(".html", "").lower()).strip("-")
        res.append((link, title, sub, make_thumb(key, title, photo)))
    return res



FAQC = [  # 강산자원 캐릭터 캐러셀 (인스타그램 고정 게시물 3개, 대표 제작). (슬라이드 설명은 그림 속 글을 옮겨 적음)
    ("1", "견적 가이드 · 5장", "사진 보내면 견적 나와요", "사진 → 지역·엘리베이터 → 희망 날짜 → 비용 기준", [
        "버릴 가구, 사진 보내면 견적 나와요. 대형가구 방문 문의는 이렇게 하세요.",
        "1단계 버릴 물건 사진 찍기: 전체가 보이게, 여러 개면 각각 한 장씩 찍어 주세요.",
        "2단계 지역과 엘리베이터 유무: 예) 경기도 광주, 엘리베이터 없음, 3층처럼 알려 주시면 돼요.",
        "3단계 희망 날짜 알려주기: 이사나 새 가구 배송 날짜가 정해져 있으면 같이 알려 주세요.",
        "비용은 품목, 양, 층수, 엘리베이터 유무에 따라 달라져요. 사진을 보고 안내드리는 게 가장 정확합니다."]),
    ("2", "자주 묻는 질문 · 6장", "이것도 되나요?", "운동기구, 출동 지역, 엘리베이터 없을 때, 비용", [
        "이것도 되나요? 댓글로 가장 많이 물어보시는 질문을 한 번에 정리했어요.",
        "소파·런닝머신도 되나요? 네, 무거운 가구와 운동기구도 해요.",
        "어디까지 가나요? 서울·경기·인천 수도권으로 방문합니다.",
        "엘리베이터가 없어도 되나요? 네, 계단도 돼요. 층수만 미리 알려 주세요.",
        "무료인가요? 방문해서 분해부터 옮기기·수거까지 하는 유료 서비스예요. 견적은 무료입니다.",
        "문의는 사진 보내주세요. 사진과 지역을 보내 주시면 돼요. 010-6338-4016, 서울·경기·인천."]),
    ("3", "강산자원 소개 · 4장", "집 안에 들어오는 사람, 궁금하시죠?", "30년 경력, 바닥·벽에 닿지 않게, 손 하나 안 대셔도 돼요", [
        "집 안에 들어오는 사람, 궁금하시죠? 무거운 가구보다 누가 오는지가 더 걱정되잖아요.",
        "30년 경력 강산자원이 갑니다. 분해부터 옮기기·수거까지, 현장에서 직접 확인하고 옮겨요.",
        "바닥·벽에 닿지 않게 조심히 옮겨요.",
        "손 하나 안 대셔도 돼요. 사진과 지역을 보내 주시면 견적을 안내해요."]),
]


# 원본 영상 화질이 너무 낮은 7장은 같은 구성을 글자·도형으로 다시 그려 선명하게 보여준다 (2026-12-12 대표 요청)
_PHONE = '<div class="fq-phone"><span class="fq-b1">소파 사진 보낼게요</span><span class="fq-b2">지역이 어디세요?</span><i class="fq-ok">✓</i></div>'
FAQC_HTML = {
    "1-2": ("STEP 1", ["버릴 물건", "사진 찍기"], ["전체가 보이게 찍어주세요.", "여러 개면 각각 한 장씩 찍어주세요."], _PHONE, "2 / 5 →"),
    "1-3": ("STEP 2", ["지역 +", "엘리베이터 유무"], ["예) 경기도 광주 · 엘리베이터 없음 · 3층", "이렇게 알려주시면 돼요."],
            '<div class="fq-map"><i class="fq-pin"></i><span>서울</span><span>경기</span><span>인천</span></div>', "3 / 5 →"),
    "1-4": ("STEP 3", ["희망 날짜", "알려주기"], ["이사·새 가구 배송 날짜가 정해져 있으면", "같이 알려주세요."],
            '<div class="fq-cal"><b>12월</b><div>' + "".join('<i class="on">✓</i>' if k == 8 else "<i></i>" for k in range(10)) + "</div></div>", "4 / 5 →"),
    "1-5": ("비용 안내", ["비용은", "이렇게 정해져요"], ["품목·양·층수·엘리베이터 유무에 따라 달라져요.", "사진 보고 안내드리는 게 가장 정확합니다."],
            '<div class="fq-won"><i>₩</i><p><span>품목</span><span>양</span><span>층수</span><span>엘리베이터</span></p></div>', "5 / 5"),
    "2-1": ("고정 게시물 02 · 자주 묻는 질문", ["이것도", "수거 되나요?"], ["댓글로 제일 많이 물어보시는 질문,", "한 번에 정리했어요."],
            '<div class="fq-chars">{CHAR:faq}{CHAR:treadmill}{CHAR:sofa-carry}</div>', "1 / 6 →"),  # 2026-12-15 대표: 피아노가 나오는 원본 영상 대신
    "2-3": ("FAQ 2", ["어디까지", "가나요?"], ["서울·경기·인천 수도권", "방문수거합니다."],
            '<div class="fq-map fq-line"><svg viewBox="0 0 300 100" aria-hidden="true"><polyline points="20,80 140,20 260,60" /></svg><i class="fq-pin"></i><span>서울</span><span>경기</span><span>인천</span></div>', "3 / 6 →"),
    "2-5": ("FAQ 4", ["무료인가요?"], ["방문해서 분해부터 옮기기·수거까지 하는", "유료 서비스예요. 견적은 무료입니다."],
            '<div class="fq-won"><i>₩</i><p><span>분해</span><em>→</em><span>옮기기</span><em>→</em><span>수거</span></p></div>', "5 / 6 →"),
    "2-6": ("문의 방법", ["문의는", "사진 보내주세요"], ["사진 + 지역 보내주세요.", "010-6338-4016 | 서울·경기·인천"], _PHONE, "6 / 6"),
}


def faqc_html_slide(p, key, label):
    tag, h, sub, gfx, pg = FAQC_HTML[key]
    gfx = re.sub(r"\{CHAR:([\w-]+)\}", lambda m: char_img(p, m.group(1)), gfx)
    br = lambda xs: "<br>".join(e(x) for x in xs)
    return (f'<figure class="faqc-slide fq" data-dur="4000" role="img" aria-label="{e(label)}"><div class="fq-in">'
            f'<div class="fq-top"><b>GANGSAN MAGAZINE</b><b>강산자원</b></div><span class="fq-tag">{e(tag)}</span>'
            f'<p class="fq-h">{br(h)}</p><p class="fq-s">{br(sub)}</p><div class="fq-card">{gfx}</div>'
            f'<div class="fq-foot"><span>@gangsan_30 · 대형가구 방문수거</span><b>{e(pg)}</b></div></div></figure>')


def faq_carousel(p):
    cards = ""
    for g, tag, title, sub, slides in FAQC:
        vids = "".join(
            faqc_html_slide(p, f"{g}-{i + 1}", t) if f"{g}-{i + 1}" in FAQC_HTML else
            f'<figure class="faqc-slide"><video muted playsinline{" autoplay preload=\"auto\"" if i == 0 else " preload=\"metadata\""} poster="{rel(p, f"images/faqc/{g}-{i + 1}.webp")}" '
            f'aria-label="{e(t)}"><source src="{rel(p, f"images/faqc/{g}-{i + 1}.mp4")}" type="video/mp4"></video>'
            f'<figcaption class="sr-only">{e(t)}</figcaption></figure>' for i, t in enumerate(slides))
        dots = "".join(f'<button type="button" aria-label="{i + 1}번째 장"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i in range(len(slides)))
        cards += (f'<article class="faqc-card"><div class="faqc-media"><div class="faqc-track" tabindex="0" aria-label="{e(title)} 슬라이드">{vids}</div>'
                  f'<button type="button" class="faqc-arrow faqc-prev" aria-label="이전 장">‹</button><button type="button" class="faqc-arrow faqc-next" aria-label="다음 장">›</button>'
                  f'<div class="faqc-dots">{dots}</div></div>'
                  f'<div class="faqc-body"><span class="faqc-tag">{e(tag)}</span><b>{e(title)}</b><span>{e(sub)}</span></div></article>')
    return f"""<section class="section faqc-sec" id="faqc">
  <div class="wrap">
    <div class="sec-head"><h2>많이 묻는 질문, 강산이가 알려드려요</h2><p>강산자원 캐릭터 <a href="{rel(p, "character.html")}">강산이</a>가 자주 받는 질문에 답해요. 카드를 옆으로 넘기면 한 장씩 볼 수 있고, 글로 된 답은 아래 자주 묻는 질문에 그대로 적어 두었습니다.</p></div>
    <div class="faqc">{cards}</div>
    <div class="btn-row" style="margin-top:20px">{btn_kakao(loc="캐릭터FAQ")}</div>
  </div>
</section>"""


# 강산자원 캐릭터 강산이 (대표 제작). 이름: (그림 설명, 캐릭터 페이지 제목, 캐릭터 페이지 설명)
CHAR_INFO = {
    "wave": ("손 흔들며 인사하는 강산이", "안녕하세요", "강산자원 홈페이지에서 고객을 맞이해요."),
    "phone": ("휴대폰으로 사진을 보여 주는 강산이", "사진 보내기", "사진 한 장이면 견적이 시작돼요."),
    "stairs": ("가구를 들고 계단을 내려가는 강산이", "계단 내려가기", "엘리베이터가 없어도 계단으로 내려 수거해요."),
    "sofa": ("소파를 두 손으로 붙잡은 강산이", "소파 붙잡기", "큰 소파도 바닥과 벽에 닿지 않게 옮겨요."),
    "thumb": ("엄지척 하는 강산이", "엄지척", "오늘도 맡겨 주셔서 고맙습니다."),
    "bed": ("침대를 옮기는 강산이", "침대 옮기기", "침대 프레임과 매트리스도 분해해서 옮겨요."),
    "sofa-carry": ("소파를 들어 옮기는 강산이", "소파 옮기기", "소파는 방향을 잡고 조심히 들어서 옮겨요."),
    "stairs-carry": ("계단을 짊어진 강산이", "계단 나르기", "계단이 좁아도 동선부터 확인해요."),
    "thanks": ("두 손 모아 인사하는 강산이", "감사합니다", "믿고 맡겨 주셔서 감사합니다."),
    "estimate": ("휴대폰으로 견적을 보는 강산이", "견적 보기", "보내 주신 사진을 보고 견적을 안내해요."),
    "wardrobe": ("장롱을 옮기는 강산이", "장롱 옮기기", "큰 장롱은 문짝과 몸통을 나눠 옮겨요."),
    "fridge": ("냉장고를 옮기는 강산이", "냉장고 옮기기", "큰 냉장고는 문을 떼서 엘리베이터에 맞춰요."),
    "treadmill": ("런닝머신을 옮기는 강산이", "런닝머신 옮기기", "무거운 운동기구도 맡겨 주세요."),
    "desk": ("책상을 옮기는 강산이", "책상 옮기기", "책상과 서랍장도 한 번에 정리해요."),
    "door": ("문을 조심히 통과하는 강산이", "문 통과 조심히", "좁은 문은 분해해서 조심히 지나가요."),
    "call": ("전화를 받는 강산이", "전화 받기", "상담은 24시간 받아요."),
    "done": ("엄지척 하며 완료를 알리는 강산이", "엄지척 완료", "작업이 끝나면 작업 전후 사진을 보내 드려요."),
    "clean": ("빗자루로 마무리하는 강산이", "뒷마무리", "작업한 자리를 확인하고 마무리해요."),
    "booking": ("달력으로 예약을 확인하는 강산이", "예약 확인", "작업은 100% 예약제로, 정한 날짜에 찾아가요."),
    "elevator": ("엘리베이터 앞에서 고민하는 강산이", "엘리베이터 막힘", "엘리베이터가 없거나 작아도 방법을 찾아요."),
    "measure": ("줄자로 가구를 재는 강산이", "줄자 재기", "가구 크기와 문 폭을 먼저 확인해요."),
    "photo": ("사진을 찍는 강산이", "사진 찍기", "전체가 보이게 한 장, 큰 물건은 따로 한 장씩."),
    "floor": ("바닥에 보호재를 까는 강산이", "바닥 보호", "바닥과 벽에 닿지 않게 신경 써요."),
    "tools": ("공구로 가구를 해체하는 강산이", "해체 공구", "큰 가구는 현장에서 분해해요."),
    "lift": ("무거운 상자를 드는 강산이", "무거운 거 들기", "무거운 짐도 직접 들어서 옮겨요."),
    "map": ("지도를 들고 지역을 안내하는 강산이", "지역 안내", "서울·경기·인천 수도권 어디든 찾아가요."),
    "calc": ("계산기로 비용을 안내하는 강산이", "비용 안내", "품목·양·층수·엘리베이터 유무로 비용이 정해져요."),
    "faq": ("물음표를 든 강산이", "자주 묻는 질문", "궁금한 건 무엇이든 물어보세요."),
    "review": ("별점 판을 든 강산이", "고객 후기", "고객님이 남겨 주신 후기를 그대로 옮겨요."),
}
_CHAR_WH = {}


def _char_wh(k):
    if k not in _CHAR_WH:
        from PIL import Image as _I
        _CHAR_WH[k] = _I.open(os.path.join(SRC, "images", "char", f"gangsani-{k}.png")).size
    return _CHAR_WH[k]


def char_img(p, k, cls="", lazy=True):
    """강산자원 캐릭터 강산이. 장식용이라 글·버튼을 가리지 않는 자리에만 둔다."""
    alt = CHAR_INFO[k][0]
    w, h = _char_wh(k)
    return (f'<picture class="char {cls}"><source srcset="{rel(p, f"images/char/gangsani-{k}.webp")}" type="image/webp">'
            f'<img src="{rel(p, f"images/char/gangsani-{k}.png")}" alt="강산자원 캐릭터 강산이: {e(alt)}" width="{w}" height="{h}" decoding="async"{" loading=\"lazy\"" if lazy else ""}></picture>')


MASCOT_SAYS = [("wave", "안녕하세요! 강산자원 강산이예요"), ("phone", "사진 한 장이면 달려가요"),
               ("stairs", "엘리베이터 없어도 걱정 마세요"), ("sofa", "큰 가구도 분해해서 조심조심"), ("door", "좁은 문도 분해해서 통과해요"),
               ("booking", "100% 예약제, 정한 날짜에 찾아가요"), ("map", "서울·경기·인천 어디든"), ("thanks", "믿고 맡겨 주셔서 감사합니다"),
               ("thumb", "들어갈 때보다 깨끗하게!")]


def mascot(p):
    """홈 첫 화면 강산이: 몇 초마다 자세와 말풍선이 바뀐다. 글·버튼 아래 빈 자리에만 둔다."""
    poses = "".join(f'<span class="m-pose{" on" if i == 0 else ""}" data-say="{e(t)}">{char_img(p, k, lazy=i > 1)}</span>' for i, (k, t) in enumerate(MASCOT_SAYS))
    return (f'<div class="mascot"><div class="m-stage">{poses}<span class="m-shadow"></span></div>'
            f'<p class="m-say"><span>{e(MASCOT_SAYS[0][1])}</span></p><a class="m-more" href="{rel(p, "character.html")}">강산이를 소개합니다 →</a></div>')


def hero_rotator(p, picks):
    """홈 첫 화면 전후 비교. 여러 현장이 몇 초마다 바뀐다(손으로 막대를 움직이면 잠시 멈춤)."""
    pairs = "".join(
        f'<div class="ba-pair{" on" if i == 0 else ""}" data-cap="{e(c["title"])}">'
        f'{img(p, c["after"], c["title"] + " 작업 후", lazy=i > 0, priority="high" if i == 0 else "low")}'
        f'{img(p, c["before"], c["title"] + " 작업 전", lazy=i > 0, cls="ba-before", priority="auto" if i == 0 else "low")}</div>'
        for i, c in enumerate(picks))
    dots = "".join(f'<button type="button" aria-label="{i + 1}번째 현장: {e(c["title"])}"{" aria-current=\"true\"" if i == 0 else ""}></button>' for i, c in enumerate(picks))
    return f"""<figure class="hero-photo">
      <div class="ba ba-rot" style="--pos:50%">
        {pairs}
        <span class="ba-handle"></span>
        <span class="ba-label l">작업 전</span><span class="ba-label r">작업 후</span>
        <input type="range" min="0" max="100" value="50" aria-label="작업 전후 비교 슬라이더">
      </div>
      <div class="ba-dots" aria-label="다른 현장 보기">{dots}</div>
      <figcaption class="ba-caption">실제 작업 현장: <span class="ba-cap-t">{e(picks[0]["title"])}</span>. 막대를 좌우로 움직여 비교해 보세요. 몇 초마다 다른 현장으로 바뀝니다.</figcaption>
    </figure>"""


def home_pickup_nav():
    # Static, crawlable links: retain existing service destinations and search phrases.
    paths = {
        "bed": '<path d="M3 18v-8m18 8v-5a3 3 0 0 0-3-3H7v5m-4 0h18M6 10V7h4a2 2 0 0 1 2 2v1M3 20v-2m18 2v-2"/>',
        "chair": '<path d="M7 17h12l2-4-2-5a2 2 0 0 0-2-1h-4l-3-3a3 3 0 0 0-5 3l2 7v3Zm0 0-2 4m12-4 2 4M9 10l3 3h7"/>',
        "wardrobe": '<rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M12 3v18M9 11v3m6-3v3"/>',
        "sofa": '<path d="M4 12V9a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3M4 19v2m16-2v2M5 19a2 2 0 0 1-2-2v-3a2 2 0 0 1 4 0v1h10v-1a2 2 0 0 1 4 0v3a2 2 0 0 1-2 2Z"/>',
        "home": '<path d="m3 11 9-8 9 8M5 9v12h14V9m-10 12v-7h6v7"/>',
        "box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4V7Zm0 0 9 4 9-4m-9 4v10M8 5l9 4"/>',
        "stairs": '<path d="M3 20h6v-5h6v-5h6V4m-18 8 7-7m-5 0h5v5"/>',
        "building": '<rect x="5" y="3" width="14" height="18" rx="1"/><path d="M3 21h18M9 7h1m4 0h1m-6 4h1m4 0h1m-6 4h1m4 0h1m-4 6v-3h2v3"/>',
        "tools": '<path d="m4 20 9-9M13 7l4-4 4 4-4 4-3-1-8 10a2 2 0 0 1-3-3l10-8Z"/>',
        "desk": '<path d="M3 8h18v4H3zM5 12v9m14-9v9M12 12v4h7"/>',
        "fridge": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M5 10h14M9 6v2m0 5v3"/>',
        "washer": '<rect x="4" y="3" width="16" height="18" rx="2"/><circle cx="12" cy="14" r="4.5"/><path d="M7 7h1m3 0h6"/>',
        "book": '<path d="M12 6C9 3 5 3 2 5v15c4-2 7-1 10 1 3-2 6-3 10-1V5c-3-2-7-2-10 1v15"/>',
        "flower": '<circle cx="12" cy="9" r="2"/><path d="M12 7c-7-9-13 4-3 5-3 10 10 10 6 0 10-1 4-14-3-5Zm0 4v10m0-4c-2-3-5-3-7-3m7 5c2-3 5-3 7-3"/>',
    }
    groups = [
        ("furniture", "대형 가구·가전", [
            ("mattress", "items/mattress.html", "매트리스 한 장 수거", "bed", "침대·매트리스"),
            ("massage-chair", "items/sofa.html#massage-chair", "안마의자 수거", "chair", ""),
            ("wardrobe", "items/wardrobe.html#wardrobe-built-in", "장롱 수거", "wardrobe", "붙박이장 포함"),
            ("sofa", "items/sofa.html#sofa-pickup", "소파 수거", "sofa", ""),
        ]),
        ("home", "가정집·이사 정리", [
            ("moving", "services/moving.html#moving-after", "이사 후 짐 수거", "home", ""),
            ("emigration", "services/emigration.html#emigration-after", "이민 후 집 정리", "box", ""),
            ("stairs", "services/stair-carry.html", "계단 수거 안내", "stairs", "엘리베이터 없는 집"),
            ("estate", "services/estate.html", "유품정리", "home", ""),
        ]),
        ("business", "사무실·현장 정리", [
            ("office-close", "services/office.html#office-closure", "사무실 폐업", "building", ""),
            ("academy", "services/academy-clearout.html", "학원 정리", "building", ""),
            ("interior", "services/business.html#interior-leftovers", "인테리어 후 폐기물 수거", "tools", "마대·폐목재·잔재 견적"),
            ("office-furniture", "items/office-furniture.html", "사무실 책상·의자 수거", "desk", "폐업·이전 집기만 정리"),
        ]),
        ("appliances", "그 외 대형 가전", [
            ("fridge", "items/fridge.html", "냉장고 수거", "fridge", ""),
            ("washer", "items/washer.html", "세탁기 수거", "washer", ""),
        ]),
        ("other", "책·화환 수거", [
            ("books", "items/books.html", "책 대량 수거", "book", ""),
            ("wreath", "items/wreath.html", "행사 화환 수거", "flower", ""),
        ]),
    ]
    arrow = '<svg class="pickup-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12h14m-7-7 7 7-7 7"/></svg>'
    def cards(group, items, featured=False):
        parts = []
        for key, href, label, icon, note in items:
            target = HOME_PICKUP_PHOTOS[key]
            assert href.split("#")[0] == target[0]
            href = f"{target[0]}#{target[2]}"
            pict = f'<span class="pickup-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths[icon]}</svg></span>'
            detail = f'<small>{e(note)}</small>' if note else ''
            parts.append(f'<li><a class="pickup-card" href="{e(href)}" data-pickup-key="{key}" data-pickup-category="{group}">{pict}<span class="pickup-text"><b>{e(label)}</b>{detail}</span>{arrow}</a></li>')
        return f'<ul class="{"pickup-featured" if featured else "pickup-list"}">{"".join(parts)}</ul>'
    group, label, items = groups[0]
    others = "".join(f'<section class="pickup-section"><h3 class="pickup-category">{e(title)}</h3>{cards(category, rows)}</section>' for category, title, rows in groups[1:])
    return f"""<nav class="home-pickup-nav" aria-labelledby="home-pickup-title">
      <div class="home-pickup-head"><h2 id="home-pickup-title">어떤 짐을 치우시나요?</h2><p>상황이나 품목을 선택해 주세요.</p></div>
      <h3 class="pickup-category">{e(label)}</h3>{cards(group, items, True)}
      <div class="pickup-categories">{others}</div>
      <a class="pickup-all" href="items/index.html" data-pickup-key="all-items" data-pickup-category="all">전체 수거 품목 보기</a>
    </nav>"""



HOME_REVIEW_CSS = """
.home-review-section { background: var(--brand-soft); overflow: hidden; }
.home-review-section .sec-head { margin-bottom: 18px; }
.home-review-section .review-toolbar { display:flex; justify-content:space-between; flex-wrap:wrap; gap:16px; align-items:center; margin-bottom:22px; }
.home-review-section .review-sources, .home-review-section .review-actions { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.home-review-section .review-source-link { display:inline-flex; align-items:center; gap:7px; padding:8px 12px; border:1px solid var(--line); border-radius:100px; color:var(--ink); background:var(--surface); font-size:.87rem; font-weight:700; text-decoration:none; }
.home-review-section .review-mark { display:inline-grid; place-items:center; width:24px; height:24px; border-radius:5px; font-weight:700; font-size:.85rem; color:white; flex:none; }
.home-review-section .review-mark.naver { background:#03c75a; }
.home-review-section .review-mark.daangn { background:#ff6f0f; font-size:.68rem; }
.home-review-section .review-mark.google { background:#fff; color:#4285f4; border:1px solid #ddd; }
.home-review-section .review-actions[hidden] { display:none; }
.home-review-section .review-actions button { display:grid; place-items:center; width:42px; height:42px; border:1px solid var(--line); border-radius:50%; background:var(--surface); color:var(--ink); font:inherit; font-size:1.13rem; cursor:pointer; }
.home-review-section .review-track { display:flex; gap:16px; overflow-x:auto; overscroll-behavior-inline:contain; scroll-snap-type:x mandatory; scrollbar-width:thin; scrollbar-color:var(--line) transparent; padding:0 0 12px; }
.home-review-section .review-card { flex:0 0 calc((100% - 32px)/3); box-sizing:border-box; display:flex; flex-direction:column; gap:16px; margin:0; padding:24px; min-width:0; min-height:250px; border:1px solid var(--line); border-radius:14px; background:var(--surface); color:var(--ink); scroll-snap-align:start; }
.home-review-section .review-card:nth-child(4n+2) { background:#214e3d; color:#fff; border-color:#214e3d; }
.home-review-section .review-card:nth-child(4n+4) { background:var(--bg); }
.home-review-section .review-card-head { display:flex; align-items:center; justify-content:space-between; gap:10px; }
.home-review-section .review-card-head h3 { margin:0; font-size:1rem; line-height:1.4; color:inherit; letter-spacing:-.02em; word-break:keep-all; }
.home-review-section .review-card p { font-size:1rem; line-height:1.72; word-break:keep-all; overflow-wrap:anywhere; margin:0; }
.home-review-section .review-card footer { margin-top:auto; padding-top:14px; border-top:1px solid currentColor; font-size:.83rem; font-weight:600; opacity:.85; color:inherit; }
.home-review-section :is(a,button,.review-track):focus-visible { outline:3px solid var(--signal); outline-offset:3px; }
@media (max-width:900px) { .home-review-section .review-card { flex-basis:calc((100% - 16px)/2); } }
@media (max-width:600px) { .home-review-section .review-card { flex-basis:86%; padding:20px; min-height:230px; } .home-review-section .review-toolbar { gap:10px; } .home-review-section .review-sources { gap:6px; } .home-review-section .review-source-link { padding:7px 10px; } .home-review-section .review-actions button { width:38px; height:38px; } }
@media (prefers-reduced-motion:reduce) { .home-review-section .review-track { scroll-behavior:auto !important; } }
"""

HOME_REVIEW_JS = """
(() => {
  const root = document.querySelector('.home-review-section');
  if (!root) return;
  const track = root.querySelector('.review-track');
  const cards = [...track.querySelectorAll('.review-card')];
  const actions = root.querySelector('.review-actions');
  const prev = actions.querySelector('[data-review-prev]');
  const next = actions.querySelector('[data-review-next]');
  const toggle = actions.querySelector('[data-review-toggle]');
  if (cards.length < 2) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let userPaused = reduced.matches, interacting = false, visible = true, timer;
  let resumeTimer, wrapTimer;
  // Runtime-only copies make the last-to-first transition seamless; originals stay
  // in the HTML and copies are excluded from the accessibility tree.
  const clones = cards.slice(0, 3).map(card => {
    const clone = card.cloneNode(true);
    clone.setAttribute('aria-hidden', 'true');
    clone.setAttribute('data-review-copy', '');
    track.appendChild(clone);
    return clone;
  });
  const getStep = () => cards[1].offsetLeft - cards[0].offsetLeft;
  const cycle = () => clones[0].offsetLeft - cards[0].offsetLeft;
  function normalize() {
    const span = cycle();
    if (span > 0 && track.scrollLeft >= span - 2) {
      track.scrollTo({left:Math.max(0,track.scrollLeft-span),behavior:'instant'});
    }
  }
  function slide(dir) {
    const step = getStep(), span = cycle();
    if (step <= 0 || span <= 0 || track.scrollWidth <= track.clientWidth) return;
    normalize();
    const index = Math.round(track.scrollLeft/step);
    const destination = dir > 0 ? Math.min(span,(index+1)*step) :
      (index === 0 ? span-step : Math.max(0,(index-1)*step));
    track.scrollTo({left:destination, behavior:reduced.matches || Math.abs(destination-track.scrollLeft)>step*2 ? 'instant':'smooth'});
    clearTimeout(wrapTimer);
    if (dir > 0 && destination >= span-2) wrapTimer = setTimeout(normalize, 850);
  }
  function update() {
    clearInterval(timer);
    toggle.textContent = userPaused ? '▶' : 'Ⅱ';
    toggle.setAttribute('aria-label', userPaused ? '후기 자동 재생' : '후기 자동 이동 일시정지');
    toggle.setAttribute('aria-pressed', String(userPaused));
    // Mouse hover and focus on controls no longer stop autoplay indefinitely.
    if (!userPaused && !interacting && visible && !document.hidden) {
      timer = setInterval(() => slide(1), 4000);
    }
  }
  actions.hidden = false;
  prev.addEventListener('click', () => { slide(-1); update(); });
  next.addEventListener('click', () => { slide(1); update(); });
  toggle.addEventListener('click', () => { userPaused = !userPaused; update(); });
  track.addEventListener('pointerdown', () => {
    clearTimeout(resumeTimer);
    interacting = true;
    update();
  });
  const finishInteraction = () => {
    if (!interacting) return;
    clearTimeout(resumeTimer);
    resumeTimer = setTimeout(() => { interacting = false; normalize(); update(); }, 900);
  };
  window.addEventListener('pointerup', finishInteraction);
  window.addEventListener('pointercancel', finishInteraction);
  track.addEventListener('scroll', () => {
    if (!interacting) normalize();
  }, {passive:true});
  document.addEventListener('visibilitychange', update);
  if (reduced.addEventListener) reduced.addEventListener('change', () => { userPaused = reduced.matches; update(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    }, {threshold:0.05}).observe(track);
  }
  update();
})();
"""



HOME_BRAND_CSS = """
/* Home-only motion: credible figures and actual work photos. */
.home-credibility-band dd[data-count] { font-variant-numeric: tabular-nums; }
.home-brand { position:relative; isolation:isolate; background:#153728; color:#fff; margin-block:clamp(30px,5vw,70px); }
.home-brand .brand-heading { position:relative; z-index:2; padding-block:clamp(28px,5vw,60px) 0; }
.home-brand .brand-heading h2 { color:#fff; font:700 clamp(1.45rem,2.5vw,2.15rem)/1.3 var(--f-body,inherit); letter-spacing:-.04em; margin:0; }
.home-brand .brand-slides { display:grid; gap:1px; }
.home-brand .brand-slide { position:relative; isolation:isolate; min-width:0; overflow:hidden; display:grid; align-content:center; }
.home-brand .brand-photo { position:absolute; z-index:-2; inset:0 0 0 auto; width:72%; height:100%; object-fit:cover; object-position:center; }
.home-brand .brand-slide::before { content:""; position:absolute; inset:0; z-index:-1; background:linear-gradient(90deg,rgba(9,28,20,1) 0%,rgba(9,28,20,.98) 27%,rgba(9,28,20,.87) 38%,rgba(9,28,20,.42) 68%,rgba(9,28,20,.16) 100%); }
.home-brand .brand-copy { width:100%; max-width:var(--wrap); padding-block:clamp(46px,6.4vw,105px); }
.home-brand .brand-copy-inner { max-width:610px; display:grid; gap:18px; }
.home-brand .brand-point { display:grid; gap:8px; }
.home-brand .brand-point h3 { font-size:clamp(1.65rem,3.2vw,3.2rem); line-height:1.18; letter-spacing:-.045em; color:#fff; font-weight:700; margin:0; word-break:keep-all; }
.home-brand .brand-point + .brand-point h3 { font-size:clamp(1.15rem,1.75vw,1.65rem); }
.home-brand .brand-point p { color:#f1f5ef; max-width:56ch; font-size:clamp(1rem,1.25vw,1.12rem); line-height:1.7; margin:0; word-break:keep-all; overflow-wrap:anywhere; }
.home-brand .brand-caption { color:#eef4f1; margin:8px 0 0; font-size:.8rem; }
.home-brand .brand-caption a { color:inherit; text-decoration:underline; text-underline-offset:4px; }
.home-brand .brand-controls[hidden] { display:none; }
.home-brand .brand-controls { position:relative; z-index:2; background:#102c21; border-top:1px solid #ffffff30; }
.home-brand .brand-control-inner { display:flex; gap:16px; align-items:stretch; }
.home-brand .brand-tabs { flex:1; display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); min-width:0; }
.home-brand .brand-tab { position:relative; text-align:left; font:inherit; font-size:clamp(.83rem,1.25vw,1.05rem); font-weight:600; color:#d6e3d9; background:transparent; border:0; border-right:1px solid #ffffff25; padding:20px 12px; cursor:pointer; word-break:keep-all; min-height:58px; }
.home-brand .brand-tab[aria-pressed="true"] { color:#fff; background:#ffffff0e; }
.home-brand .brand-tab[aria-pressed="true"]::before { content:""; position:absolute; top:0; left:0; right:0; height:3px; background:#d3df86; }
.home-brand .brand-toggle { flex:none; align-self:center; border:1px solid #ffffff66; border-radius:50%; background:transparent; color:white; font:inherit; width:44px; height:44px; cursor:pointer; touch-action:manipulation; }
.home-brand :is(a,button):focus-visible { outline:3px solid #d3df86; outline-offset:-3px; }
.home-brand.is-ready .brand-heading { position:absolute; top:0; left:0; right:0; }
.home-brand.is-ready .brand-slides { grid-template-columns:minmax(0,1fr); }
.home-brand.is-ready .brand-slide { grid-area:1 / 1; opacity:0; visibility:hidden; transition:opacity .65s ease, visibility .65s; min-height:clamp(510px,41vw,680px); }
.home-brand.is-ready .brand-slide.is-active { opacity:1; visibility:visible; z-index:1; }
.home-brand.is-ready .brand-copy { padding-block:clamp(120px,12vw,180px) clamp(48px,7vw,100px); }
@media (max-width:760px) {
 .home-brand .brand-photo { width:100%; }
 .home-brand .brand-slide::before { background:linear-gradient(90deg,rgba(9,28,20,.92),rgba(9,28,20,.69)); }
 .home-brand .brand-control-inner { gap:8px; align-items:center; }
 .home-brand .brand-tabs { grid-template-columns:repeat(2,minmax(0,1fr)); }
 .home-brand .brand-tab { min-height:48px; padding:12px 8px; border-bottom:1px solid #ffffff25; }
 .home-brand .brand-toggle { width:42px;height:42px; }
 .home-brand.is-ready .brand-slide { min-height:490px; }
 .home-brand.is-ready .brand-copy { padding-block:100px 36px; }
 .home-brand .brand-copy-inner { gap:15px; }
}
@media (prefers-reduced-motion:reduce) { .home-brand.is-ready .brand-slide { transition:none; } }
"""

HOME_BRAND_JS = """
(() => {
  const figures = [...document.querySelectorAll('.home-credibility-band [data-count]')];
  const band = document.querySelector('.home-credibility-band');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let counted = false;
  function count() {
    if (counted) return;
    counted = true;
    if (reduced.matches) return;
    const start = performance.now(), duration = 1450;
    const items = figures.map(el => ({ el, target:Number(el.dataset.count), suffix:el.dataset.suffix, final:el.textContent }));
    const format = new Intl.NumberFormat('ko-KR');
    function step(now) {
      const progress = Math.min(1, (now-start)/duration);
      const ease = 1 - Math.pow(1-progress,3);
      for (const item of items) item.el.textContent = progress >= 1 || reduced.matches
        ? item.final : format.format(Math.max(1, Math.floor(item.target*ease))) + item.suffix;
      if (progress < 1 && !reduced.matches) requestAnimationFrame(step);
    }
    for (const item of items) item.el.textContent = '1' + item.suffix;
    requestAnimationFrame(step);
  }
  if (band && figures.length && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { observer.disconnect(); count(); }
    }, {threshold:.25});
    observer.observe(band);
  }
  const root = document.querySelector('.home-brand');
  if (!root) return;
  const panels = [...root.querySelectorAll('.brand-slide')], tabs = [...root.querySelectorAll('.brand-tab')];
  const controls = root.querySelector('.brand-controls'), toggle = root.querySelector('.brand-toggle');
  if (panels.length < 2 || panels.length !== tabs.length || !controls || !toggle) return;
  let index = 0, paused = reduced.matches, inView = !('IntersectionObserver' in window), timer;
  function show(next) {
    index = (next + panels.length) % panels.length;
    panels.forEach((panel,i) => {
      panel.classList.toggle('is-active', i === index);
      panel.setAttribute('aria-hidden', String(i !== index));
      panel.inert = i !== index;
      tabs[i].setAttribute('aria-pressed', String(i === index));
    });
  }
  function schedule() {
    clearTimeout(timer);
    // Preserve the tapped button's text node during focus changes (iOS Safari).
    const symbol = paused ? '▶' : 'Ⅱ';
    const label = paused ? '강점 소개 자동 재생' : '강점 소개 자동 전환 일시정지';
    if (toggle.textContent !== symbol) toggle.textContent = symbol;
    if (toggle.getAttribute('aria-label') !== label) toggle.setAttribute('aria-label', label);
    if (!paused && inView && !document.hidden && !root.querySelector('.brand-slide:focus-within'))
      timer = setTimeout(() => {show(index+1);schedule();}, 6500);
  }
  show(0);
  root.classList.add('is-ready');
  controls.hidden = false;
  tabs.forEach((tab,i) => tab.addEventListener('click', () => {show(i);schedule();}));
  function togglePlayback() { paused = !paused; schedule(); }
  // A completed touch activates once, even if WebKit omits its synthesized click.
  // Keep normal mouse/keyboard clicks and ignore dragged/cancelled gestures.
  let touchPress = null, touchActivatedAt = -Infinity;
  toggle.addEventListener('pointerdown', event => {
    if (event.pointerType === 'touch' && event.isPrimary) {
      touchPress = {id:event.pointerId,x:event.clientX,y:event.clientY};
    } else {
      touchPress = null;
      touchActivatedAt = -Infinity;
    }
  });
  toggle.addEventListener('pointercancel', () => {touchPress = null;});
  toggle.addEventListener('pointerup', event => {
    if (!touchPress || event.pointerId !== touchPress.id) return;
    const press = touchPress;
    touchPress = null;
    const rect = toggle.getBoundingClientRect();
    if (Math.hypot(event.clientX-press.x,event.clientY-press.y) > 12 ||
        event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) return;
    touchActivatedAt = performance.now();
    togglePlayback();
  });
  toggle.addEventListener('click', event => {
    if ((event.pointerType === 'touch' || event.detail > 0) &&
        performance.now()-touchActivatedAt < 800) return;
    togglePlayback();
  });
  root.addEventListener('focusin', schedule);
  root.addEventListener('focusout', () => setTimeout(schedule,0));
  document.addEventListener('visibilitychange', schedule);
  if (reduced.addEventListener) reduced.addEventListener('change', () => {paused = reduced.matches;schedule();});
  if ('IntersectionObserver' in window) new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;schedule();
  },{threshold:.20}).observe(root);
  schedule();
})();
"""

def home_brand_showcase(p):
    # Keep the existing six WHY headings and descriptions intact, using existing public case photos.
    groups = [
        ("30년 현장 경험", (0,), "paju-unjeong-warehouse-closure-bulk-waste-clear", 1, "파주 운정 창고 정리"),
        ("현장 분해·수거", (1, 2), "bucheon-villa-5f-no-elevator-whole-house-clear", 1, "부천 5층 빌라 계단 수거"),
        ("예약·무료 견적", (3, 4), "night-event-wreath-same-day-pickup", 0, "성북구 장위동 야간 화환 수거"),
        ("실제 작업 기록", (5,), "gwangjin-gunja-2f-whole-house-clear-6-truckloads", 12, "광진구 군자동 집정리"),
    ]
    if len(C.WHY) != 6 or any(slug not in DETAIL_PHOTOS or len(DETAIL_PHOTOS[slug]) <= photo_i for _, _, slug, photo_i, _ in groups):
        # Preserve all original information even if future content changes.
        why = "".join(f"<div><h3>{e(t)}</h3><p>{e(d)}</p></div>" for t, d in C.WHY)
        return f'<section class="section"><div class="wrap"><div class="sec-head"><h2>강산자원에 맡기는 이유</h2></div><div class="why why-rows">{why}</div></div></section>'
    panels, tabs = [], []
    for i, (label, indices, slug, photo_i, caption) in enumerate(groups):
        photo = DETAIL_PHOTOS[slug][photo_i]
        points = "".join(f'<div class="brand-point"><h3>{e(C.WHY[n][0])}</h3><p>{e(C.WHY[n][1])}</p></div>' for n in indices)
        panels.append(f'<article class="brand-slide" id="brand-slide-{i+1}">{img(p, photo["src"], photo["cap"], photo["w"], photo["h"], cls="brand-photo")}<div class="wrap brand-copy"><div class="brand-copy-inner">{points}<p class="brand-caption"><a href="{rel(p, "cases/detail/" + slug + ".html")}">{e(caption)} 실제 사례 보기 →</a></p></div></div></article>')
        tabs.append(f'<button type="button" class="brand-tab" aria-controls="brand-slide-{i+1}" aria-pressed="false">{e(label)}</button>')
    return f"""<section class="home-brand" aria-labelledby="home-brand-title">
    <div class="wrap brand-heading"><h2 id="home-brand-title">강산자원에 맡기는 이유</h2></div>
    <div class="brand-slides">{"".join(panels)}</div>
    <div class="brand-controls" hidden><div class="wrap brand-control-inner">
      <div class="brand-tabs" role="group" aria-label="강산자원 소개 항목 선택">{"".join(tabs)}</div>
      <button type="button" class="brand-toggle" aria-label="강점 소개 자동 전환 일시정지">Ⅱ</button>
    </div></div>
</section>"""


def home_review_carousel(p):
    # 기존 후기 원문·기존 등록 출처를 그대로 사용한다. 날짜·별점·추가 플랫폼은 추정하지 않는다.
    selected = []
    naver = C.NAVER_REVIEWS
    daangn = C.REVIEWS[:4]
    for i in range(max(len(naver), len(daangn))):
        if i < len(naver):
            selected.append(("naver", "네이버 플레이스 후기", "N", naver[i]))
        if i < len(daangn):
            selected.append(("daangn", "당근 동네업체 후기", "당근", daangn[i]))
    cards = "".join(
        f'<blockquote class="review-card"><div class="review-card-head"><h3>{e(k)}</h3><span class="review-mark {cls}" aria-hidden="true">{mark}</span></div><p>“{e(t)}”</p><footer>{e(source)}</footer></blockquote>'
        for cls, source, mark, (k, t) in selected
    )
    return f"""<section class="section home-review-section" aria-labelledby="home-review-title">
  <div class="wrap">
    <div class="sec-head sec-head-split has-sec-char">{char_img(p, "review", "sec-char")}<h2 id="home-review-title">고객 후기</h2><p>네이버 플레이스와 당근 동네업체에 남겨주신 후기 중 일부입니다. <a href="reviews.html">후기 더 보기</a></p></div>
    <div class="review-toolbar">
      <div class="review-sources">
        <a class="review-source-link" href="{e(B['naver_place'])}" target="_blank" rel="noopener"><span class="review-mark naver" aria-hidden="true">N</span>네이버 플레이스</a>
        <a class="review-source-link" href="{e(B['daangn'])}" target="_blank" rel="noopener"><span class="review-mark daangn" aria-hidden="true">당근</span>당근 동네업체</a>
        <a class="review-source-link" href="{e(B['google_map'])}" target="_blank" rel="noopener"><span class="review-mark google" aria-hidden="true">G</span>구글 지도</a>
      </div>
      <div class="review-actions" hidden>
        <button type="button" data-review-prev aria-label="이전 후기">‹</button>
        <button type="button" data-review-toggle aria-label="후기 자동 이동 일시정지">Ⅱ</button>
        <button type="button" data-review-next aria-label="다음 후기">›</button>
      </div>
    </div>
    <div class="review-track" tabindex="0" role="region" aria-label="고객 후기 목록, 좌우로 스크롤할 수 있습니다">{cards}</div>
  </div>
</section><script>{HOME_REVIEW_JS}</script>"""


def build_home():
    p = "index.html"
    # 블로그에서 자동으로 뽑은 최신 사례를 먼저 보여준다 (글 하나에 한 장씩, 최신순). 없으면 기존 대표 사례.
    latest, seen_posts = [], set()
    for c in sorted((c for c in CASES if c.get("post")), key=lambda c: c["date"], reverse=True):
        if c["post"] not in seen_posts:
            seen_posts.add(c["post"]); latest.append(c)
    hero = latest[0] if latest else CASE["b275"]
    # 최근 사례 순: 블로그 사례와 현장 상세 기록을 날짜로 합쳐 새 사례가 들어오면 홈에 먼저 보인다
    linked = set(CDT.CARD_TO_DETAIL)
    recent = sorted([("case", c) for c in latest if c["id"] not in linked] + [("detail", d) for d in CDT.DETAILS],
                    key=lambda x: x[1]["date"], reverse=True)

    def _pair(kind, x):
        if kind == "case":
            return {"title": x["title"], "before": f"images/cases/{x['id']}-before.jpg", "after": f"images/cases/{x['id']}-after.jpg"}
        ph = DETAIL_PHOTOS[x["slug"]]
        i, j = x.get("cover") or (0, next(k for k, q in enumerate(ph) if q["kind"] == "after"))
        return {"title": x["title"], "before": ph[i]["src"], "after": ph[j]["src"]}
    # Keep the comparison slider limited to genuine before/after pairs.
    hero_recent = [(k, x) for k, x in recent if k == "case" or
                   ({q["kind"] for q in DETAIL_PHOTOS[x["slug"]]} >= {"before", "after"} and
                    (not x.get("cover") or tuple(DETAIL_PHOTOS[x["slug"]][i]["kind"] for i in x["cover"]) == ("before", "after")))]
    hero_picks = [_pair(k, x) for k, x in hero_recent[:6]] or [_pair("case", hero)]
    recent_cards = "".join((case_card(p, x) if k == "case" else detail_card(p, x)) for k, x in recent[:18])
    recent_imgs = [q for pr in hero_picks for q in (pr["before"], pr["after"])]
    svc_items = "".join(
        f'<a class="svc" href="services/{s["slug"]}.html"><h3><small>{i + 1:02d}</small>{e(s["name"])}</h3><p>{e(s["short"])}</p><span class="more">자세히 보기</span></a>'
        for i, s in enumerate(SERVICES))
    home_cases = (latest[1:7] + [CASE[i] for i in ["g000", "g012", "g090", "g109", "g131", "g047"] if i in CASE])[:6]
    cases = "".join(case_card(p, c) for c in home_cases)
    feats = home_features()
    details = "".join(
        f'<article class="feat"><a href="{l}" tabindex="-1" aria-hidden="true"><img src="{th}" alt="{e(t)}" width="1080" height="1080" decoding="async"{" loading=\"lazy\"" if i > 3 else ""}></a>'
        f'<h3><a href="{l}">{e(t)}</a></h3><p>{e(sub)}</p></article>' for i, (l, t, sub, th) in enumerate(feats))
    vehicles = "".join(f'<div class="vehicle"><b>{e(v["name"])}</b><p><strong>주요 작업</strong> {e(v["use"])}</p><p>{e(v["note"])}</p></div>' for v in C.VEHICLES)
    area_rows = "".join(f'<tr><th scope="row"><a href="areas/{k}.html">{e(a["full"])}</a></th><td>{e(", ".join(a["districts"]))}</td></tr>' for k, a in C.AREAS.items())
    item_chips = "".join(f'<li><a href="items/{i["slug"]}.html">{e(i["name"])}</a></li>' for i in ITEMS)
    videos = "".join(insta_card(p, v) for v in INSTA[:12])
    posts = ""  # 2026-11-10: 블로그 글 목록은 홈에 싣지 않음
    index_rows = "".join(
        f'<li><a href="{l}"><img src="{th}" alt="" width="1080" height="1080" decoding="async" loading="lazy"><b>{e(t)}</b><span>{e(sub)}</span></a></li>'
        for l, t, sub, th in feats)
    item_words = "".join(f'<li><a href="items/{i["slug"]}.html">{e(i["name"])}</a></li>' for i in ITEMS)
    svc_rows = "".join(
        f'<li><a href="services/{s["slug"]}.html"><b>{e(s["name"])}</b><span>{e(s["short"])}</span></a></li>' for s in SERVICES)
    main = f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1>옮기기 힘든 짐, <br> 30년 경력 강산자원이 <br> 수거합니다</h1>
      <p class="hero-lead">서울·경기·인천에서 폐기물 수거, 쓰레기집 정리, 실내철거를 합니다.</p>
      <div class="btn-row">{btn_kakao()}{btn_call()}</div>
      <p class="hero-note"><strong>토요일·일요일·공휴일·명절·새벽·야간도 출동 예약 가능</strong><br>사진만 보내시면 견적은 무료입니다.</p>
      {mascot(p)}
    </div>
    {hero_rotator(p, hero_picks)}
  </div>
</section>

<section class="home-credibility-band" aria-label="강산자원 경력과 운영 실적">
  <div class="wrap">
    <dl class="ledger">
      <div><dt>회사 운영</dt><dd data-count="30" data-suffix="년" aria-label="30년">30년</dd></div>
      <div><dt>누적 현장</dt><dd data-count="10000" data-suffix="건 이상" aria-label="10,000건 이상">10,000건 이상</dd></div>
      <div><dt>상담</dt><dd>24시간</dd></div>
      <div><dt>작업</dt><dd>100% 예약제</dd></div>
      <div><dt><a href="price.html">기본 배차비</a></dt><dd>{e(C.PRICE["base"].replace("만원", "만 원"))}</dd></div>
    </dl>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head sec-head-split"><h2>작업 전과 후</h2>
      <p>강산자원이 작업한 현장 사진입니다. <a href="cases/index.html">폐기물·가구 방문수거 공개 기록·사진 카드 {public_record_count()}개</a>을 모아 두었습니다.</p></div>
    <div class="cases-rail rail auto-rail" aria-label="최근 작업 전후 사례, 자동으로 넘어갑니다">{recent_cards}</div>
  </div>
</section>

<section class="home-pickup-stack">
  <div class="wrap hero-grid">
    {home_pickup_nav()}
    <section class="home-pickup-nav home-cost-v2" aria-label="폐기물 수거 비용과 일정">
      <div class="home-pickup-head"><h2>비용과 수거 일정부터 확인하세요</h2></div>
      <div class="hc-quote">
        <a class="hc-price" href="price.html"><span class="hc-label">기본 배차비</span><strong class="hc-number">{e(C.PRICE["base"].replace("만원", "만 원"))}</strong><small>물량과 작업 조건에 따라 최종 견적은 달라집니다.</small></a>
        <a class="hc-price" href="{rel(p, PI.LINKS[0][0])}"><span class="hc-label">{e(PI.LINKS[0][1])}</span><strong class="hc-number">{e(C.PRICE["ton1"].replace("만원", "만 원"))}</strong><small>{e(PI.LINKS[0][2])}</small></a>
        <div class="hc-contact">{char_img(p, "phone")}{btn_kakao(loc="메인 비용·일정")}</div>
      </div>
      <div class="hc-services">{"".join(f'<a class="hc-service" href="{rel(p, l)}"><b>{e(n)}</b><span>{e(d)}</span></a>' for l, n, d in PI.LINKS[1:])}</div>
    </section>
  </div>
</section>

<section class="summary section home-summary-v2" aria-label="강산자원 핵심 요약">
  <div class="wrap">
    <div class="hs-layout">
      <div class="hs-main">
        <h2 class="hs-kicker">한눈에 보기</h2>
        <p class="hs-title">서울·경기·인천<br>폐기물 방문수거</p>
        <div class="hs-copy">
          <p>강산자원은 서울·경기·인천 수도권에서 가구·가전·생활짐을 집 안에서 필요한 경우 분해해 방문수거하는
          <strong>30년 경력 폐기물 수거·실내철거 업체</strong>입니다.</p>
          <p>기본 배차비는 10만 원부터, 1톤 트럭 한 대 분량 기준
          30~40만 원 정도이며, 물량과 작업 조건에 따라 최종 견적은 달라집니다. 상담은 24시간·연중무휴, 실제 작업은 100% 예약제입니다.</p>
          <p>사진과 동네(동까지), 층수, 엘리베이터 유무를 카카오톡 채널 ‘강산자원’ 또는 문자 010-6338-4016으로 보내면 무료로 가견적을 안내합니다.</p>
        </div>
      </div>
      <div class="hs-schedule">
        <div class="hs-schedule-head"><h3>365일, 고객님 일정에 맞춰 폐기물 수거 예약</h3>{char_img(p, "wave")}</div>
        <p><strong>토요일, 일요일, 크리스마스, 설날, 추석 등 명절과 공휴일에도 출동 가능합니다.</strong> 오전 7시·8시 이른 아침, 새벽 출동, 저녁 7시 이후 야간 수거도 예약할 수 있습니다. 희망 날짜와 시간을 알려주시면 함께 조율해 드립니다.</p>
        <p class="hs-cases"><b>실제 작업사례:</b> <a href="cases/detail/paju-unjeong-warehouse-closure-bulk-waste-clear.html">파주 운정 창고 정리 오전 7시 출동</a> · <a href="cases/detail/night-event-wreath-same-day-pickup.html">성북구 장위동 저녁 9시 화환 수거</a> · <a href="estimate.html#booking-options">희망 시간 예약 안내</a></p>
      </div>
    </div>
    <p class="hs-regions"><a href="local/seoul.html">서울 대형폐기물 방문수거</a> · <a href="local/gyeonggi.html">경기도 집정리·가구 수거</a> · <a href="local/incheon.html">인천 가정집 방문수거</a> · <a href="price.html">1톤·소량 폐기물 수거 비용</a> · <a href="estimate.html#booking-options">당일·주말·비대면 수거 예약</a></p>
  </div>
</section>

{faq_carousel(p)}

<section class="section">
  <div class="wrap">
    <h3 class="index-title">현장 기록과 안내 바로가기</h3>
    <ol class="index-list">{index_rows}</ol>
  </div>
</section>

{f'''<section class="section band-2">
  <div class="wrap">
    <div class="sec-head sec-head-split"><h2>현장 영상</h2><p>인스타그램에 올린 작업 영상입니다. <a href="videos.html">영상 더 보기</a></p></div>
    <div class="videos rail auto-rail" aria-label="현장 영상, 자동으로 넘어갑니다">{videos}</div>
  </div>
</section>''' if videos else ''}


<section class="section">
  <div class="wrap">
    <div class="sec-head"><h2>맡기실 수 있는 일</h2>
      <p>가정의 가구 한 점부터 쓰레기집, 상가 폐업 철거, 공사 현장 폐기물까지 <a href="services/index.html">강산자원의 방문수거·철거 서비스 {len(SERVICES)}가지</a>입니다.</p></div>
    <ol class="svc-rows">{svc_rows}</ol>
    <div class="items-block">
      <h3>버리실 물건으로 찾기</h3>
      <p>품목마다 옮기는 방법과 주의할 점이 다릅니다.</p>
      <ul class="word-list">{item_words}</ul>
    </div>
  </div>
</section>

{home_brand_showcase(p)}

<section class="section">
  <div class="wrap split">
    <div>
      <div class="sec-head"><h2>견적부터 마무리까지</h2>
        <p>가격은 작업마다 물량과 현장 조건이 달라 사진을 보고 정합니다. 견적은 무료입니다.</p></div>
      {steps_html(C.PROCESS)}
      <p class="after-link"><a href="price.html">폐기물 수거 비용·기본 배차비 안내</a> · <a href="estimate.html">사진 무료견적과 방문수거 절차</a></p>
    </div>
    <aside class="aside">{cta_card()}<div class="char-duo">{char_img(p, "measure")}{char_img(p, "tools")}{char_img(p, "booking")}</div></aside>
  </div>
</section>

<section class="section">
  <div class="wrap side">
    <div class="sec-head side-head">{char_img(p, "map", "sec-char sec-char-side")}<h2>서울·경기·인천 어디든 출동합니다</h2><p>서울·경기·인천 수도권 전 지역에 출동합니다. 작업은 예약제이며 당일 출동 가능 여부는 그날 일정에 따라 상담으로 안내합니다. <a href="local/index.html">지역별 실제 방문수거 사례와 출동 안내</a></p></div>
    <div class="table-wrap"><table class="area-table"><tbody>{area_rows}</tbody></table></div>
  </div>
</section>

{home_review_carousel(p)}

<section class="section">
  <div class="wrap side">
    <div class="sec-head side-head">{char_img(p, "faq", "sec-char sec-char-side")}<h2>맡기기 전에 많이 묻는 {len(C.ANXIETY_FAQS)}가지</h2><p>비용, 추가 비용, 누가 오는지, 엘리베이터 없는 집까지 먼저 답해 드려요. <a href="faq.html">폐기물 방문수거 비용·예약 FAQ</a></p></div>
    {faq_html(C.ANXIETY_FAQS, open_first=True)}
  </div>
</section>

<section class="section band-2">
  <div class="wrap side">
    <div class="sec-head side-head"><h2 id="booking">예약·일정 질문 {len(C.BOOKING_FAQS)}가지</h2><p>예약제, 명절·공휴일, 새벽·이른 아침·야간 출동, 당일·비대면 수거와 이삿날 일정까지 안내합니다.</p></div>
    {faq_html(C.BOOKING_FAQS)}
  </div>
</section>

<section class="section">
  <div class="wrap side">
    <div class="sec-head side-head"><h2>강산자원은 이런 업체입니다</h2>
      <p>서울·경기·인천 수도권에서 일하는 폐기물 수거·실내철거 전문업체입니다. 가정, 사무실, 상가, 창고의 짐을 분해해 수거하고 쓰레기집 정리부터 철거와 원상복구까지 진행합니다.</p></div>
    {sheet(C.FACTS)}
  </div>
</section>
<script>{HOME_BRAND_JS}</script>
"""
    page(p, "강산자원", "서울·경기·인천 가정집 폐기물·가구 방문수거, 이사 폐기물, 유품정리·실내철거 30년 강산자원. 집 안에서 꺼내 분해해 수거, 사진 무료 견적 010-6338-4016",
         main, head_title=PS.PAGE_TITLE["index.html"],
         ld=[faq_ld(C.ANXIETY_FAQS + C.BOOKING_FAQS), {"@type": "ItemList", "name": "강산자원 현장 기록과 안내",
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": url(l), "name": t, "image": url(th)} for i, (l, t, _, th) in enumerate(feats)]}],
         og_photo=case_photo(hero["id"]), og_sub="수거·실내철거 30년. 사진 무료 견적, 100% 예약제.",
         images=recent_imgs + case_imgs(home_cases))


# ---------------------------------------------------------------- 서비스
def inquiry_strip(path, title, answer, choices=(), photo_cta=False):
    """Short direct answers and contextual links, not a replacement for the original evidence."""
    links = "".join(f'<a class="btn btn-ghost" href="{rel(path, link)}">{e(label)}</a>' for link, label in choices)
    photo = btn_kakao("사진으로 무료 견적 받기", "상단") if photo_cta else ""
    return f"""<section class="wrap inquiry-strip" aria-labelledby="quick-answer">
  <div class="note">
    <h2 id="quick-answer">{e(title)}</h2>
    <p>{e(answer)}</p>
    <div class="btn-row">{photo}{links}</div>
  </div>
</section>"""


STAIR_ROUTE = ("services/stair-carry.html", "빌라 계단 수거와 견적 사진 안내")
ACADEMY_ROUTE = ("services/academy-clearout.html", "철거 없이 학원 집기만 수거")
MOVING_ROUTES = (
    ("services/emigration.html", "출국 전 집 비우기"),
    ("services/studio-moveout.html", "원룸·오피스텔 퇴거 짐 수거"),
)
SCENARIO_QUICK_ANSWER = {
    "studio-moveout": (
        "빌트인 냉장고는 두고 침대와 짐만 수거할 수 있나요?",
        "네. 임대인 옵션인 냉장고·세탁기 등은 남기고 수거하기로 한 침대와 가구·생활짐만 가져갑니다. 실제 여의도 원룸도 냉장고와 바닥 매트를 남겼습니다. 남길 물건, 층수와 퇴실·열쇠 반납 시간을 함께 알려 주세요.",
    ),
    "emigration": (
        "이미 출국했는데 한국 집을 정리할 수 있나요?",
        "출입 권한이 있는 가족이나 대리인을 확인한 뒤, 수거할 물건 목록과 남길 짐을 먼저 합의합니다. 예약한 날 합의된 품목만 반출하고 작업 후 사진으로 확인할 수 있습니다. 해외 이삿짐 포장·운송은 하지 않습니다.",
    ),
    "stair-carry": (
        "엘리베이터 없는 빌라도 집 안에서 수거하나요?",
        "계단으로 안전하게 옮길 수 있는지 먼저 보고, 통째로 돌리기 어려운 가구는 현장 분해를 검토합니다. 물건 전체, 현관, 계단이 꺾이는 곳 사진과 층수를 보내 주세요. 계단 반출이 어렵다면 다른 경로의 가능 여부를 안내합니다.",
    ),
    "academy-clearout": (
        "벽이나 바닥은 건드리지 않고 학원 집기만 가져갈 수 있나요?",
        "네. 책상·의자·사물함 등 이동식 집기만 수거할 수 있어요. 고정 칸막이나 벽면 시설, 바닥재 철거는 범위를 따로 확인합니다. 교실별 집기 수량과 남길 물건을 사진에 표시해 보내 주세요.",
    ),
}


SERVICE_SCENARIO_FEATURES = {
    "office": (
        "사무실 폐업·이전 집기 수거 전후",
        "여의도 사무실에서는 오전 다른 현장을 마친 뒤 당일 오후 2명이 방문해 책상·의자·테이블·쇼케이스 냉장고를 1시간 30분 동안 분해·수거했습니다. 당일 방문 가능 여부와 수거 비용은 일정과 현장 조건에 따라 안내합니다.",
        ("책상·의자·테이블 등 각각의 사진과 수량", "쇼케이스 냉장고 크기, 층수·엘리베이터 유무", "사무실 퇴거 마감일, 건물 반출 가능 시간"),
        ("office-furniture", "fridge"),
    ),
    "studio-moveout": (
        "여의도·염창동 원룸 퇴거 정리 전후",
        "여의도 현장은 바닥 매트와 냉장고는 남기고 침대·의자·봉투 짐을 수거했습니다. 염창동 현장은 주방 식기와 방 수납장, 욕실 물건까지 정리했습니다.",
        ("입주 옵션과 남길 물건을 구분한 사진", "방·주방·욕실에서 가져갈 짐과 큰 품목 사진", "층수·엘리베이터 유무 및 퇴실·열쇠 반납 시간"),
        ("bed-mattress", "storage-furniture", "fridge", "washer"),
    ),
    "stair-carry": (
        "성산동·망원동 빌라와 잠실 학원 계단 반출 전후",
        "성산동의 엘리베이터 없는 2층 빌라에서는 3명이 약 1시간 동안 책상·책장·의자·서랍장·좌탁을 계단으로 반출했습니다. 엘리베이터가 없는 망원동 빌라에서 4명이 약 4시간 동안 방과 계단참, 옥상 창고의 가구와 짐을 옮겼습니다. 잠실 학원에서도 엘리베이터 없이 3명이 가구를 분해하여 계단으로 1톤 트럭 2대 분량을 2시간 30분 동안 수거했습니다. 같은 층이어도 짐 양과 계단 구조에 따라 시간은 달라질 수 있습니다.",
        ("층수와 현관, 계단참, 가장 좁게 꺾이는 구간 사진", "가장 큰 가구·가전의 사진과 대략적인 크기", "차량 정차 위치, 관리실 작업 시간 및 방문 희망일"),
        ("wardrobe", "bed-mattress", "sofa", "storage-furniture", "office-furniture", "fridge", "washer"),
    ),
    "academy-clearout": (
        "잠실 학원 폐업 집기·반포동 학원 사물함 수거 전후",
        "송파구 잠실 학원 폐업 현장에서는 엘리베이터 없이 3명이 학생용 책상·의자·사물함·교구장·소파 등 1톤 트럭 2대 분량을 2시간 30분 동안 분해·계단 반출해 수거했습니다. 서초구 반포동에서는 원목 사물함, 선반, 상자 짐과 소형 냉장고를 수거하고 사용 중인 화이트보드와 책상은 남겼습니다.",
        ("교실·사무실·창고별 사진과 책상·의자·사물함 수량", "남길 집기와 수거할 집기 표시, 고정 시설은 별도 사진", "층수·승강기 유무와 퇴거일·작업 가능 시간"),
        ("office-furniture", "storage-furniture", "fridge"),
    ),
}


# 고객이 실제 문의하는 상황별 방문수거 안내 (기존 페이지와 사례를 유지).
PRIORITY_SERVICES = {
    "moving": ("moving-after", "이사 끝난 뒤 남은 짐과 폐가구도 수거하나요?",
        "이삿짐센터가 떠난 다음 남은 장롱·소파·매트리스·가전, 책과 생활짐을 정리할 수 있습니다. 집 안에 남은 물건과 이미 밖에 놓인 물건을 구분해 사진을 보내 주세요. 집 인도일이나 열쇠 반납일, 층수·엘리베이터 유무를 함께 알려 주시면 방문 범위와 견적을 안내합니다.",
        (("detail/gangnam-nonhyeon-after-move-leftovers", "강남구 논현2동 — 이사 후 1층에 남은 석고보드와 봉투 짐 정리"), ("detail/apartment-move-out-whole-house", "아파트 이사 짐 정리 전후")),
        (("items/books.html","이사 후 책 대량 수거"),("items/wardrobe.html","장롱 해체 수거"),("items/sofa.html","소파 수거"),("items/mattress.html","매트리스 한 장 수거")),
        [("이사 후 짐 몇 점만 남아도 수거하나요?", "네. 버릴 짐의 종류와 수량을 사진으로 보여 주세요. 반출 조건과 기본 배차비를 고려해 개별 견적을 안내합니다. 이삿짐 배송 서비스는 아닙니다.")]),
    "emigration": ("emigration-after", "이민·해외 출국 후 한국에 남은 집 짐정리",
        "이민을 이미 떠난 뒤에도 국내 집에 남겨 버릴 가구·가전·책과 생활짐을 상담합니다. 현장 출입 권한이 있는 가족 또는 대리인, 남길 물건과 버릴 물건의 목록을 사전에 확인합니다. 집 인도일과 방문 가능한 시간, 방별 사진을 보내 주세요. 해외 운송이나 해외 집 정리가 아닌 국내 방문수거입니다.",
        (("detail/yongsan-seobinggo-apartment-emigration-whole-house-clear", "용산구 서빙고로 — 출국 전 집 전체, 5명 약 4시간 작업(실제 사례)"), ("detail/books-stacks-empty-bookcase-clear","영등포구 여의동 — 수백 권 책과 책장 수거(도서 정리 관련 사례)")),
        (("items/books.html","책 대량 수거"),("services/moving.html#moving-after","국내 이사 후 짐 정리")),
        [("해외에 있어도 남은 국내 집 짐을 정리할 수 있나요?", "출입 권한이 있는 대리인과 사전에 수거 목록·남길 물건·방문 시각을 협의합니다. 작업 후 사진 확인을 상담할 수 있습니다. 해외 운송은 하지 않습니다.")]),
    "business": ("interior-leftovers", "인테리어 공사 후 남은 폐기물만 방문수거",
        "공사가 끝나고 이미 떼어 놓은 장판·목재·판재·마대 등 잔재를 정리해야 한다면 현장 사진을 보내 주세요. 마대 내용물과 수량, 긴 자재의 규격, 층수와 화물 엘리베이터, 주차·적재 동선을 확인해 수거 가능 품목과 견적을 별도로 안내합니다. 고정된 시설을 철거하는 일과 이미 나온 폐기물을 수거하는 일은 견적 범위가 다릅니다. 유해물질 등 별도 처리 기준이 필요한 품목은 일반 폐기물과 섞지 말고 먼저 알려 주세요.",
        (("detail/gangnam-office-interior-waste","강남구 사무실 — 마대·관 형태 자재를 내려 차량에 적재한 기록"), ("detail/gangnam-nonhyeon-after-move-leftovers","강남구 논현2동 — 1층에 남겨진 석고보드·봉투 짐 정리")),
        (("services/demolition.html","시설 해체·실내철거 안내"),("column/construction-waste.html","공사 폐기물 종류 및 견적 기준")),
        [("인테리어가 끝난 뒤 마대와 폐목재만 수거할 수 있나요?", "철거 없이 이미 분리된 잔재만 수거하는 견적을 상담합니다. 마대의 개수뿐 아니라 내용물과 무게, 자재 종류, 엘리베이터와 차량 접근 조건에 따라 비용과 가능 여부가 달라집니다.")]),
    "office": ("office-closure", "사무실 폐업 후 책상·의자만 수거할 수 있나요?",
        "네. 사무실 폐업이나 이전 후 회의용 테이블, 사무용 책상·의자·캐비닛처럼 남은 집기만 정리할 수 있습니다. 책상과 의자 각각의 개수, 대형 회의 테이블의 규격과 분리 가능 여부, 건물 층수와 화물 엘리베이터, 관리실 반출 허용 시간을 알려 주세요. 임대 집기와 보관 서류·컴퓨터 저장장치는 미리 구분해 주세요. 집기 수거와 고정 시설 철거·원상복구는 별도 범위입니다.",
        (("detail/" + YEOUIDO_OFFICE_CASE,"영등포구 여의도 — 사무실 폐업 당일 오후 책상·의자·쇼케이스 냉장고 수거"),("detail/office-desk-chair-monitor-clear","강남구 도곡동 — 이전 전 책상·의자·모니터와 수납장 정리"),("detail/office-desks-chairs-cables-clear","서초구 양재동 — 책상·의자·전선 등 사무실 집기 정리"),("detail/jongno-office-closure-warehouse-mixed-waste-pickup","종로구 — 실제 폐업 후 창고 폐목재·철제 프레임·상자 수거")),
        (("items/office-furniture.html","사무실 책상·의자 수거 견적"),("items/books.html","사무실 책·서류 묶음 수거"),("services/store.html","고정 시설 철거·원상복구 범위")),
        [("폐업 후 책상 10개와 의자 20개처럼 수량이 많으면 어떻게 견적을 받나요?", "책상·의자를 각각 세어 전체 사진과 대표 제품 사진을 보내 주세요. 정확한 규격, 통로와 화물 엘리베이터, 건물 반출 시간대에 따라 방문 가능 여부와 비용을 안내합니다. 수량만으로 고정 가격을 정하지 않습니다.")]),
}

def priority_service_html(path, slug):
    if slug not in PRIORITY_SERVICES:
        return ""
    anchor, title, answer, records, links, _ = PRIORITY_SERVICES[slug]
    case_links = "".join(f'<li><a href="{rel(path, specific_case_url(key))}">{e(label)}</a></li>' for key, label in records)
    related = " · ".join(f'<a href="{rel(path,dest)}">{e(label)}</a>' for dest,label in links)
    return f'<section aria-labelledby="{anchor}"><h2 id="{anchor}">{e(title)}</h2><p>{e(answer)}</p><h3>실제 작업 기록</h3><ul>{case_links}</ul><p>{related}</p><p><a href="{rel(path,"estimate.html")}">사진 무료 견적과 예약 방법</a></p></section>'


def build_services():
    p = "services/index.html"
    items = "".join(
        f'<a class="svc" href="{s["slug"]}.html"><h3><small>{i + 1:02d}</small>{e(s["name"])}</h3><p>{e(s["short"])}</p><span class="more">자세히 보기</span></a>'
        for i, s in enumerate(SERVICES))
    page(p, "서비스 안내", f"강산자원 서비스 {len(SERVICES)}가지: " + ", ".join(s["name"] for s in SERVICES) + ".",
         f'<section class="section"><div class="wrap"><div class="svc-grid">{items}</div></div></section>',
         head("서비스 안내", "가구 한 점부터 쓰레기집, 상가 폐업 철거, 공사 현장 폐기물까지 강산자원이 처리하는 일입니다."),
         crumbs=[(p, "서비스")], og_sub="가정·사무실·상가·사업장 폐기물, 쓰레기집, 철거까지",
         ld=[{"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["name"], "url": url(f"services/{s['slug']}.html")} for i, s in enumerate(SERVICES)]}])

    for s in SERVICES:
        p = f"services/{s['slug']}.html"
        cs = cases_for_service(s["slug"], 6)
        intro = "".join(f"<p>{e(t)}</p>" for t in s["intro"])
        chips = "".join(f"<li>{e(t)}</li>" for t in s["items"])
        sits = "".join(f"<li>{e(t)}</li>" for t in s["situations"])
        notes = "".join(f"<div><h3>{e(t)}</h3><p>{e(d)}</p></div>" for t, d in s["notes"])
        selfs = "".join(f"<div><h3>{e(t)}</h3><p>{e(d)}</p></div>" for t, d in s.get("self", []))
        faqs = s["faqs"] + s["more_faqs"]
        if s["slug"] == "academy-clearout":
            faqs = [("학원 수업이 끝난 저녁이나 공휴일 밤에도 책상·의자를 수거하나요?", "네. 저녁이나 공휴일 밤에도 학원 책상·의자·사물함 수거를 예약할 수 있습니다. 당일 예약은 해당 지역 배차와 건물 출입 시간이 맞으면 가능합니다. 수업 종료 시간과 희망 방문 시간, 짐 사진, 층수와 엘리베이터 유무를 알려 주세요.")] + faqs
        rel_items = [i for i in ITEMS if i["service"] == s["slug"]]
        guides = [g for g in GUIDES if s["slug"] in g["related"]]
        others = "".join(f'<li><a href="{o["slug"]}.html">{e(o["name"])}</a></li>' for o in SERVICES if o is not s)
        summary = f"강산자원은 서울·경기·인천에서 {s['name']} 작업을 합니다. {s['short']} 사진을 보내주시면 무료로 견적을 안내하고 작업은 예약한 날짜에 진행합니다."
        sd = details_where(lambda d: s["slug"] == d["service"] or s["slug"] in d["services"])
        featured = early_pick(s["slug"], sd)
        sd = [d for d in sd if d not in featured]
        early = early_case_panel(
            p, featured,
            title="집 안에서 분해해 가져가는 가구 방문수거",
            intro="장롱·침대·소파를 직접 1층에 내놓기 어려우면 집 안에서 꺼내 반출하는 작업을 상담해 드립니다. 엘리베이터가 없는 빌라도 계단 폭과 가구 크기를 보고 가능 여부를 안내합니다.",
            checks=("버릴 물건 전체 사진과 장롱·침대·소파처럼 큰 가구의 사진", "동네·층수·엘리베이터 유무, 가능하면 현관과 계단 사진", "희망 날짜와 분해가 필요한 가구"),
        )
        context_link = link_cards(p, [MATTRESS_LINK]) if s["slug"] == "small" else ""
        if s["slug"] == "moving":
            context_link = '<p>출국 전후라면 <a href="emigration.html">이민 전후 국내 집 정리</a>, 원룸 계약 종료가 다가오면 <a href="studio-moveout.html">원룸·오피스텔 퇴거 짐 수거</a>를 확인하세요.</p>'
        if s["slug"] == "household":
            context_link = '<p>승강기가 없거나 가구가 들어가지 않나요? <a href="stair-carry.html">빌라 계단 수거와 실제 작업 전후 사진</a>을 확인하세요.</p>'
        if s["slug"] in ("store", "office"):
            context_link = '<p>학원을 비우시나요? <a href="academy-clearout.html">학원 폐업·이전 집기 수거</a>에서 철거와 집기 수거의 범위를 비교해 보세요.</p>'
        if feature := SERVICE_SCENARIO_FEATURES.get(s["slug"]):
            title, explanation, checks, item_slugs = feature
            early = early_case_panel(p, featured, title=title, intro=explanation, checks=checks)
            rel_items = [i for i in ITEMS if i["slug"] in item_slugs]
        if s["slug"] == "emigration":
            summary = "이민이나 해외 발령 전후, 국내 집에 남겨 버릴 가구·가전과 생활짐을 서울·경기·인천에서 방문 수거합니다. 해외 이삿짐 운송은 하지 않으며, 짐 사진과 퇴거 일정을 받으면 방문 가능 여부와 견적을 안내합니다."
            context_link = '<p>국내 이사나 일반 퇴거라면 <a href="moving.html">이사 짐 수거 안내</a>를 확인하세요.</p>'
            early = early_case_panel(
                p, featured,
                title="용산 서빙고로 이민 전 집 전체 정리",
                intro="해외 이사를 앞두고 가구·가전·생활짐을 수거한 실제 현장입니다. 엘리베이터에 들어가지 않던 소파는 현장에서 분해해 반출했습니다. 5명이 약 4시간 작업한 사례로, 다른 현장의 소요 시간은 물량과 동선에 따라 달라집니다.",
                checks=("동네·층수·엘리베이터 유무, 가장 큰 가구와 출입 동선 사진", "남길 물건을 구분한 방별 사진과 수거 희망 품목", "해외 포장일·출국일·집 인도일, 대리인 확인이 필요한지"),
            )
            rel_items = [i for i in ITEMS if i["slug"] in ("wardrobe", "storage-furniture", "sofa", "fridge", "washer")]
        quick = ""
        office_examples = ""
        if s["slug"] == "moving":
            quick = inquiry_strip(p, "서울·경기·인천 이사 후 남은 짐도 방문수거하나요?",
                                  "이사가 끝나고 집에 버릴 장롱·소파·가전·책과 봉투 짐이 남으면 집 안에서 필요한 분해와 수거를 상담합니다. 이삿짐센터가 이미 1층에 내려놓은 짐인지, 실내에 남은 짐인지 먼저 구분해 주세요. 열쇠 반납·집 인도 시간, 남길 물건을 알려 주시면 사진으로 무료 견적을 안내합니다.",
                                  (("cases/detail/apartment-move-out-whole-house.html", "은평구 수색동 이사 후 집정리"),
                                   ("cases/detail/gangnam-nonhyeon-after-move-leftovers.html", "논현2동 1층에 남은 이사 짐"), *MOVING_ROUTES))
        elif s["slug"] == "household":
            quick = inquiry_strip(
                p, "집 안에서 대형폐기물·가구·가전을 꺼내 수거해 주나요?",
                "네. 강산자원은 냉장고·세탁기 같은 가전, 장롱·소파 같은 가구, 주방용품·생활 잡동사니까지 예약한 날 한 번에 방문 수거합니다. 직접 밖에 내놓지 않으셔도 됩니다. 수거할 물건 전체 사진과 동네, 층수, 엘리베이터 유무를 보내주시면 수거 범위와 비용을 안내해 드립니다.",
                (("cases/detail/gangdong-amsa-fridge-washer-wardrobe-clear.html", "가구·가전·생활용품을 함께 수거한 암사동 사례"), ("column/cost-company.html", "직접 신고 배출과 방문수거 비교"), ("price.html", "견적 포함 범위와 비용")),
                photo_cta=True,
            )
        elif s["slug"] == "office":
            quick = inquiry_strip(
                p, "사무실 폐업·이전 때 박스와 잔짐만 남아도 수거하나요?",
                "네. 종이·플라스틱이 섞인 박스, 책과 파일철, 전선, 문구류와 소형 사무용품처럼 여러 종류가 섞여 있어도 방문 수거할 수 있습니다. 남은 책상·의자·캐비닛도 같이 맡기실 수 있습니다.",
                (("column/office.html", "사무실 폐기물 작업 범위와 실제 사례"),),
                photo_cta=True,
            )
            office_case_topics = (
                (GWANGHWAMUN_BOOKS_CASE, "광화문 사무실 책·박스와 잔짐 대량 수거", "종로구 광화문 · 약 2톤 분량, 두 차례 적재 및 총 3시간"),
                ("office-corridor-books-documents", "책·서류·상자가 남은 사무실", "서초구 서초동 · 책, 서류 묶음, 상자와 바구니를 수거한 전후 사진"),
                ("mapo-hongdae-office-planter-chair-pickup", "화분과 고장 난 의자만", "마포구 홍대 · 흙이 담긴 화분과 의자 수거, 1명 · 1시간 이내"),
                ("jongno-office-closure-warehouse-mixed-waste-pickup", "박스와 큰 짐이 섞인 창고", "종로구 · 사무실 폐업 후 창고 정리, 2명 · 1시간 30분"),
            )
            by_slug = {d["slug"]: d for d in CDT.DETAILS}
            cards = "".join(detail_card(p, dict(by_slug[slug], title=label, summary=detail))
                            for slug, label, detail in office_case_topics if slug in by_slug)
            office_examples = f"""<section class="section" aria-labelledby="office-case-choices"><div class="wrap">
  <div class="section-head"><h2 id="office-case-choices">우리 사무실과 비슷한 수거 사례</h2>
  <p>가져갈 물건을 기준으로 비슷한 현장의 작업 전후를 바로 확인하세요.</p></div>
  <div class="cases">{cards}</div>
</div></section>""" if cards else ""
        elif answer := SCENARIO_QUICK_ANSWER.get(s["slug"]):
            quick = inquiry_strip(p, *answer, photo_cta=True)
        pickup_faqs = {
            "household": [
                ("이사 전에 소파, 키큰장, TV, TV장, 화장대, 와인셀러, 전신거울, 전자레인지를 다 가져가 주나요?", "네. 소파, 키 큰 수납장(키큰장), TV, TV장, 화장대, 와인셀러(와인냉장고), 전신거울, 전자레인지 모두 한 번에 수거할 수 있습니다. 벽걸이 TV나 고정된 거울·수납장은 고정 상태도 사진으로 보여 주세요."),
                ("프레임은 두고 싱글·슈퍼싱글 매트리스 한 장만 버릴 수 있나요?", "네. 침대 프레임은 그대로 두고 매트리스 한 장만 수거할 수 있습니다. 크기와 사진, 지역·층수·엘리베이터 유무를 알려 주시면 비용을 안내합니다."),
            ],
            "moving": [("이삿짐은 남기고 버릴 가구·가전만 가져갈 수 있나요?", "네. 소파·키큰장·TV장·화장대·전신거울과 TV·와인셀러·전자레인지를 한 번에 수거할 수 있습니다. 가져갈 이삿짐과 버릴 물건만 구분해 주세요.")],
            "appliances": [("TV·와인셀러·전자레인지도 가구와 같이 수거하나요?", "네. TV·와인셀러(와인냉장고)·전자레인지와 소파·TV장·화장대 같은 가구를 한 번에 맡기실 수 있습니다. 벽걸이·빌트인 제품은 설치 상태가 보이는 사진도 보내 주세요.")],
            "office": [("사무실 폐업 때 박스·종이·플라스틱·사무용품도 수거하나요?", "네. 종이와 플라스틱이 담긴 박스, 빈 상자, 문구류·파일철 등 사무용품을 수거합니다. 책상·의자·캐비닛이 함께 있으면 같이 맡기실 수 있고, 사무 가구 없이 박스만 있어도 견적을 안내합니다. 예를 들어 박스가 20개 정도라면 상자 전체와 내용물 사진, 크기, 층수와 엘리베이터 유무를 보내 주세요. 개인정보가 있는 문서와 저장장치는 미리 따로 챙겨 주세요.")],
        }.get(s["slug"], [])
        if s["slug"] == "office":
            pickup_faqs = [
                ("여의도 사무실 폐업 당일에도 책상과 의자를 수거할 수 있나요?", "여의도에서는 당일 요청받아 오전 기존 현장 이후 오후에 2명이 방문하여 1시간 30분 동안 수거한 실제 사례가 있습니다. 당일 방문 가능 여부는 예약 상황과 건물 반출 가능 시간에 따라 안내합니다."),
                ("사무용 가구와 업소용 쇼케이스 냉장고도 한꺼번에 수거하나요?", "네. 사무용 책상·의자와 회의용 테이블, 유리문 쇼케이스 냉장고를 함께 수거한 여의도 사례가 있습니다. 냉장고의 크기와 집기 수량, 층수·엘리베이터 유무를 보내 주시면 무료 견적을 안내합니다."),
            ] + pickup_faqs
        faqs = PRIORITY_SERVICES.get(s["slug"], ("", "", "", (), (), []))[-1] + pickup_faqs + faqs
        pickup_links = {
            "household": (("items/storage-furniture.html", "키큰장·TV장·화장대·전신거울"), ("items/mattress.html", "프레임 없이 매트리스 한 장 수거"), ("cases/detail/gangdong-amsa-fridge-washer-wardrobe-clear.html", "실제 가구·가전 혼합 수거 전후")),
            "office": (("items/office-furniture.html", "사무 가구·박스·사무용품 수거 안내"), ("column/office.html", "사무실 정리·비용·현장 사례")),
            "moving": (("services/household.html#pickup-faq", "한 번에 수거할 수 있는 품목 확인"),),
            "appliances": (("services/household.html#pickup-faq", "가구·가전 일괄 수거 품목 확인"),),
        }.get(s["slug"], [])
        if s["slug"] in ("estate", "moving", "stair-carry", "household", "appliances", "emigration"):
            pickup_links = list(pickup_links) + [("cases/detail/gwangjin-gunja-2f-whole-house-clear-6-truckloads.html", "광진구 군자동 집 전체 정리 · 1톤 트럭 6대 분량 실제 수거 사례")]
        pickup_link_html = ''.join(f'<p><a href="{rel(p, dest.split("#")[0])}{("#" + dest.split("#")[1]) if "#" in dest else ""}">{e(label)}</a></p>' for dest, label in pickup_links)
        office_quote = ""
        if s["slug"] == "office":
            office_quote = f"""<h2 id="office-box-quote">사무실 폐기물 견적은 사진을 어떻게 보내면 되나요?</h2>
      <ul class="checklist">
        <li>버릴 물건을 모아 찍은 전체 사진과 박스·봉투의 대략적인 개수와 크기</li>
        <li>내용물이 보이는 대표 사진 몇 장: 종이·파일철, 플라스틱, 전선, 소형 사무용품 등</li>
        <li>층수, 화물 엘리베이터나 계단, 차량 정차 가능 여부, 반출 가능한 시간</li>
      </ul>
      <p>예를 들어 박스가 20개 정도라면 개수만으로 금액을 정하기보다 박스 크기·내용물·반출 동선을 함께 확인합니다. 고객 정보가 있는 문서와 저장장치는 미리 따로 빼 두시고, 임대 장비는 반납 대상인지 확인해 주세요. <a href="{rel(p, 'estimate.html')}#cost">견적 기준 보기</a></p>
      <p><strong>실제 수거 사례:</strong> 사무실 복도에 쌓인 책과 서류 봉투 묶음, 상자, 플라스틱 바구니를 정리했습니다. <a href="{rel(p, 'cases/detail/office-corridor-books-documents.html')}">책·서류·상자 수거 전후 사진 보기</a></p>"""
        main = f"""
{quick}{office_examples}{early}<section class="section">
  <div class="wrap split">
    <article class="prose">
      <p class="note"><strong>요약</strong> {e(summary)}</p>
      {priority_service_html(p, s["slug"])}
      <h2>이런 경우라면 맡겨주세요</h2>
      <ul class="checklist">{sits}</ul>
      <h2>{e(s['name'])}, 왜 어려울까요</h2>
      {intro}
      {context_link}
      {office_quote}
      <h2>이런 물건을 수거합니다</h2>
      <ul class="chips">{chips}</ul>
      {f'<h2>맡기기 전에 직접 하실 수 있는 준비</h2><div class="why why-2">{selfs}</div>' if selfs else ''}
      {f'<h2>강산자원은 이렇게 진행합니다</h2>{steps_html(s["approach"])}' if s.get("approach") else ''}
      <h2>작업 전에 알아두시면 좋은 점</h2>
      <div class="why why-2">{notes}</div>
      <h2>비용 안내</h2>
      <p>{e(s['name'])} 비용은 물량, 품목, 층수와 엘리베이터 유무, 분해·철거 여부, 차량 정차 위치와 반출 동선에 따라 달라집니다. {'' if s['slug'] in ('demolition', 'store', 'emigration', 'studio-moveout', 'stair-carry', 'academy-clearout') else '폐기물 수거는 기본 배차비 10만원부터, 1톤 트럭 한 대 분량 기준 30~40만원 정도입니다. '}현장 사진으로 무료 가견적을 드리고, 현장 확인 후 실견적을 확정합니다. <a href="../price.html">비용 기준 보기</a>. <a href="../estimate.html#cost">비용이 정해지는 기준</a>과 <a href="../estimate.html#process">단계별 진행 절차</a>를 참고해 주세요.</p>
    </article>
    <aside class="aside">
      {cta_card()}
      <div class="note"><strong>다른 서비스</strong><ul>{others}</ul></div>
    </aside>
  </div>
</section>
{f'''<section class="section band"><div class="wrap"><div class="section-head"><h2>{e(s['name'])} 현장 상세 기록</h2><p>요청 내용, 현장 조건, 작업 과정과 완료 범위까지 정리한 사례입니다.</p></div><div class="cases">{"".join(detail_card(p, d) for d in sd)}</div></div></section>''' if sd else ''}
{f'''<section class="section band"><div class="wrap"><div class="section-head"><h2>{e(s['name'])} 작업사례</h2><p>강산자원이 작업한 현장의 전후 사진입니다.</p></div><div class="cases">{"".join(case_card(p, c) for c in cs)}</div></div></section>''' if cs else ''}
<section class="section"><div class="wrap"><div class="section-head"><h2 id="pickup-faq">{e(s['name'])} 자주 묻는 질문</h2></div>{faq_html(faqs, open_first=True)}{pickup_link_html}</div></section>
{f'<section class="section band"><div class="wrap"><div class="section-head"><h2>관련 품목</h2></div>{link_cards(p, [(f"items/{i['slug']}.html", i["name"], i["sub"]) for i in rel_items])}</div></section>' if rel_items else ''}
{f'<section class="section"><div class="wrap"><div class="section-head"><h2>함께 읽으면 좋은 글</h2></div>{link_cards(p, [(f"guide/{g['slug']}.html", g["title"], g["desc"]) for g in guides])}</div></section>' if guides else ''}
"""
        featured_photo = None
        featured_pair = None
        if featured:
            lead = featured[0]
            featured_photo = DETAIL_PHOTOS[lead["slug"]][lead.get("cover", (0, 0))[0]]["src"]
            if s["slug"] in SERVICE_PAIR_REFRESH:
                candidate = detail_pair(lead)
                if candidate[2] == ("작업 전", "작업 후") and all(os.path.isfile(x) for x in candidate[:2]):
                    featured_pair = candidate
        if s["slug"] in SERVICE_PAIR_REFRESH and not featured_pair:
            raise ValueError(f"Missing verified service before/after pair: {s['slug']}")
        photos = case_imgs(cs) or ([featured_photo] if featured_photo else [])
        desc = f"{s['name']}, 30년 경력 강산자원. {SVC_SUB[s['slug']]}. 서울·경기·인천 출동, 사진 무료 견적 010-6338-4016"
        ld = [{"@type": "Service", "name": s["name"], "serviceType": s["name"], "description": s["short"] + " " + " ".join(s["intro"]),
               "provider": {"@id": url("index.html") + "#business"},
               "areaServed": [{"@type": "AdministrativeArea", "name": n} for n in ("서울특별시", "경기도", "인천광역시")],
               "image": [url(x) for x in (case_imgs(cs[:2]) or photos)],
               "offers": {"@type": "Offer", "description": "현장 사진을 보고 견적 안내 (견적은 무료, 작업 비용은 견적으로 안내)"}}, faq_ld(faqs)]
        page(p, s["name"], desc, main, head(s["name"], s["short"], "서비스"),
             crumbs=[("services/index.html", "서비스"), (p, s["name"])], ld=ld,
             og_photo=featured_pair or (case_photo(cs[0]["id"]) if cs else featured_photo), og_sub=SVC_SUB[s["slug"]] + " · 사진 무료 견적",
             images=photos, head_title=SVC_TITLE.get(s["slug"]))


# ---------------------------------------------------------------- 품목별
ITEM_FEATURE = {
    "sofa": ("집 안에서 안마의자를 분해해 수거한 현장", "eunpyeong-sinsa-massage-chair-disassembly-pickup",),
    "bed-mattress": ("매트리스와 남은 가구를 함께 수거한 현장", "eunpyeong-galhyeon-household-mattress-furniture",),
    "office-furniture": ("가정·사무실·학원 책상·의자·테이블 수거 전후", YEOUIDO_OFFICE_CASE, SEONGSAN_VILLA_CASE, JAMSIL_ACADEMY_CASE, "mapo-hongdae-office-planter-chair-pickup",),
    "storage-furniture": ("성산동 빌라 책장·서랍장과 잠실 학원 사물함 수거 현장", SEONGSAN_VILLA_CASE, JAMSIL_ACADEMY_CASE,),
    "fridge": ("쇼케이스 냉장고와 가정용 냉장고 실제 수거 현장", YEOUIDO_OFFICE_CASE, "gwanak-nakseongdae-fridge-washer-water-purifier-pickup", "gangdong-amsa-fridge-washer-wardrobe-clear",),
    "washer": ("세탁기와 다른 가전을 함께 수거한 현장", "gwanak-nakseongdae-fridge-washer-water-purifier-pickup", "gangdong-amsa-fridge-washer-wardrobe-clear",),
    "plants": ("흙이 든 도자기 화분과 행사 화환 수거 현장", "mapo-hongdae-office-planter-chair-pickup", "night-event-wreath-same-day-pickup",),
    "pallet-wood": ("창고 목재·깔판과 잔짐을 함께 수거한 현장", "jongno-office-closure-warehouse-mixed-waste-pickup",),
}


def pickup_topic_links(path, *, item=None, column=None, case=None):
    selected = [x for x in PU.TOPICS if (item is not None and x[0] == item)
                or (column is not None and x[-1] == column)
                or (case is not None and any(k == case for k, _ in x[6]))]
    if not selected:
        return ""
    return '<ul class="checklist">' + "".join(
        f'<li><a href="{rel(path, f"items/{t[0]}.html")}#{t[1]}">{e(t[2])}</a></li>' for t in selected) + "</ul>"


def specific_photo_cards(path, records):
    cards = []
    for key, label in records:
        typ, slug = key.split("/", 1)
        if typ == "detail":
            card = detail_card(path, CDT.DETAIL[slug], jump_anchor=False)
        elif typ == "instagram":
            card = insta_case_card(path, next(c for c in IC.INSTA_CASES if c["slug"] == slug))
        elif typ == "photo" and slug in CASE:
            card = case_card(path, CASE[slug])
        else:
            continue
        cards.append(f'<div><p class="muted">{e(label)}</p>{card}</div>')
    return '<div class="cases">' + "".join(cards) + '</div>' if cards else ""


def pickup_item_sections(path, item):
    """실제 기록 경로가 존재하는 경우만 품목 상세 링크에 노출."""
    out, faqs = [], []
    valid = {f"detail/{d['slug']}" for d in CDT.DETAILS} | {f"instagram/{c['slug']}" for c in IC.INSTA_CASES}
    group = [x for x in PU.TOPICS if x[0] == item]
    if not group:
        return "", []
    for _, anchor, title, method, cost, photos, records, questions, column in group:
        refs = [(k, label) for k, label in records if k in valid]
        if len(refs) != len(records):
            raise ValueError(f"Unknown pickup case: {anchor}")
        questions = list(questions)
        if anchor == "massage-chair":
            questions.insert(0, ("안마의자 수거·처리는 얼마부터인가요?", MASSAGE_CHAIR_PRICE))
        faqs.extend(questions)
        source = (f'<p class="muted">공식 안내: <a href="{PU.FREE_ITEMS}" target="_blank" rel="noopener">무상수거 대상 품목</a> · <a href="{PU.FREE_APPLIANCE}" target="_blank" rel="noopener">이용 조건</a>. 신청 전 최신 기준을 확인하세요.</p>'
                  if anchor in ("massage-chair", "oversized-fridge", "aircon-outdoor-unit", "treadmill") else "")
        recs = "".join(f'<li><a href="{rel(path, f"cases/{k}.html")}">{e(label)}</a></li>' for k, label in refs)
        out.append(f"""<section aria-labelledby="{anchor}">
        <h2 id="{anchor}">{e(title)}</h2>
        <h3>직접 배출과 방문수거 비교</h3><p>{e(method)}</p>{source}
        <h3>견적을 정하는 조건</h3><p>{e(cost)}</p>
        <p>{e(MASSAGE_CHAIR_PRICE) if anchor == "massage-chair" else "기본 배차비는 10만원부터이며, 품목 정액표가 아닙니다. 최종 견적은 현장 확인 후 확정합니다."} <a href="{rel(path, "price.html")}">폐기물 수거 비용 기준</a></p>
        <h3>실제 작업 기록</h3>{specific_photo_cards(path, refs)}{"".join(record_photo_card(path, r) for r in RECORDS if r["id"] == "224476829356") if anchor == "motion-bed" else ""}<ul>{recs}</ul>
        <h3>이 품목을 버릴 때 자주 묻는 질문</h3>{faq_html(questions)}
        <h3>사진 무료견적 준비</h3><p>준비할 사진: {e(photos)}. 여러 물건이라면 각각 한 장씩, 동네·층수·엘리베이터 유무와 희망 일정을 함께 알려 주세요.</p>
        <p><a href="{rel(path, "estimate.html")}">사진 무료견적 및 예약 방법</a> · <a href="{rel(path, f"column/{column}.html")}">관련 폐기 방법 칼럼</a></p>
        </section>""")
    return '<nav aria-label="품목별 상세 안내">' + pickup_topic_links(path, item=item) + '</nav>' + "".join(out), faqs


def specific_case_url(key):
    typ, slug = key.split("/", 1)
    if typ == "detail" and slug in CDT.DETAIL:
        return f"cases/detail/{slug}.html"
    if typ == "instagram" and any(d["slug"] == slug for d in IC.INSTA_CASES):
        return f"cases/instagram/{slug}.html"
    if typ == "photo" and slug in CASE:
        return f"cases/{CASE[slug]['cat']}.html#case-{slug}"
    raise ValueError(f"Unknown specific pickup case: {key}")


def detailed_item_links(path, *, item=None, case=None):
    rows = [x for x in PD.EXTRA if (item is not None and x[0] == item)
            or (case is not None and any(k == case for k, _ in x[5]))]
    return ("<ul class='checklist'>" + "".join(
        f'<li><a href="{rel(path, f"items/{x[0]}.html")}#{x[1]}">{e(x[2])}</a></li>' for x in rows) + "</ul>") if rows else ""


def detailed_item_sections(path, item):
    """기존 품목 페이지에서 고객 질문별로 짧은 안내를 묶는다. 새 지역·복제 URL 없음."""
    rows = [x for x in PD.EXTRA if x[0] == item]
    if not rows:
        return "", []
    sections, faqs = [], []
    for _, anchor, title, answer, photos, records, faq in rows:
        refs = " · ".join(f'<a href="{rel(path, specific_case_url(k))}">{e(label)}</a>' for k, label in records)
        source = (f'<p class="muted">폐가전 무상수거: <a href="{PU.FREE_ITEMS}" target="_blank" rel="noopener">대상 품목</a> · <a href="{PU.FREE_APPLIANCE}" target="_blank" rel="noopener">이용 조건</a></p>'
                  if anchor in {"drum-washer", "top-load-washer", "dryer", "kimchi-fridge"} else "")
        faqs.append(faq)
        sections.append(f'<h3 id="{anchor}">{e(title)}</h3><p>{e(answer)}</p><p><b>사진 견적:</b> {e(photos)}.</p><p><b>실제 기록:</b> {refs}</p>{specific_photo_cards(path, records)}{source}{faq_html([faq])}')
    return (f'<h2 id="specific-items">세부 품목별 수거 방법과 견적 기준</h2><p>직접 배출할 수 있다면 관할 지자체의 품목·수수료·배출 장소를 먼저 확인하세요. 방문수거는 기본 배차비 10만원부터이며 아래 품목별 조건에 따라 별도 견적을 안내합니다. 사진과 함께 동네·층수·엘리베이터 유무를 알려 주세요.</p>'
            + detailed_item_links(path, item=item) + "".join(sections) + f'<p><a href="{rel(path, "price.html")}">비용 기준</a> · <a href="{rel(path, "estimate.html")}">사진 무료견적</a></p>'), faqs


MATTRESS_LINK = ("items/mattress.html", "매트리스 한 장 방문수거", "프레임은 남기고 싱글·슈퍼싱글·퀸·킹 매트리스만 정리하는 경우")


def confirmed_item_links(path, tags):
    links = [(f"items/{i['slug']}.html", i["name"], i["sub"]) for i in ITEMS if i["slug"] in tags]
    links += [x for x in [MATTRESS_LINK, *PRIORITY_ITEM_LINKS] if x[0].split("/")[-1][:-5] in tags]
    return links


def item_photo_matches(slug):
    details = details_where(lambda d: slug in CIX.detail_items(d))
    cards = [c for c in CASES if slug in CIX.photo_items(c["id"]) and c["id"] not in CDT.CARD_TO_DETAIL]
    insta = [c for c in IC.INSTA_CASES if slug in CIX.detail_items(c)]
    return details, cards, insta


def record_item_panel(path, slug):
    records = [r for r in RECORDS if slug in CIX.RECORD_ITEMS.get(r["id"], ("",))[0].split()]
    return f'<h2>관련 현장 사진 기록</h2><div class="cases">{"".join(record_photo_card(path, r) for r in records)}</div>' if records else ""


def record_photo_card(path, r):
    tags, first, second, label = CIX.RECORD_ITEMS[r["id"]]
    # If a source image has vanished, retain the original post card, not a substituted comparison.
    if first not in r["sizes"] or (second and second not in r["sizes"]):
        return record_card(path, r)
    href = rel(path, f"cases/record/{r['id']}.html")
    photographs = [(first, label)] + ([(second, "작업 후")] if second else [])
    figures = "".join(f'<figure><a href="{href}">{img(path, "images/record/" + name, r["title"] + " " + caption, *r["sizes"][name])}</a><figcaption>{caption}</figcaption></figure>' for name, caption in photographs)
    return f'<article class="case"><div class="{"case-pair" if second else "case-single"}">{figures}</div><h3><a href="{href}">{e(r["title"])}</a></h3><span class="tag">현장 사진 기록</span></article>'


def instagram_item_panel(path, cases):
    return (f'<h2>인스타그램 현장 기록</h2><div class="cases">{"".join(insta_case_card(path, c) for c in cases)}</div>' if cases else "")


def build_mattress():
    p = "items/mattress.html"
    title = "매트리스 한 장 방문수거·폐기 비용"
    lead = "서울·경기·인천 매트리스 방문수거의 기본 배차비는 10만원부터입니다. 싱글·슈퍼싱글은 물론 퀸·킹·라지킹 한 장도 프레임을 남긴 채 상담할 수 있습니다. 규격·두께·층수·계단 및 승강기 조건에 따라 사진으로 개별 무료견적을 안내하며 고정 가격표는 아닙니다."
    faq = [
        ("매트리스 한 장만 방문수거 가능한가요?", "네. 싱글·슈퍼싱글뿐 아니라 퀸·킹 등 매트리스 한 장도 상담합니다. 크기와 동네, 층수, 엘리베이터 유무를 알려 주세요."),
        ("침대 프레임을 남기고 매트리스만 버릴 수 있나요?", "네. 프레임은 그대로 두고 매트리스만 수거하는 범위로 견적을 안내합니다. 사진에서 남길 프레임을 구분해 주세요."),
        ("매트리스 수거 비용은 얼마인가요?", "기본 배차비는 10만원부터입니다. 매트리스 한 장의 고정 비용이 아니며 규격, 두께, 개수, 계단·엘리베이터 등 현장 조건에 따라 달라집니다. 사진 견적은 무료입니다."),
        ("엘리베이터가 없거나 매트리스가 너무 크면 어떻게 하나요?", "층수와 계단 폭, 계단이 꺾이는 곳, 출입문을 확인해 반출 가능 여부를 안내합니다. 큰 매트리스를 무리하게 접거나 자르지 마세요."),
        ("라텍스·메모리폼 매트리스도 수거하나요?", "종류와 크기·두께, 현재 상태를 알려 주시면 방문수거 가능 여부와 작업 범위를 상담합니다. 토퍼나 침구도 함께 정리할 경우 사진과 수량을 알려 주세요."),
        ("이사 당일이나 새 매트리스 배송 전에 수거할 수 있나요?", "희망 날짜와 시간대를 알려 주시면 배차와 예약 가능 여부를 확인합니다. 당일 요청은 작업 일정에 따라 달라집니다."),
        ("직접 신고 배출과 방문수거의 차이는 무엇인가요?", "직접 배출은 지자체 기준에 따라 신고·납부 후 지정 장소로 내놓습니다. 방문수거는 집 안에서 꺼내기 어려운 매트리스의 반출을 포함해 개별 견적을 안내하는 유료 서비스입니다."),
        ("매트리스 두 장과 침대 프레임도 같이 버릴 수 있나요?", "가능합니다. 각 매트리스의 규격과 프레임 사진을 보내 주시고 남길 물건과 가져갈 물건을 구분해 주세요."),
    ]
    refs, photos, insta = item_photo_matches("mattress")
    actual = "".join(case_card(p, c, lazy=False) for c in photos) + "".join(detail_card(p, d) for d in refs)
    main = f"""<section class="section"><div class="wrap split">
    <article class="prose">
    <p class="note"><strong>매트리스 한 장도 방문수거</strong> {e(lead)}</p>
    <div class="btn-row">{btn_kakao()}{btn_call()}</div>
    <h2 id="mattress-cost">싱글·슈퍼싱글·퀸·킹·라지킹 매트리스 수거 비용은 무엇으로 정해지나요?</h2>
    <div class="table-wrap"><table><thead><tr><th scope="col">품목</th><th scope="col">견적 때 확인할 조건</th></tr></thead><tbody>
      <tr><th scope="row">싱글·슈퍼싱글</th><td>한 장인지, 두께와 실제 가로·세로 규격, 다른 짐 여부</td></tr>
      <tr><th scope="row">더블·퀸·킹·라지킹</th><td>제품별 크기 차이, 문·복도 회전 공간, 승강기 내부 규격</td></tr>
      <tr><th scope="row">스프링·라텍스·메모리폼</th><td>무게와 재질, 제품 상태, 안전하게 반출할 수 있는지</td></tr>
      <tr><th scope="row">토퍼·침구·프레임 함께</th><td>매트리스 외 추가 품목의 수량과 해체 범위</td></tr>
    </tbody></table></div>
    <p>기본 배차비 10만원부터는 출동 기준이며 매트리스 규격별 정액 가격표는 아닙니다. 특히 킹·라지킹은 제조사별 폭과 두께, 복도 회전 가능 여부가 서로 달라 모델명이나 실측을 확인합니다. <a href="../price.html">비용이 달라지는 조건</a>을 확인하고 사진을 보내 주세요.</p>
    <p>실제 서울 은평구 갈현동에서는 매트리스와 다른 가구를 함께 수거했습니다. <a href="../cases/detail/eunpyeong-galhyeon-household-mattress-furniture.html">갈현동 작업 전후</a> · <a href="../local/eunpyeong.html">은평구 지역 안내</a> · <a href="../local/incheon.html">인천 방문수거 상담</a></p>
    <h2>매트리스를 집 안에서 직접 내리기 어렵다면</h2>
    <p>엘리베이터가 없는 빌라, 좁은 복도식 아파트·원룸, 승강기에 들어가지 않는 큰 매트리스는 현관과 계단 회전 구간을 먼저 확인합니다. 매트리스를 억지로 접거나 스프링을 자르지 말고 크기와 통로 사진을 보내 주세요. 현장에 맞는 반출 방법과 방문 가능 여부를 안내합니다. <a href="../services/stair-carry.html">엘리베이터 없는 집 계단 수거</a></p>
    <h2>매트리스 버리는 법: 직접 배출과 방문수거 비교</h2>
    <p>혼자 또는 가족과 안전하게 옮길 수 있다면 거주지 대형폐기물 신고 절차와 규격별 수수료를 확인하세요. 신고 후 지정된 장소에 배출합니다. 지자체마다 신고 방식과 배출 기준이 다르므로 최신 안내를 확인하세요. <a href="https://ai-waste.ep.go.kr/infos/info" target="_blank" rel="noopener">은평구 대형폐기물 공식 안내(예시)</a></p>
    <p>방문수거는 밖으로 직접 옮기기 어려운 매트리스를 집 안에서 꺼내는 작업을 상담하고, 수거하기로 합의한 범위의 비용을 사진으로 안내합니다. 다른 가구와 함께 버릴 때는 <a href="bed-mattress.html">침대·매트리스·프레임 수거 전체 안내</a>를 참고하세요.</p>
    <h2>사진 무료견적을 받을 때 보내 주세요</h2>
    <ul class="checklist"><li>매트리스 각각 한 장씩 전체 사진, 가능하면 옆면과 두께도 보이게</li><li>싱글·슈퍼싱글·퀸·킹 등 크기(모르면 실측), 개수, 남길 프레임 여부</li><li>동네(구·동), 층수, 엘리베이터 유무 및 좁은 경우 출입문·계단 사진</li><li>새 매트리스 배송일 또는 이사날 등 희망 방문 일정</li></ul>
    <p><a href="../estimate.html">사진 무료견적·예약 방법</a></p>
    <h2>매트리스 수거 자주 묻는 질문</h2>{faq_html(faq, open_first=True)}
    <p>침대 전체와 모션베드는 <a href="bed-mattress.html">침대·매트리스 수거</a>, 배출 방법은 <a href="../column/mattress-bed.html">매트리스·침대 버리는 법</a>에서 확인하세요.</p>
    </article><aside class="aside">{cta_card()}</aside></div></section>
    <section class="section band"><div class="wrap"><div class="section-head"><h2>실제 매트리스·침대 수거 현장</h2><p>현관 쪽 매트리스 소량 작업과, 프레임·다른 가구를 함께 맡긴 작업을 구분해 공개합니다. 사례에 적힌 수거 범위와 실제 작업 전후를 확인하세요.</p></div><div class="cases">{actual}</div>{instagram_item_panel(p, insta)}{record_item_panel(p, "mattress")}</div></section>"""
    imgs = case_imgs(photos) + [x["src"] for d in refs for x in DETAIL_PHOTOS[d["slug"]]]
    page(p, title, lead, main, head(title, "프레임은 남기고 매트리스만 · 서울·경기·인천 사진 무료견적"),
         crumbs=[("items/index.html", "품목별 안내"), ("items/bed-mattress.html","침대·매트리스"),(p,"매트리스 한 장 방문수거")],
         ld=[{"@type":"Service","name":"매트리스 한 장 방문수거","description":lead},faq_ld(faq)],
         og_photo=case_photo("g102","before") if "g102" in CASE else detail_pair(refs[0]), og_sub="싱글·슈퍼싱글·퀸·킹 · 한 장도 사진 무료견적",
         images=imgs, lead_thumb=False)


PRIORITY_ITEM_LINKS = [
    ("items/books.html", "책·헌책 대량 방문수거", "이사·이민·폐업 후 책과 책장 정리"),
    ("items/wreath.html", "행사 후 화환 방문수거", "화환과 받침대, 방문 일정 상담"),
]

PRIORITY_ITEMS = [
    ("books", "책·헌책 대량 방문수거 비용",
     "이사·이민이나 서재 정리로 책이 수백 권 이상 쌓였다면 집 안에서 책과 책장까지 함께 방문수거를 상담할 수 있습니다. 서울·경기·인천에서 사진 무료견적을 안내합니다.",
     [("책 양을 확인하는 방법","책장 몇 칸을 채웠는지, 책이 쌓인 높이, 박스나 묶음의 개수와 크기를 알려 주세요. 책은 부피 대비 무게가 커서 수량뿐 아니라 층수, 엘리베이터, 반출 동선도 중요합니다. 책장까지 버릴 경우 별도 사진을 보내 주세요."),
      ("헌책 직접 배출과 방문수거의 차이","직접 분리배출할 수 있는 종이류는 거주지 지자체의 최신 종이류 배출 기준을 확인하세요. 책의 재질과 오염 여부에 따라 다를 수 있습니다. 대량이라 집 밖까지 직접 내기 어렵다면 방문수거를 상담하세요. 강산자원은 폐기 목적의 정리·수거를 안내하며 중고책 매입이나 문서 파쇄 서비스로 안내하지 않습니다."),
      ("무료견적 사진 보내는 방법","책장 전체와 책 더미, 박스·묶음 수량, 함께 맡길 가구의 각각 한 장씩 사진을 보내 주세요. 동네·층수·엘리베이터 유무, 희망 날짜와 남길 물건도 알려 주세요. 개인정보가 들어 있는 문서와 중요한 자료는 따로 챙겨 주세요.")],
     [("책 1,000권 이상도 방문수거하나요?","대량 도서 정리도 상담합니다. 실제 약 1,500권을 정리한 기록이 있으며, 물량과 이동 조건에 따라 필요한 인원과 일정이 달라집니다."),
      ("책만 버리고 책장은 남길 수 있나요?","네. 책과 책장을 구분해 원하는 수거 범위를 알려 주세요."),("헌책 수거 비용은 얼마인가요?","기본 배차비 10만원부터이며 책 수거의 고정 가격이 아닙니다. 수량·무게와 층수, 동선을 사진으로 확인해 견적을 안내합니다."),
      ("이민이나 사무실 폐업 뒤 서류와 책도 함께 정리하나요?","책과 서류 묶음, 파일철 등 정리를 상담합니다. 보관할 자료나 개인정보 문서는 미리 분리해 주세요. 보안 파쇄 서비스로 안내하지 않습니다.")],
     [("detail/" + GWANGHWAMUN_BOOKS_CASE,"종로구 광화문 — 사무실 책·골판지 박스·잔짐 약 2톤 분량, 두 차례 수거 및 3시간"),("instagram/ig-books-1500-bookshelves","약 1,500권 — 책장 두 개를 비운 실제 도서 정리"),("detail/books-stacks-empty-bookcase-clear","영등포구 여의동 — 수백 권 책과 원목 책장 수거"),("detail/office-corridor-books-documents","서초구 서초동 — 사무실 책·서류·상자 정리")],
     GWANGHWAMUN_BOOKS_CASE,"storage-furniture","books"),
    ("wreath", "행사 후 화환 방문수거 비용·예약",
     "개업·행사 종료 후 로비나 출입구에 남은 대형 화환과 받침대의 수거를 상담합니다. 서울·경기·인천에서 수량과 장소, 희망 시간을 확인해 사진 무료견적을 안내합니다.",
     [("화환 수거 비용을 정하는 조건","화환의 수량·받침대 구조·크기, 현재 놓인 층수, 건물 출입과 엘리베이터·차량 접근 여부를 확인합니다. 기본 배차비 10만원부터이며 화환 한 개당 정액 요금은 아닙니다."),
      ("화환을 직접 버리는 방법과 방문수거","꽃·받침대·철사·플라스틱 등 재질이 섞여 있으므로 임의로 한꺼번에 배출하지 말고 관할 지자체 및 건물 관리 기준을 확인하세요. 꽃집이나 행사 주최 측이 회수하기로 한 화환은 먼저 확인하고, 남은 화환은 방문수거를 상담할 수 있습니다."),
      ("행사 종료 시간에 맞추는 사진 견적","화환 각각 한 장씩과 전체 수량·받침대 사진, 지역·층수·엘리베이터 유무, 행사 종료 시간과 건물 출입 가능 시간을 보내 주세요. 사람이 오가는 로비라면 반출 가능 시간도 함께 알려 주세요. 당일·야간은 배차와 건물 조건에 따라 달라집니다.")],
     [("화환 3개 정도도 수거하나요?","수량이 적은 경우도 상담합니다. 실제 성북구 장위동에서 화환 3개와 받침대를 수거한 기록이 있습니다."),
      ("행사가 밤에 끝나도 방문할 수 있나요?","저녁·공휴일 밤 및 당일 요청은 배차와 출입 조건이 맞을 때 예약 가능합니다. 날짜와 행사 종료 시간을 알려 주세요."),
      ("화환 비용은 개수당 고정인가요?","아닙니다. 기본 배차비 10만원부터이며 수량·구조와 작업 동선에 따라 개별 견적을 안내합니다."),
      ("로비에서 밖까지 옮기는 것과 수거는 같은 작업인가요?","요청에 따라 범위를 구분합니다. 건물 밖 지정 위치까지 정리하는 작업인지, 화환과 받침대를 방문수거하는 작업인지 견적 단계에서 확인합니다.")],
     [("detail/night-event-wreath-same-day-pickup","성북구 장위동 — 밤 9시 화환 3개와 받침대 당일 수거(1명·30분 이내)"),("detail/eunpyeong-jingwan-flower-wreath","은평구 진관동 — 로비의 화환을 건물 밖 지정 장소까지 옮긴 기록(처리 완료 사례 아님)")],
     "night-event-wreath-same-day-pickup","plants","plants"),
]

def build_priority_items():
    for slug,title,lead,sections,faq,records,cover,parent,column in PRIORITY_ITEMS:
        p = f"items/{slug}.html"
        body = "".join(f'<h2>{e(h)}</h2><p>{e(t)}</p>' for h,t in sections)
        actual = "".join(f'<li><a href="{rel(p,specific_case_url(key))}">{e(label)}</a></li>' for key,label in records)
        d = CDT.DETAIL[cover]
        ds, cs, igs = item_photo_matches(slug)
        photo_cards = detail_card(p, d) + "".join(detail_card(p, x) for x in ds if x["slug"] != cover) + "".join(case_card(p, c) for c in cs)
        photos = [x["src"] for x in DETAIL_PHOTOS[cover]]
        main = f"""<section class="section"><div class="wrap split"><article class="prose">
        <p class="note"><strong>요약</strong> {e(lead)}</p>
        <div class="btn-row">{btn_kakao()}{btn_call()}</div>{body}
        <h2>실제 작업 기록</h2><ul>{actual}</ul><div class="cases">{photo_cards}</div>{instagram_item_panel(p, igs)}{record_item_panel(p, slug)}
        <p><a href="../price.html">폐기물 수거 비용 기준</a> · <a href="../estimate.html">사진 무료견적과 예약 절차</a></p>
        <h2>자주 묻는 질문</h2>{faq_html(faq,open_first=True)}
        <p><a href="{parent}.html">관련 품목 안내</a> · <a href="../column/{column}.html">직접 배출 및 정리 방법 칼럼</a></p>
        </article><aside class="aside">{cta_card()}</aside></div></section>"""
        page(p,title,lead,main,head(title,"서울·경기·인천 방문수거 · 사진 무료견적"),
             crumbs=[("items/index.html","품목별 안내"),(p,title)],
             ld=[{"@type":"Service","name":title,"description":lead,"provider":{"@id":url("index.html")+"#business"},"areaServed":[{"@type":"AdministrativeArea","name":n} for n in ("서울특별시","경기도","인천광역시")]},faq_ld(faq)],
             og_photo=detail_pair(d), og_sub="실제 수거 기록 · 사진 무료견적",images=photos,lead_thumb=False)

def build_items():
    p = "items/index.html"
    topic_index = "<ul>" + "".join(f'<li><a href="{rel(p, f"items/{x[0]}.html")}#{x[1]}">{e(x[2])}</a></li>' for x in [*PU.TOPICS, *PD.EXTRA]) + "</ul>"
    topic_index = link_cards(p, [MATTRESS_LINK, *PRIORITY_ITEM_LINKS]) + topic_index
    page(p, "품목별 안내", "장롱, 서랍장·책장·수납장, 침대·매트리스, 소파, 냉장고, 에어컨, 세탁기, 운동기구, 사무용 가구, 파티션, 화분, 파렛트 등 품목별로 수거하는 방법과 주의할 점.",
         f'<section class="section"><div class="wrap">{link_cards(p, [("items/" + i["slug"] + ".html", i["name"], i["sub"]) for i in ITEMS])}<div class="prose"><h2>품목별 수거 비용과 버리는 방법</h2>{topic_index}</div></div></section>',
         head("품목별 안내", "물건을 고르면 옮기는 방법과 주의할 점, 비슷한 작업사례가 나옵니다."),
         crumbs=[(p, "품목별 안내")], og_sub="장롱·침대·냉장고·에어컨·운동기구 등 품목별 안내")
    for it in ITEMS:
        p = f"items/{it['slug']}.html"
        s = SVC[it["service"]]
        idt, cs, igs = item_photo_matches(it["slug"])
        # Keep existing explicitly selected case pairs unless they refer to a detailed record already shown.

        intro = "".join(f"<p>{e(t)}</p>" for t in it["intro"])
        pts = "".join(f"<li>{e(t)}</li>" for t in it["points"])
        others = "".join(f'<li><a href="{o["slug"]}.html">{e(o["name"])}</a></li>' for o in ITEMS if o is not it)
        summary = f"강산자원은 서울·경기·인천에서 {it['name']}을(를) 수거합니다. {it['sub']}. 사진을 보내주시면 무료로 견적을 안내합니다."
        feature = ITEM_FEATURE.get(it["slug"])
        by_slug = {d["slug"]: d for d in idt}
        featured = [by_slug[slug] for slug in feature[1:] if slug in by_slug] if feature else []
        top_cases = (f'<section class="section" aria-labelledby="item-featured-cases"><div class="wrap"><div class="section-head"><h2 id="item-featured-cases">{e(feature[0])}</h2><p>사례 제목을 누르면 실제 작업 전후와 수거 범위를 볼 수 있습니다.</p></div><div class="cases">{"".join(detail_card(p, d) for d in featured)}</div></div></section>' if featured else "")
        idt = [d for d in idt if d not in featured]
        extra_faq = {
            "sofa": ("소파랑 TV장·TV도 한 번에 가져가 주나요?", "네. 소파와 TV장·화장대 같은 가구, TV·전자레인지 같은 가전도 함께 수거합니다."),
            "storage-furniture": ("키큰장·TV장·화장대와 전신거울도 수거하나요?", "네. 키 큰 수납장(키큰장)과 TV장, 화장대, 전신거울을 함께 수거합니다. 유리나 거울이 붙어 있거나 벽에 고정돼 있다면 사진으로 보여 주세요."),
            "fridge": ("와인셀러(와인냉장고)도 수거하나요?", "네. 와인셀러도 수거합니다. TV·전자레인지 같은 가전이나 가구도 함께 맡길 수 있어요. 빌트인이라면 설치 상태가 보이는 사진을 보내 주세요."),
            "office-furniture": ("책상·캐비닛 말고 박스랑 사무용품도 가져가나요?", "네. 종이·플라스틱이 든 박스와 문구류·파일철 등을 사무 가구와 함께 수거합니다. 박스 수량과 내용물 사진을 보내 주시고 개인정보가 있는 서류는 미리 빼 두세요."),
            "bed-mattress": ("싱글·슈퍼싱글 침대 프레임은 두고 매트리스만 수거할 수 있나요?", "네. 프레임은 건드리지 않고 싱글·슈퍼싱글 매트리스 한 장만 수거합니다. 매트리스 크기·사진과 지역, 층수, 엘리베이터 유무를 알려 주시면 비용을 안내합니다."),
        }.get(it["slug"])
        item_faqs = ([extra_faq] if extra_faq else []) + it["faqs"]
        if it["slug"] == "fridge":
            item_faqs += [C.REFRIGERATOR_CONTENTS_FAQ]
        pickup_sections, pickup_faqs = pickup_item_sections(p, it["slug"])
        specific_sections, specific_faqs = detailed_item_sections(p, it["slug"])
        mattress_card = link_cards(p, [MATTRESS_LINK]) if it["slug"] == "bed-mattress" else ""
        if it["slug"] in ("storage-furniture", "office-furniture"):
            mattress_card += link_cards(p, [PRIORITY_ITEM_LINKS[0]])
        if it["slug"] == "plants":
            mattress_card += link_cards(p, [PRIORITY_ITEM_LINKS[1]])
        if it["slug"] == "wardrobe":
            mattress_card += '<h2>장롱 한 통만 방문수거하려면</h2><p>일반 장롱 한 통부터 여러 통의 장롱, 붙박이장 해체까지 사진으로 견적을 상담합니다. 문짝 수·통수, 벽 고정 상태와 남겨야 할 마감, 계단·엘리베이터를 알려 주세요. 미리 분해해 밖에 내놓을 필요는 없습니다. <a href="#wardrobe-built-in">장롱·붙박이장 수거 비용과 실제 해체 사례</a></p>'
        if it["slug"] == "sofa":
            mattress_card += '<h2>소파 한 개만 방문수거하려면</h2><p>1인용·3인용·4인용, 코너형·카우치형, 리클라이너 등 제품의 전체 사진과 규격, 분리할 수 있는 부분, 동네·층수·엘리베이터를 알려 주세요. 큰 소파를 미리 밖에 내놓지 않아도 반출 조건을 확인해 견적을 안내합니다. <a href="#sofa-pickup">소파 수거 비용과 실제 작업사례</a></p>' 
        # 새 상세 FAQ와 기존 FAQ를 모두 유지하되 같은 질문은 중복 렌더링하지 않는다.
        item_faqs = [f for f in item_faqs if f[0] not in {q for q, _ in pickup_faqs}]
        iq = QA.ITEM_QA.get(it["slug"])
        col = CL.TOPIC.get(it["slug"])
        compare = f"""<h2>버리는 방법 비교</h2>
      <div class="table-wrap"><table>
        <thead><tr><th scope="col"></th><th scope="col">구청 대형폐기물 신고</th><th scope="col">강산자원 수거</th></tr></thead>
        <tbody>
          <tr><th scope="row">신고·스티커</th><td>관할 지자체 배출 기준에 따라 신고·납부</td><td>견적 포함 범위 및 배출 절차 상담</td></tr>
          <tr><th scope="row">집 밖까지 옮기기</th><td>직접 옮겨야 함</td><td>집 안에서 꺼내 수거</td></tr>
          <tr><th scope="row">분해</th><td>직접 분해</td><td>필요하면 현장에서 분해</td></tr>
          <tr><th scope="row">다른 짐 함께</th><td>품목별로 각각 신고</td><td>가구·가전·잔짐 한 번에</td></tr>
          <tr><th scope="row">비용</th><td>품목별 수수료(지자체마다 다름)</td><td>사진 보고 견적 (견적은 무료)</td></tr>
        </tbody></table></div>
      <p>한두 개를 직접 옮길 수 있다면 구청 신고가 경제적입니다. 무겁거나 계단이 좁아 직접 내리기 어렵다면 강산자원이 수거합니다. 품목별 배출 절차는 상담 때 안내합니다.</p>"""
        if iq:  # 질문형으로 다시 쓴 품목: 비교·비용은 칼럼이 맡고 품목 페이지는 작업 범위에 집중
            compare = qa_sections(p, iq["sections"], []) + (f'<p>버리는 방법 비교, 비용이 달라지는 조건, 엘리베이터에 안 들어갈 때 확인하는 방법은 <a href="../column/{col["slug"]}.html">{e(col["title"])}</a>에 정리했습니다.</p>' if col else "")
        main = f"""
{top_cases}<section class="section">
  <div class="wrap split">
    <article class="prose">
      <p class="note"><strong>요약</strong> {e(iq["lead"] if iq else summary)}</p>
      {mattress_card}
      {intro}
      {"" if iq else f'<h2>강산자원이 하는 일</h2><ul class="checklist">{pts}</ul>'}
      {compare}
      {pickup_sections}
      {specific_sections}
      <h2 id="pickup-faq">자주 묻는 질문</h2>
      {faq_html(item_faqs, open_first=True)}
      <p>관련 서비스: <a href="../services/{s['slug']}.html">{e(s['name'])}</a></p>
    </article>
    <aside class="aside">{cta_card()}<div class="note"><strong>다른 품목</strong><ul>{others}</ul></div></aside>
  </div>
</section>
{f'''<section class="section band"><div class="wrap"><div class="section-head"><h2>{e(it['name'])} 현장 상세 기록</h2></div><div class="cases">{"".join(detail_card(p, d) for d in idt)}</div></div></section>''' if idt else ''}
{f'''<section class="section band"><div class="wrap"><div class="section-head"><h2>관련 작업사례</h2></div><div class="cases">{"".join(case_card(p, c) for c in cs)}</div></div></section>''' if cs else ''}
{f'<section class="section band"><div class="wrap">{instagram_item_panel(p, igs)}</div></section>' if igs else ""}
{f'<section class="section band"><div class="wrap">{record_item_panel(p, it["slug"])}</div></section>' if record_item_panel(p, it["slug"]) else ""}
"""
        ititle = (iq or {}).get("title") or (it['name'] if it['name'].endswith("수거") else f"{it['name']} 수거")
        page(p, ititle, f"{ititle}, 30년 경력 강산자원. {it['sub']}. 서울·경기·인천 수거, 사진 무료 견적",
             main, head(ititle, it["sub"], "품목별 안내"),
             crumbs=[("items/index.html", "품목별 안내"), (p, it["name"])],
             ld=[{"@type": "Service", "name": it['name'] if it['name'].endswith("수거") else f"{it['name']} 수거", "provider": {"@id": url("index.html") + "#business"}, "description": " ".join(it["intro"])}, faq_ld(pickup_faqs + specific_faqs + item_faqs)],
             og_photo=case_photo(cs[0]["id"], "before") if cs else None, og_sub=it["sub"], images=case_imgs(cs))
    build_mattress()
    build_priority_items()


# ---------------------------------------------------------------- 작업사례
def build_cases():
    p = "cases/index.html"
    cat_links = [(f"cases/{k}.html", f"{n} (기록·사진 카드 {category_count(k)}개)", d) for k, n, d in CATS]
    filters = '<button type="button" data-filter="all" aria-pressed="true">전체</button>' + "".join(
        f'<button type="button" data-filter="{k}" aria-pressed="false">{e(n)}</button>' for k, n, _ in CATS)
    cards = "".join(case_card(p, c, lazy=i > 3) for i, c in enumerate(CASES))
    details = "".join(detail_card(p, d, lazy=i > 1) for i, d in enumerate(CDT.DETAILS))
    insta = "".join(insta_case_card(p, c, lazy=i > 0) for i, c in enumerate(IC.INSTA_CASES))
    main = f"""
<section class="section" id="detail"><div class="wrap">
  <div class="section-head"><h2>현장 상세 기록 {len(CDT.DETAILS)}건</h2><p>고객 요청, 확인된 현장 조건, 작업 과정, 실제 완료 범위를 현장 사진과 함께 정리했습니다.</p></div>
  <div class="cases">{details}</div>
</div></section>
<section class="section band" id="insta"><div class="wrap">
  <div class="section-head"><h2>인스타그램 현장 기록 {len(IC.INSTA_CASES)}건</h2><p><a href="{B['instagram']}" target="_blank" rel="noopener">@gangsan_30</a>에 올린 현장을 글로 정리했습니다. 다양한 품목과 서비스 사례를 확인해 보세요.</p></div>
  <div class="cases">{insta}</div>
</div></section>
<section class="section band"><div class="wrap">
  <div class="section-head"><h2>현장 사진 기록 {len(RECORDS)}건</h2><p><a href="record/index.html">현장 기록 목록에서 사진과 안내를 확인하세요.</a></p></div>
  <p class="note">공개 기록·사진 카드 합계 {public_record_count()}개: 상세 {len(CDT.DETAILS)}건, 인스타그램 {len(IC.INSTA_CASES)}건, 현장 사진 기록 {len(RECORDS)}건, 전후 사진 카드 {len(CASES)}개. 같은 현장이 여러 형식에 포함될 수 있으므로 고유 작업 현장 수가 아닙니다. 기존 전후 사진 집계 {n_cases()}개는 촬영 상세 기록 {len(FC.DETAILS)}건과 전후 사진 카드 {len(CASES)}개의 합이며, 촬영 상세 기록은 전체 상세 {len(CDT.DETAILS)}건에 포함됩니다.</p>
  <div class="section-head"><h2>분류별로 보기</h2><p>상세·인스타그램·전후 사진 카드 기준입니다. 별도 현장 사진 기록은 위 목록에서 확인하세요.</p></div>
  {link_cards(p, cat_links)}
  <h3 class="sub-title">품목별 현장 사례</h3>
  <ul class="chips chips-lg">{"".join(f'<li><a href="{rel(p, "items/" + it["slug"] + ".html")}">{e(it["name"])} 사례 {n}건</a></li>' for it, n in ((it, len(details_where(lambda d, s=it["slug"]: s in d["items"]))) for it in ITEMS) if n)}</ul>
</div></section>
<section class="section"><div class="wrap">
  <div class="section-head"><h2>전후 사진 카드 {len(CASES)}개</h2><p>아래에서 작업 전과 후 사진을 분류별로 확인할 수 있습니다.</p></div>
  <div class="filters" data-filter-group="case-list" role="group" aria-label="작업 종류로 보기">{filters}</div>
  <div class="cases" id="case-list">{cards}</div>
</div></section>"""
    gallery = [{"@type": "ImageObject", "contentUrl": url(f"images/cases/{c['id']}-{side}.jpg"), "name": f"{c['title']} {lab}", "description": c["desc"]}
               for c in CASES for side, lab in (("before", "작업 전"), ("after", "작업 후"))]
    page(p, "작업사례", f"강산자원 공개 기록·사진 카드 {public_record_count()}개. 상세 {len(CDT.DETAILS)}건, 인스타그램 {len(IC.INSTA_CASES)}건, 현장 기록 {len(RECORDS)}건, 전후 카드 {len(CASES)}개.",
         main, head("작업사례", f"강산자원이 공개한 작업 기록과 사진 카드 {public_record_count()}개입니다(형식 간 중복 가능)."),
         crumbs=[(p, "작업사례")], ld=[{"@type": "ImageGallery", "name": "강산자원 작업사례", "image": gallery}],
         og_photo=case_photo("g000"), og_sub=f"공개 작업 기록·사진 카드 {public_record_count()}개", images=case_imgs(CASES))
    for k, n, d in CATS:
        p = f"cases/{k}.html"
        cs = [c for c in CASES if c["cat"] == k]
        svc_ids = list(dict.fromkeys(c["service"] for c in cs))
        rel_svc = link_cards(p, [(f"services/{sid}.html", SVC[sid]["name"], SVC[sid]["short"]) for sid in svc_ids])
        others = ", ".join(f'<a href="{kk}.html">{e(nn)}</a>' for kk, nn, _ in CATS if kk != k)
        cd = details_where(lambda x: x["cat"] == k)
        ic = [x for x in IC.INSTA_CASES if x["cat"] == k]
        main = f"""
<section class="section"><div class="wrap">
  <p class="note" style="margin-bottom:28px"><strong>{e(n)} 기록·사진 카드 {len(cs) + len(cd) + len(ic)}개</strong> (상세 {len(cd)}건, 인스타그램 {len(ic)}건, 전후 사진 {len(cs)}개; 형식 간 중복 가능) {e(d)} 다른 분류: {others}</p>
  {f'<h2 class="sub-title">현장 상세 기록</h2><div class="cases" style="margin-bottom:32px">{"".join(detail_card(p, x, lazy=False) for x in cd)}</div>' if cd else ''}
  {f'<h2 class="sub-title">인스타그램 현장 기록</h2><div class="cases" style="margin-bottom:32px">{"".join(insta_case_card(p, x, lazy=False) for x in ic)}</div>' if ic else ''}
  <div class="cases">{"".join(case_card(p, c, lazy=i > 3, anchor=True) for i, c in enumerate(cs))}</div>
</div></section>
<section class="section band"><div class="wrap"><div class="section-head"><h2>관련 서비스</h2></div>{rel_svc}</div></section>"""
        page(p, f"{n} 작업사례", f"{n} 공개 기록·사진 카드 {len(cs) + len(cd) + len(ic)}개. {d} 서울·경기·인천 30년 경력 강산자원.",
             main, head(f"{n} 작업사례", d, "작업사례"),
             crumbs=[("cases/index.html", "작업사례"), (p, n)], og_photo=case_photo(cs[0]["id"]),
             og_sub=f"{n} 기록·사진 카드 {len(cs) + len(cd) + len(ic)}개", images=case_imgs(cs))


def insta_case_card(path, c, lazy=True):
    """인스타그램 현장 기록 카드. 사진이 한 장뿐이므로 전후 비교 카드와 모양을 나눈다."""
    href = rel(path, f"cases/instagram/{c['slug']}.html")
    return f"""<article class="case case-insta">
  <a class="case-single" href="{href}">{img(path, f"images/insta/{c['code']}.jpg", c['title'] + ' 인스타그램 현장 사진', 720, 900, lazy=lazy)}</a>
  <h3><a href="{href}">{e(c['title'])}</a></h3>
  <p>{e(c['summary'])}</p>
  <span class="tag">{e(CAT_NAME[c['cat']])} · 인스타그램 {c['date']}</span>
</article>"""


def public_case_rows(rows):
    """공개 사례에는 확인된 현장 정보만 표시한다. 내부 메모와 미확인 값은 노출하지 않는다."""
    return [(k, v) for k, v in rows
            if v and k != "사진 촬영 시각"
            and not re.fullmatch(r"(?:게시물에 적혀 있지 않음|미확인|확인 필요|미공개|비공개|미상|미기재|[-—])", str(v).strip())]


def case_site_html(rows):
    return "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in public_case_rows(rows))


def build_insta_cases():
    """인스타그램 게시물을 글로 정리한 현장 기록 페이지. 게시물에 지역이 없으면 지역을 쓰지 않는다."""
    ig_url = {v["code"]: v["url"] for v in load_json("instagram.json") or []}
    BF = dict(C.BOOKING_FAQS)
    AF = dict(C.ANXIETY_FAQS)
    for c in IC.INSTA_CASES:
        p = f"cases/instagram/{c['slug']}.html"
        src = ig_url.get(c["code"]) or f"https://www.instagram.com/p/{c['code']}/"
        kws = ISEO.KW.get(c["slug"]) or [c["title"].split(":")[0]]
        # 이 현장에 맞는 질문: 대표가 확인한 답만 쓴다 (C.BOOKING_FAQS·ANXIETY_FAQS)
        fq_keys = []
        if c["items"] or c["service"] in ("household", "appliances"):
            fq_keys.append("화분 1~3개, 침대 하나, 장롱 하나, 냉장고·세탁기·에어컨 1대처럼 소량도 수거하나요?")
        if c["service"] == "moving" or "moving" in c["services"]:
            fq_keys += ["이삿날 일정에 맞춰 예약할 수 있나요?", "이삿짐 업체가 버릴 짐을 1층에 모아 둔다는데, 그 짐을 전부 수거해 주나요?"]
        if any(i in c["items"] for i in ("wardrobe", "bed-mattress")):
            fq_keys.append("장롱·침대는 분해해 둬야 하나요?")
        fq_keys += ["비대면 수거도 가능한가요?", "당일 수거도 가능한가요?", "예약제인가요?"]
        faqs = [(q, BF.get(q) or AF.get(q)) for q in dict.fromkeys(fq_keys) if BF.get(q) or AF.get(q)][:4]
        _last = (kws[1] if len(kws) > 1 else kws[0])[-1]
        _josa = "을" if "가" <= _last <= "힣" and (ord(_last) - 0xAC00) % 28 else "를"
        kw_lead = (f"{kws[0]}" + (f", {kws[1]}" if len(kws) > 1 else "") + _josa + " 알아보고 계셨다면 참고할 만한 강산자원의 실제 현장입니다. "
                   "사진으로 견적을 받고 예약한 날짜에 방문해, 집 안에서 꺼내고 필요하면 분해해 수거합니다. 강산자원은 서울·경기·인천에서 100% 예약제로 일합니다.")
        site = case_site_html(c["site"])
        links = [(f"services/{sid}.html", SVC[sid]["name"], SVC_SUB[sid]) for sid in c["services"] if sid in SVC]
        links += confirmed_item_links(p, CIX.detail_items(c))
        links += [(f"column/{CL.TOPIC[t]['slug']}.html", CL.TOPIC[t]["title"], "칼럼") for t in c["columns"] if t in CL.TOPIC]
        links.append((f"cases/{c['cat']}.html", CAT_NAME[c["cat"]] + " 사례 모음", "같은 분류의 다른 현장"))
        links.append(("price.html", "폐기물 수거 비용 기준", "기본 배차비 10만원부터 · 작업 조건별 견적"))
        links.append(("estimate.html", "사진 무료견적·방문 예약", "물건별 사진·동네·층수·엘리베이터 유무"))
        main = f"""
<section class="section">
  <div class="wrap split">
    <article class="prose case-detail">
      <p class="muted meta"><span>게시물 날짜 {c['date']}</span><span>출처: <a href="{src}" target="_blank" rel="noopener">인스타그램 @gangsan_30 원문</a></span></p>
      <p class="lead">{e(kw_lead)}</p>
      <p class="note"><strong>요약</strong> {e(c['summary'])}</p>
      <h2>어떤 요청이었나요</h2>
      <p>{e(c['request'])}</p>
      <h2>현장 정보</h2>
      <dl class="facts">{site}</dl>
      <h2>작업 전 문제</h2>
      <ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in c['problems'])}</ul>
      <h2>작업 과정과 해결 방법</h2>
      <ol class="plain-ol">{"".join(f"<li>{e(x)}</li>" for x in c['process'])}</ol>
      <h2>완료 범위</h2>
      <ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in c['scope'])}</ul>
      <h2>현장 사진</h2>
      <div class="dphotos"><figure class="dphoto dphoto-process">{img(p, f"images/insta/{c['code']}.jpg", kws[0] + ' 현장 - ' + c['title'] + ' (강산자원 인스타그램)', 720, 900)}
      <figcaption>인스타그램 현장 사진</figcaption></figure></div>
      <p>영상과 함께 남은 사진은 <a href="{src}" target="_blank" rel="noopener">인스타그램 원문 게시물</a>에서 볼 수 있습니다.</p>
      <h2>비슷한 상황이라면 이렇게 준비해 주세요</h2>
      <ul class="checklist"><li>버릴 물건 전체 사진과 큰 물건 하나씩 찍은 사진</li><li>동네 이름(동까지), 층수, 엘리베이터 유무</li><li>차량 정차 위치와 실내에서 차량까지의 반출 동선, 작업 시간 제한</li><li>희망 날짜와 남길 물건</li></ul>
      <h2>이 현장과 비슷한 상황에서 자주 묻는 질문</h2>
      {faq_html(faqs)}
      <div class="btn-row">{btn_kakao()}{btn_call()}</div>
      <h2>관련 서비스·품목</h2>
      {pickup_topic_links(p, case="instagram/" + c["slug"])}
      {detailed_item_links(p, case="instagram/" + c["slug"])}
      {link_cards(p, links)}
    </article>
    <aside class="aside">{cta_card()}</aside>
  </div>
</section>
<section class="section band"><div class="wrap"><div class="section-head"><h2>다른 인스타그램 현장 기록</h2></div>
<div class="cases">{"".join(insta_case_card(p, x) for x in ([x for x in IC.INSTA_CASES if x is not c and x["cat"] == c["cat"]] + [x for x in IC.INSTA_CASES if x is not c and x["cat"] != c["cat"]])[:6])}</div></div></section>"""
        ld = [{"@type": "Article", "headline": c["title"], "description": c["summary"], "inLanguage": "ko-KR",
               "datePublished": c["date"], "dateModified": c["date"],
               "image": [url(f"images/insta/{c['code']}.jpg")],
               "author": {"@id": url("index.html") + "#business"}, "publisher": {"@id": url("index.html") + "#business"},
               "mainEntityOfPage": url(p), "isBasedOn": src, "keywords": ", ".join(kws),
               "about": {"@type": "Service", "name": SVC[c["service"]]["name"], "provider": {"@id": url("index.html") + "#business"}}}]
        if faqs:
            ld.append(faq_ld(faqs))
        short = ISEO.SHORT.get(c["slug"]) or c["title"].split(":")[0].strip()
        pre = "" if kws[0].replace(" ", "") in short.replace(" ", "") else f"{kws[0]} · "
        while len(f"{pre}{short} | 강산자원") > 40 and " " in short:  # 제목이 잘리지 않게 뒤 낱말부터 줄인다
            short = short.rsplit(" ", 1)[0]
        if short != (ISEO.SHORT.get(c["slug"]) or c["title"].split(":")[0].strip()) and short.endswith(("와", "과")):  # '…해체와'처럼 끊기면 그 낱말까지 뺀다
            short = short.rsplit(" ", 1)[0]
        page(p, c["title"], f"{kws[0]} 실제 현장. " + (c.get("desc") or c["summary"]), main, head(c["title"]),
             head_title=f"{pre}{short} | 강산자원",
             crumbs=[("cases/index.html", "작업사례"), (f"cases/{c['cat']}.html", CAT_NAME[c["cat"]]), (p, c.get("crumb") or c["title"][:12])],
             ld=ld, og_photo=os.path.join(DATA, "insta_img", c["code"] + ".jpg"),
             og_sub=f"{CAT_NAME[c['cat']]} · 인스타그램 {c['date']}", images=[f"images/insta/{c['code']}.jpg"], lead_thumb=False)


RECORD_IDS = set()
RECORDS = []  # 블로그 글을 옮긴 현장 기록 (blog_records.py)


def record_cat(title):
    return next((c for c, words in BCX.CAT_RULES if any(w in title for w in words)), "household")


def prepare_records():
    """블로그 글을 홈페이지 현장 기록으로 옮길 준비: 글을 다듬고 사진을 dist/images/record/ 로 저장한다 (블로그 링크 없음)."""
    out_dir = os.path.join(DIST, "images", "record")
    os.makedirs(out_dir, exist_ok=True)
    for post in BLOG:
        r = BRC.convert(post, EMOJI)
        if not r:
            continue
        r = BRC.clean_public_record(r)
        imgs = {}
        for b in r["blocks"]:
            if b[0] != "img":
                continue
            try:
                im = Image.open(os.path.join(DATA, "blog_img", b[1])).convert("RGB")
            except OSError:
                continue
            if im.width > 900:
                im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
            im.save(os.path.join(out_dir, b[1]), quality=82, optimize=True, progressive=True)
            imgs[b[1]] = im.size
        if len(imgs) < 2:
            continue
        r["blocks"] = [b for b in r["blocks"] if b[0] != "img" or b[1] in imgs]
        r["sizes"] = imgs
        r["cover"] = next(b[1] for b in r["blocks"] if b[0] == "img")
        r["cat"] = record_cat(post["title"])
        RECORDS.append(r)
    print(f"블로그 글 → 현장 기록 {len(RECORDS)}건")


def record_card(path, r, lazy=True):
    w, h = r["sizes"][r["cover"]]
    href = rel(path, f"cases/record/{r['id']}.html")
    return f"""<a class="post" href="{href}">
  {img(path, "images/record/" + r["cover"], r["title"], w, h, lazy=lazy)}
  <span class="tag">{r['date']} · {e(CAT_NAME.get(r['cat'], '현장 기록'))}</span>
  <h3>{e(r['title'])}</h3>
  <p>{e(r['summary'][:110])}</p>
</a>"""


def build_records():
    if not RECORDS:
        return
    p = "cases/record/index.html"
    main = f"""<section class="section"><div class="wrap">
  <div class="prose" style="margin-bottom:28px"><p>강산자원이 현장에서 찍은 사진과 함께, 짐을 정리하기 전에 무엇을 확인하면 좋은지 적어 둔 기록입니다.</p>
  <div class="btn-row">{btn_kakao("카카오톡으로 사진 보내기", "현장 기록")}{btn_call(B["phone"] + " 전화·문자", "현장 기록")}</div></div>
  <div class="posts">{"".join(record_card(p, r, lazy=i > 3) for i, r in enumerate(RECORDS))}</div>
</div></section>"""
    page(p, "현장 기록", f"강산자원 현장 사진 기록 {len(RECORDS)}건. 가구·가전·생활짐 정리 전에 확인할 것과 작업 전후 사진.",
         main, head("현장 기록", f"현장 사진과 정리 전에 확인할 것 {len(RECORDS)}건"), crumbs=[("cases/index.html", "작업사례"), (p, "현장 기록")],
         og_photo=os.path.join(DIST, "images", "record", RECORDS[0]["cover"]), og_sub=f"현장 사진 기록 {len(RECORDS)}건",
         ld=[{"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": r["title"], "url": url(f"cases/record/{r['id']}.html")} for i, r in enumerate(RECORDS)]}])
    for i, r in enumerate(RECORDS):
        p = f"cases/record/{r['id']}.html"
        body, lis = "", []
        for b in r["blocks"]:
            if b[0] != "li" and lis:
                body += '<ul class="checklist">' + "".join(f"<li>{e(x)}</li>" for x in lis) + "</ul>"
                lis = []
            if b[0] == "li":
                lis.append(b[1])
            elif b[0] == "p":
                body += f"<p>{e(b[1])}</p>"
            elif b[0] == "h":
                body += f"<h2>{e(b[1])}</h2>"
            elif b[0] == "quote":
                body += f'<blockquote class="note"><p>{e(b[1])}</p></blockquote>'
            elif b[0] == "img":
                w, h = r["sizes"][b[1]]
                body += (f'<figure class="post-img">{img(p, "images/record/" + b[1], b[2] or r["title"] + " 현장 사진", w, h)}'
                         + (f"<figcaption>{e(b[2])}</figcaption>" if b[2] else "") + "</figure>")
        if lis:
            body += '<ul class="checklist">' + "".join(f"<li>{e(x)}</li>" for x in lis) + "</ul>"
        nav = []
        if i > 0:
            nav.append((f"cases/record/{RECORDS[i - 1]['id']}.html", RECORDS[i - 1]["title"], "다음 기록"))
        if i < len(RECORDS) - 1:
            nav.append((f"cases/record/{RECORDS[i + 1]['id']}.html", RECORDS[i + 1]["title"], "이전 기록"))
        svc = SVC.get(BCX.SERVICE.get(r["cat"], "household")) or SVC["household"]
        nav.append((f"services/{svc['slug']}.html", svc["name"], "서비스 안내"))
        tags = set(CIX.RECORD_ITEMS.get(r["id"], ("",))[0].split())
        nav += confirmed_item_links(p, tags)
        rid = CIX.RECORD_REGION.get(r["id"])
        if rid in CL.REGION:
            nav.append((f"local/{rid}.html", CL.REGION[rid]["name"] + " 지역 작업사례", "지역별 안내"))
        if r["id"] == "224476829356":
            nav.append(("items/bed-mattress.html#motion-bed", "모션베드·전동침대 수거", "세부 품목 안내"))
        nav.append(("price.html", "폐기물 수거 비용", "기본 10만원부터 · 사진 무료 견적"))
        nav.append(("estimate.html", "사진 무료견적·방문 예약", "품목별 사진·동네·층수·엘리베이터 유무"))
        main = f"""<section class="section"><div class="wrap split">
  <article class="prose post-body">
    <p class="muted meta"><span>기록일 {r['date']}</span><span>강산자원 현장 기록</span></p>
    {body}
    {rc_contact("")}
    {link_cards(p, nav)}
  </article>
  <aside class="aside">{cta_card()}</aside>
</div></section>"""
        imgs = [f"images/record/{b[1]}" for b in r["blocks"] if b[0] == "img"]
        ld = [{"@type": "Article", "headline": r["title"], "description": r["summary"], "inLanguage": "ko-KR",
               "datePublished": r["date"], "dateModified": r["date"], "image": [url(x) for x in imgs[:6]],
               "author": {"@id": url("index.html") + "#business"}, "publisher": {"@id": url("index.html") + "#business"},
               "mainEntityOfPage": url(p)}]
        page(p, r["title"], r["summary"][:150], main, head(r["title"]),
             crumbs=[("cases/index.html", "작업사례"), ("cases/record/index.html", "현장 기록"), (p, r["title"][:20])],
             ld=ld, og_photo=os.path.join(DIST, imgs[0]), og_sub="강산자원 현장 기록 · " + r["date"], images=imgs, lead_thumb=False)


def build_case_details():
    for d in CDT.DETAILS:
        p = f"cases/detail/{d['slug']}.html"
        ph = DETAIL_PHOTOS[d["slug"]]
        r = CL.REGION.get(d["region"])
        site = case_site_html(d["site"])
        figs = "".join(
            f'<figure class="dphoto dphoto-{x["kind"]}">{img(p, x["src"], x["cap"], x["w"], x["h"], lazy=i > 1)}'
            f'<figcaption><b class="badge badge-{x["kind"]}">{KIND_LABEL[x["kind"]]}</b> {e(x["cap"])}</figcaption></figure>'
            for i, x in enumerate(ph))
        links = [(f"services/{sid}.html", SVC[sid]["name"], SVC_SUB[sid]) for sid in d["services"] if sid in SVC]
        links += confirmed_item_links(p, CIX.detail_items(d))
        links += [(f"column/{CL.TOPIC[c]['slug']}.html", CL.TOPIC[c]["title"], "칼럼") for c in d["columns"] if c in CL.TOPIC]
        if r:
            links.append((f"local/{r['slug']}.html", f"{r['name']} 폐기물·철거 안내", "지역 안내 및 전후 사진"))
        if d["slug"] == "gangnam-samseong-contactless-moving-waste-2-truckloads":
            links.append((PI.REMOTE, "비대면 폐기물 방문수거", "이사 후 현장 부재 시 전화·사진으로 예약과 완료 확인"))
        links.append(("price.html", "폐기물 수거 비용 기준", "기본 배차비 10만원부터 · 작업 조건별 견적"))
        links.append(("estimate.html", "사진 무료견적·방문 예약", "물건별 사진·동네·층수·엘리베이터 유무"))
        others = [x for x in CDT.DETAILS if x is not d]
        gallery_id = ' id="case-photos"'
        kinds = {x["kind"] for x in ph}
        gallery_heading = "사진으로 보는 작업 전·과정·후" if "after" in kinds else ("작업 전·과정 사진" if "process" in kinds else "작업 전 현장 사진")
        photo_gallery = f"""<h2{gallery_id}>{gallery_heading}</h2>
      <div class="dphotos">{figs}</div>"""
        if d.get("customer_only_meta"):
            gallery_heading = "사진으로 보는 작업 전후" if "after" in kinds else gallery_heading
            photo_gallery = f'<h2{gallery_id}>{gallery_heading}</h2><div class="dphotos">{figs}</div>'
        case_meta = "" if d.get("customer_only_meta") else f"""<p class="muted meta"><span>기록일 {d['date']}</span><span>수정일 {d['updated']}</span><span>출처: {'강산자원 현장 촬영 사진' if not d['source'] else '강산자원 작업 기록'}</span></p>"""
        article = f"""
      {case_meta}
      <p class="note"><strong>요약</strong> {e(d['summary'])}</p>{chr(10) + "      " + photo_gallery if d.get("photos_first") else ""}
      <h2>고객 요청</h2>
      <p>{e(d['request'])}</p>
      <h2>현장 정보</h2>
      <dl class="facts">{site}</dl>
      <h2>작업 전 문제</h2>
      <ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in d['problems'])}</ul>
      <h2>작업 과정과 해결 방법</h2>
      <ol class="plain-ol">{"".join(f"<li>{e(x)}</li>" for x in d['process'])}</ol>
      <h2>실제 완료 범위</h2>
      <ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in d['scope'])}</ul>
      {photo_gallery if not d.get("photos_first") else ""}
      <h2>비슷한 상황이라면 이렇게 준비해 주세요</h2>
      <ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in d['prepare'])}</ul>
"""
        if d["slug"] == MASSAGE_CHAIR_CASE:
            article += f'<h2 id="massage-chair-price">안마의자 수거 비용 안내</h2><p>{e(MASSAGE_CHAIR_PRICE)}</p><p><a href="{rel(p, "price.html")}#common-pickup-quotes">품목별 견적 기준 보기</a></p>'
        if not d["source"]:
            RSS_CASES.append((p, d["title"], d["date"], article))
        quick = ""
        if d["slug"] == "mangwon-villa-2nd-3rd-floor-whole-house-clear":
            quick = inquiry_strip(p, "비슷한 빌라 계단 작업을 맡기려면",
                                  "물건 전체, 현관, 계단이 꺾이는 곳의 사진과 층수를 보내 주세요. 계단 폭과 가구 크기를 보고 분해·반출이 가능한지 안내합니다.",
                                  (STAIR_ROUTE,))
        main = f"""
{quick}<section class="section">
  <div class="wrap split">
    <article class="prose case-detail">{article.rstrip()}
      <div class="btn-row">{btn_kakao()}{btn_call()}</div>
      <h2>관련 서비스·품목·지역</h2>
      {pickup_topic_links(p, case="detail/" + d["slug"])}
      {detailed_item_links(p, case="detail/" + d["slug"])}
      {link_cards(p, links)}
    </article>
    <aside class="aside">{cta_card()}</aside>
  </div>
</section>
<section class="section band"><div class="wrap"><div class="section-head"><h2>다른 현장 상세 기록</h2></div>
<div class="cases">{"".join(detail_card(p, x) for x in others[:3])}</div></div></section>"""
        ld = [{"@type": "Article", "headline": d["title"], "description": d["summary"], "inLanguage": "ko-KR",
               "datePublished": d["date"], "dateModified": d["updated"],
               "image": [url(x["src"]) for x in (ph if d.get("photos_first") else ph[:6])],
               "author": {"@id": url("index.html") + "#business"}, "publisher": {"@id": url("index.html") + "#business"},
               "mainEntityOfPage": url(p),
               "about": {"@type": "Service", "name": SVC[d["service"]]["name"], "provider": {"@id": url("index.html") + "#business"}}}]
        if r:
            ld[0]["contentLocation"] = {"@type": "Place", "name": d["place"]}
        page(p, d["title"], d["summary"], main, head(d["title"], d["summary"], f"현장 상세 기록 · {d['place']}"),
             crumbs=[("cases/index.html", "작업사례"), (f"cases/{d['cat']}.html", CAT_NAME.get(d["cat"], "사례")), (p, d["title"][:20])],
             ld=ld, og_photo=detail_pair(d), og_sub=d["place"] + " · " + d["date"], images=[x["src"] for x in ph], lead_thumb=False)


# ---------------------------------------------------------------- 영상
def build_videos():
    if not INSTA:
        return
    p = "videos.html"
    cards = "".join(insta_card(p, v, lazy=i > 3) for i, v in enumerate(INSTA))
    main = f"""<section class="section"><div class="wrap">
  <div class="prose" style="margin-bottom:28px"><p>강산자원 인스타그램(<a href="{B['instagram']}" target="_blank" rel="noopener">@gangsan_30</a>)에 올린 현장 영상과 사진입니다. 썸네일을 누르면 영상이 재생됩니다. 새 게시물은 홈페이지에 자동으로 추가됩니다.</p></div>
  <div class="videos">{cards}</div>
  <div class="btn-row" style="margin-top:28px"><a class="btn btn-ghost" href="{B['instagram']}" target="_blank" rel="noopener">인스타그램에서 전체 보기</a></div>
</div></section>"""
    vids = []
    for v in INSTA:
        title = insta_title(v)
        thumb = url(f"images/insta/{v['code']}.jpg")
        lines = [ln.strip() for ln in v["caption"].splitlines() if ln.strip() and not ln.strip().startswith("#")]
        description = " ".join(lines[1:])[:150] or title  # 카드에 표시된 글만 사용
        if v["video"]:
            vids.append({"@type": "VideoObject", "@id": url(p) + "#video-" + v["code"],
                         "name": title, "description": description, "thumbnailUrl": thumb,
                         "uploadDate": v["date"], "url": v["url"], "embedUrl": v["url"] + "embed/",
                         "publisher": {"@id": url("index.html") + "#business"}})
        else:
            vids.append({"@type": "ImageObject", "name": title, "description": description,
                         "contentUrl": thumb, "url": v["url"]})
    page(p, "현장 영상", "강산자원 인스타그램 현장 영상: 유품정리, 이사 짐 정리, 가구·가전 수거, 철거 등 실제 작업 모습.",
         main, head("현장 영상", "실제 작업 현장을 영상으로 보여드립니다."), crumbs=[(p, "현장 영상")], ld=vids,
         og_photo=os.path.join(DATA, "insta_img", INSTA[0]["code"] + ".jpg"), og_sub="유품정리·이사 짐·가구 수거 현장 영상")


def insta_title(v):
    lines = [ln.strip() for ln in v["caption"].splitlines() if ln.strip() and not ln.strip().startswith("#")]
    return re.sub(r"^제목\s*:\s*", "", lines[0] if lines else "강산자원 작업 영상")


# ---------------------------------------------------------------- 강산 일상 (블로그 연동)
def blog_block_html(path, b):
    if b["t"] == "p":
        return f"<p>{e(b['text'])}</p>"
    if b["t"] == "h":
        return f"<h2>{e(b['text'])}</h2>"
    if b["t"] == "quote":
        return f"<blockquote class=\"note\"><p>{e(b['text'])}</p></blockquote>"
    if b["t"] == "img":
        cap = f"<figcaption>{e(b['alt'])}</figcaption>" if b["alt"] else ""
        return f'<figure class="post-img">{img(path, "images/daily/" + b["src"], b["alt"] or "강산자원 현장 사진", 900, 900)}{cap}</figure>'
    if b["t"] == "table":
        rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in b["rows"])
        return f'<div class="table-wrap"><table><tbody>{rows}</tbody></table></div>'
    return ""


def build_daily():
    p = "daily/index.html"
    cards = "".join(blog_card(p, x) for x in BLOG)
    main = f"""<section class="section"><div class="wrap">
  <div class="prose" style="margin-bottom:28px"><p>강산자원 네이버 블로그({", ".join(f'<a href="https://blog.naver.com/{bid}" target="_blank" rel="noopener">blog.naver.com/{bid}</a>' for bid, _ in BLOGS)})에 올라오는 현장 이야기입니다. 블로그에 새 글이 올라오면 이 페이지에도 자동으로 추가됩니다.</p></div>
  <div class="posts">{cards or '<p>아직 글이 없습니다.</p>'}</div>
</div></section>"""
    page(p, "강산 일상", "강산자원 블로그 현장 이야기.",
         main, head("강산 일상", "매일 다니는 현장의 이야기를 블로그와 함께 전합니다."), crumbs=[(p, "강산 일상")],
         og_photo=os.path.join(DATA, "blog_img", blog_thumb(BLOG[0]).split("/")[-1]) if BLOG and blog_thumb(BLOG[0]) else None,
         og_sub="블로그와 연동되는 강산자원 현장 이야기",
         ld=[{"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["title"], "url": url(f"daily/{x['id']}.html")} for i, x in enumerate(BLOG)]}])
    for i, x in enumerate(BLOG):
        p = f"daily/{x['id']}.html"
        body = "".join(blog_block_html(p, b) for b in x["blocks"]) or f"<p>{e(x['summary'])}</p>"
        nav = []
        if i > 0:
            nav.append(f'<a href="{BLOG[i - 1]["id"]}.html"><b>다음 글</b><span>{e(BLOG[i - 1]["title"])}</span></a>')
        if i < len(BLOG) - 1:
            nav.append(f'<a href="{BLOG[i + 1]["id"]}.html"><b>이전 글</b><span>{e(BLOG[i + 1]["title"])}</span></a>')
        main = f"""<section class="section"><div class="wrap split">
  <article class="prose post-body">
    <p class="muted">{x['date']} · <a href="{x['url']}" target="_blank" rel="noopener">블로그 원문 보기 ↗</a></p>
    {body}
    <div class="link-list" style="margin-top:24px">{"".join(nav)}</div>
  </article>
  <aside class="aside">{cta_card()}</aside>
</div></section>"""
        th = blog_thumb(x)
        # 블로그 원문과 같은 글이므로 검색엔진에는 원문만 노출되도록 noindex + 원문 canonical
        page(p, x["title"], x["summary"][:150], main, head(x["title"], x["summary"][:90], "강산 일상"),
             crumbs=[("daily/index.html", "강산 일상"), (p, x["title"][:24])], indexable=False, canonical=x["url"],
             og_photo=os.path.join(DATA, "blog_img", th.split("/")[-1]) if th else None, og_sub="강산 일상 · 현장 이야기")


# ---------------------------------------------------------------- 견적, 회사, 지역, 가이드, 기타
def price_case_rows(p, n=10):
    """비용 안내용: 최근 현장 기록의 인원·시간(사이트 표에 적힌 값만)을 보여준다. 금액은 싣지 않는다."""
    rows = []
    for d in sorted(CDT.DETAILS, key=lambda d: d["date"], reverse=True):
        site = dict(r[:2] for r in d.get("site", []))
        if not (site.get("작업 인원") and site.get("작업 시간")):
            continue
        loc = site.get("지역", "") + (" · " + site["장소"] if site.get("장소") else "")
        rows.append(f'<tr><th scope="row"><a href="{rel(p, "cases/detail/" + d["slug"] + ".html")}">{e(d["title"])}</a></th><td>{e(loc)}</td><td>{e(site.get("품목") or site.get("수거 품목") or "")}</td><td>{e(site["작업 인원"])}</td><td>{e(site["작업 시간"])}</td></tr>')
        if len(rows) >= n:
            break
    return "".join(rows)


PRICE_REFERENCE_CASES = (
    ("wardrobe-blue-door-10-panel", "장롱 한 점",
     "강남구 삼성동 · 문 10짝 대형 장롱 분해·반출, 옆 서랍장은 제외 · 2명, 30분",
     "장롱 가로·높이, 문짝 수와 벽 고정 여부, 층수와 엘리베이터를 확인합니다."),
    ("oneroom-move-bed-chair-trash-bags", "원룸에 남은 가구와 봉투 짐",
     "영등포구 여의도동 · 수납 침대 분해, 의자·봉투 짐 수거, 냉장고와 바닥 매트는 제외 · 2명, 1시간",
     "가구 수와 봉투 개수, 남길 임대인 옵션, 반출 경로와 퇴실 시간을 확인합니다."),
    ("building-corridor-side-by-side-fridge-disassembly", "대형 양문형 냉장고 한 점",
     "인천 부평구 · 엘리베이터에 통째로 들어가지 않아 문짝·부품을 분리한 뒤 수거 · 2명, 1시간",
     "냉장고와 출입문 폭, 승강기 내부 크기, 층수와 분해 필요 여부를 확인합니다."),
)


def price_reference_html(path):
    cards = "".join(f"""<article class="note"><h3>{e(title)}</h3><p>{e(scope)}</p>
      <p><strong>견적 전에:</strong> {e(check)}</p>
      <a href="{rel(path, f'cases/detail/{slug}.html')}">이 현장 작업 전후 사진 보기</a></article>"""
                    for slug, title, scope, check in PRICE_REFERENCE_CASES)
    return f"""<section class="price-references" aria-labelledby="quote-examples">
  <h2 id="quote-examples">내 상황과 비슷한 실제 작업</h2>
  <p>아래는 현장에서 확인한 작업 범위·인원·시간입니다. 사례별 결제 금액은 공개하지 않으며, 같은 품목도 반출 조건에 따라 달라집니다.</p>
  {cards}
  <p>사진 가견적에서 분해·반출 등 포함 항목과 사다리차·별도 철거처럼 추가 협의할 항목을 구분해 안내합니다.</p>
  <div class="btn-row">{btn_kakao("내 물건 사진 보내기", "본문")}</div>
</section>"""


QUOTE_INCLUSIONS_QUESTION = "견적에 운반비와 폐기물 처리비가 포함되나요? 스티커도 사야 하나요?"
QUOTE_INCLUSIONS_ANSWER = "네. 강산자원이 안내하는 방문수거 견적은 수거하기로 한 물건의 운반비와 폐기물 처리비를 포함한 금액입니다. 강산자원에 방문수거를 맡기시면 구청 대형폐기물 스티커를 따로 구매하거나 배출 신청을 하실 필요가 없습니다. 사진으로는 가견적을 안내하고, 현장에서 물량과 작업 범위를 확인한 뒤 최종 금액을 확정합니다."


def build_price():
    """폐기물 처리 비용 안내 (2026-12-05 대표가 알려준 기준). 숫자는 content.PRICE 한 곳에서 바꾼다."""
    p = "price.html"
    P = C.PRICE
    dispatch_min = P["base"].replace("만원", "만 원")
    rows = "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in P["factors"])
    faqs = [
        (QUOTE_INCLUSIONS_QUESTION, QUOTE_INCLUSIONS_ANSWER),
        ("폐기물 수거 비용은 얼마부터인가요?", f"기본 배차비는 {dispatch_min}입니다. 최종 견적은 품목, 물량, 분해 여부와 반출 조건에 따라 달라집니다."),
        ("1톤 트럭 한 대 분량이면 얼마인가요?", f"{P['ton1_note']}으로 {P['ton1']}입니다. 같은 양이라도 층수와 엘리베이터 유무, 필요한 인원에 따라 달라집니다."),
        ("폐기물이 1톤 무게가 되어야 1톤 비용이 적용되나요?", "여기서 1톤은 차량 한 대에 싣는 분량을 기준으로 한 참고 비용이며 폐기물의 실제 무게 1,000kg을 정액으로 계산한다는 뜻이 아닙니다. 부피와 재질, 작업 조건에 따라 견적을 안내합니다."),
        ("1톤 차량 반 정도만 있으면 절반 가격인가요?", f"단순히 차량 적재량을 절반으로 나누어 계산하지 않습니다. 기본 배차비 {dispatch_min}, 품목·분해·층수와 반출 조건을 확인합니다."),
        ("폐기물 수거 세금계산서가 필요한 경우 어떻게 하나요?", "홍대 사무실 개업 화분 방문수거에서 고객 요청에 따라 세금계산서를 발행한 실제 사례가 있습니다. 견적 요청 시 발행 필요 여부, 부가세 포함 여부와 발행 시점을 확인해 주세요."),

        ("사진으로 받은 견적이 최종 금액인가요?", "사진 견적은 가견적입니다. 현장을 확인한 뒤 실견적을 확정하고, 확정한 금액으로 작업합니다."),
        ("견적 받으면 꼭 맡겨야 하나요?", "아닙니다. 사진 가견적도, 현장 방문 견적도 무료이고 견적만 받아 보셔도 됩니다."),
        ("방문 견적도 무료인가요?", "네, 무료입니다. 먼저 카카오톡이나 문자(010-6338-4016)로 사진을 보내 주시면 가견적을 드리고, 필요하면 현장을 방문해 실견적을 확정합니다."),
        ("작업 범위는 어디까지인가요?", "분해·철거하고 수거하는 데까지입니다. 품목별 배출 절차는 상담 때 안내합니다."),
        ("철거 비용도 같은가요?", "실내철거·원상복구는 철거 범위와 자재에 따라 따로 견적을 드립니다. 사진과 평수를 보내 주세요."),
        C.AI_QUOTE_FAQ, C.WHOLE_HOME_DURATION_FAQ,
    ]
    main = f"""<section class="section"><div class="wrap split"><article class="prose">
<p class="lead"><b>기본 배차비 {e(dispatch_min)} · 1톤 트럭 한 대 분량 {e(P["ton1"])}</b><br>
10만원부터는 출동 기본 기준이고 1톤 분량 비용은 참고 기준입니다. 안마의자 방문수거·처리는 20만 원부터입니다. 모든 품목의 수거비가 같다는 뜻은 아닙니다. 물건의 양과 크기, 분해 필요 여부, 층수와 엘리베이터 유무를 보고 사진으로 무료 가견적을 안내합니다. 최종 비용은 현장 확인 후 확정합니다.</p>
<div class="btn-row">{btn_kakao("카카오톡으로 사진 보내기", "비용 상단")}{btn_call(B["phone"] + " 전화", "비용 상단")}</div>
<h2 id="one-ton-cost">1톤 폐기물 수거 비용과 차량 분량별 참고 비용</h2>
<p>1톤 트럭 한 대 분량은 차량에 싣는 부피를 가늠하는 참고 기준으로, 폐기물의 실제 무게 1,000kg이나 고정 정액을 의미하지 않습니다. 반차·소량은 단순 비례 계산이 아닌 배차·작업 조건으로 견적을 안내합니다.</p>
<div class="table-wrap"><table><thead><tr><th scope="col">구분</th><th scope="col">비용</th><th scope="col">설명</th></tr></thead><tbody>
<tr><th scope="row">기본 배차비</th><td><b>{e(dispatch_min)}</b></td><td>{e(P['base_note'])}</td></tr>
<tr><th scope="row">1톤 트럭 한 대 분량</th><td><b>{e(P['ton1'])}</b></td><td>원룸 이사 짐, 가구 여러 개를 정리하는 경우가 많습니다</td></tr>
<tr><th scope="row">그 이상</th><td>견적</td><td>차량 대수와 인원에 맞춰 안내</td></tr>
</tbody></table></div>
<p class="note">{P['checked'][:4]}년 {int(P['checked'][5:7])}월 기준. 실제 금액은 현장 확인 후 확정합니다.</p>
<h3>실제 차량 분량을 확인할 수 있는 작업</h3>
<p>공개된 현장의 작업량과 소요 시간입니다. 차량 분량만으로 실제 결제 비용을 추정하지 않으며, 개별 견적은 현장 조건에 따라 안내합니다.</p>
{link_cards(p, [
    ("cases/detail/" + GWANGHWAMUN_BOOKS_CASE + ".html", "종로 광화문 사무실 폐기물 약 2톤 분량", "책·상자·사무실 잡동사니, 두 차례 적재를 포함해 총 3시간"),
    ("cases/detail/" + JAMSIL_ACADEMY_CASE + ".html", "송파 잠실 학원 폐업 1톤 트럭 2대 분량", "책상·의자·사물함 등 계단 반출, 3명 · 2시간 30분"),
    ("cases/detail/gwangjin-gunja-2f-whole-house-clear-6-truckloads.html", "광진구 군자동 집 전체 정리 1톤 트럭 6대 분량", "가구·가전·생활 잔짐·음식물 등, 5명 · 이틀간 작업"),
])}

<h2 id="quote-included">{e(QUOTE_INCLUSIONS_QUESTION)}</h2>
<p>{e(QUOTE_INCLUSIONS_ANSWER)}</p>
<h2 id="common-pickup-quotes">자주 묻는 품목별 견적 기준</h2>
<p>아래는 품목별로 사진 견적을 드릴 때 확인하는 조건입니다. 건별 실제 결제 사례나 정액표가 아닙니다.</p>
{link_cards(p, [
    ("items/mattress.html#mattress-cost", "싱글·퀸·킹 매트리스 한 장 수거 비용", "매트리스 크기와 수거 층수, 엘리베이터 유무를 알려 주세요."),
    ("services/small.html", "소량 폐기물 방문수거", "가구 한 점부터 견적 상담; 출동 기본 기준은 10만원부터입니다."),
    ("items/sofa.html#sofa-pickup", "소파 한 점", "몇 인용인지와 분리 여부, 현관·계단 폭과 엘리베이터 유무를 확인합니다."),
    ("services/office.html", "사무실 박스·잔짐", "박스 개수·크기와 내용물, 층수, 엘리베이터와 차량 정차 위치를 확인합니다."),
    ("items/office-furniture.html#office-clearout", "사무실 책상·의자·캐비닛", "집기 수량과 고정 상태, 승강기 및 작업 시간 제한을 확인합니다."),
    ("items/sofa.html#massage-chair", "안마의자 방문수거·처리", "분해 범위와 반출 동선을 확인합니다. 실제 사례와 안마의자 별도 시작가 안내를 보세요."),
])}
<p><a href="items/index.html">세부 품목별 수거 비용과 실제 사례 전체 보기</a></p>
<p>다른 품목의 견적 기준: <a href="items/wardrobe.html#wardrobe-built-in">장롱·붙박이장</a> · <a href="items/fridge.html#oversized-fridge">대형 냉장고</a> · <a href="items/bed-mattress.html#motion-bed">모션베드</a> · <a href="items/aircon.html#aircon-outdoor-unit">에어컨·실외기</a> · <a href="items/plants.html#wreath">화환</a> · <a href="items/plants.html#flowerpot">화분</a> · <a href="items/fitness.html#treadmill">운동기구</a></p>
<p class="note"><strong>확정 견적에는 수거하기로 한 물건의 운반비와 폐기물 처리비가 포함됩니다.</strong> 맡기신 물건의 구청 대형폐기물 스티커는 따로 구매하지 않으셔도 됩니다.</p>
{price_reference_html(p)}
<h2>비용이 달라지는 다섯 가지</h2>
<div class="table-wrap"><table><thead><tr><th scope="col">기준</th><th scope="col">내용</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>견적은 이렇게 나옵니다</h2>
<ol class="plain-steps">
<li><b>사진 보내기</b> 카카오톡 채널 ‘강산자원’으로 방마다 사진, 큰 가구, 현관·계단 사진과 주소(동까지), 층수, 엘리베이터 유무를 보내 주세요.</li>
<li><b>무료 가견적</b> 사진으로 양과 작업 조건을 보고 예상 금액을 안내합니다.</li>
<li><b>현장 확인과 실견적</b> 현장을 확인한 뒤 실견적을 확정합니다.</li>
<li><b>예약한 날 작업</b> 분해해서 수거하고 작업 전후 사진을 보내 드립니다.</li>
</ol>
{rc_contact("")}
<h2>자주 묻는 질문</h2>{faq_html(faqs, open_first=True)}
<h2>함께 보면 좋은 글</h2>
{link_cards(p, [("estimate.html", "사진 무료견적·작업 절차", "7단계 절차와 사진 찍는 법"), ("items/index.html", "품목별 방문수거 비용 조건", "가구·가전·운동기구 등 실제 사례와 견적 기준"), ("column/cost-company.html", "폐기물 수거 비용과 업체 고르는 법", "업체 고를 때 확인할 것"), ("column/index.html", "폐기물 칼럼", "지역별·품목별 버리는 법")])}
</article><aside class="aside">{cta_card()}</aside></div></section>
<section class="section band"><div class="wrap"><div class="section-head"><h2 id="cases">실제 현장의 인원과 작업 시간</h2><p>비용을 가늠할 때 참고하실 수 있게 최근 현장 기록의 지역·장소·품목·인원·시간을 모았습니다. 같은 냉장고라도 엘리베이터가 있는지, 사다리차가 필요한지, 수거 장소와 양이 어떤지에 따라 비용이 달라서 사례별 금액은 싣지 않았습니다. 비슷한 조건이라면 사진을 보내 견적을 받아 보세요.</p></div>
<div class="table-wrap"><table><thead><tr><th scope="col">현장</th><th scope="col">지역·장소</th><th scope="col">품목</th><th scope="col">인원</th><th scope="col">작업 시간</th></tr></thead><tbody>{price_case_rows(p)}</tbody></table></div></div></section>"""
    ld = [faq_ld(faqs)]
    page(p, "폐기물 수거 1톤 비용", f"폐기물 수거 기본 배차비 {dispatch_min}. 품목·물량과 반출 조건에 따라 비용이 달라집니다. 사진 무료 가견적과 운반비·폐기물 처리비 포함 기준.",
         main, head("폐기물 수거 1톤 비용 안내", f"기본 배차비 {dispatch_min} · 수거 품목과 현장 조건에 따라 개별 견적", "비용"),
         crumbs=[(p, "폐기물 수거 비용")], ld=ld, head_title="폐기물 수거 비용 · 기본 배차비 안내 | 강산자원", og_sub=f"기본 배차비 {dispatch_min} · 사진 무료 가견적")


def build_estimate():
    p = "estimate.html"
    guide = "".join(f"<div><h3>{e(t)}</h3><p>{e(d)}</p></div>" for t, d in C.PHOTO_GUIDE)
    factors = "".join(f"<tr><th scope=\"row\">{e(t)}</th><td>{e(d)}</td></tr>" for t, d in C.PRICE_FACTORS)
    cost = "".join(f"<div><h3>{e(t)}</h3><p>{e(d)}</p></div>" for t, d in C.COST_GUIDE)
    scope = "".join(f"<tr><th scope=\"row\">{e(a)}</th><td>{e(b_)}</td><td>{e(c)}</td></tr>" for a, b_, c in C.SCOPE_TABLE)
    col = lambda title, xs: (f'<div><h4>{title}</h4><ul>' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul></div>") if xs else ""
    steps = "".join(
        f'''<li class="proc-step" id="step{i + 1}"><h3><span class="proc-no">{i + 1}</span>{e(d["step"])}</h3><p>{e(d["desc"])}</p>
        <div class="proc-cols">{col("고객이 준비할 것", d["customer"])}{col("강산자원이 확인·수행할 것", d["company"])}{col("다음 단계 전에 합의할 것", d["agree"])}</div></li>'''
        for i, d in enumerate(C.PROCESS_DETAIL))
    by_svc = "".join(f'<div><h3>{e(t)}</h3><p>{e(d)} <a href="services/{sl}.html">{e(SVC[sl]["name"])} 안내</a></p></div>' for t, sl, d in C.PROCESS_BY_SERVICE)
    ex = [CDT.DETAIL[x] for x in ("seocho-move-out-empty-house", "seongbuk-anam-bed-frame", "nowon-estate-cleanup", "gangnam-office-interior-waste")]
    ex_note = [
        ("분해·반출 단계", "큰 가구를 분해하고 사다리차로 내린 서초동 이사 전 정리"),
        ("견적·범위 합의 단계", "1층까지 직접 내리기 어려운 침대 프레임을 분리해 수거한 성북구 안암동 사례"),
        ("작업 전 준비 단계", "가족이 보관할 물건 기준을 먼저 정한 노원구 중계동 유품정리"),
        ("내리는 동선 확인", "공사 자재를 1층 수거한 강남구 사무실 인테리어 폐기물"),
    ]
    ex_links = "".join(f'<li><b>{e(t)}</b>: <a href="cases/detail/{d["slug"]}.html">{e(n)}</a></li>' for (t, n), d in zip(ex_note, ex))
    main = f"""
<section class="section">
  <div class="wrap split">
    <article class="prose">
      <p class="note"><strong>요약</strong> 폐기물 수거 기본 배차비는 {e(C.PRICE["base"].replace("만원", "만 원"))}이며, 최종 견적은 품목·물량과 반출 조건에 따라 달라집니다(<a href="price.html">비용 기준</a>). 현장 사진을 카카오톡 채널 ‘강산자원’ 또는 문자(010-6338-4016)로 보내주시면 가견적을 무료로 안내하고, 현장 확인 후 실견적을 확정합니다. 수거하기로 한 물건의 운반비와 폐기물 처리비는 견적에 포함됩니다. 견적을 받았다고 꼭 맡기셔야 하는 것은 아닙니다. 상담은 24시간 받고 작업은 예약한 날짜와 시간에 진행합니다.</p>
      <h2 id="booking-options">당일·주말·공휴일·명절·새벽·야간 폐기물 수거 예약</h2>
      <div class="table-wrap"><table><thead><tr><th scope="col">희망 방식</th><th scope="col">예약 조건</th></tr></thead><tbody>
      <tr><th scope="row">당일 수거</th><td>해당 지역 배차에 빈 시간이 있고 반출이 가능할 때 예약합니다. 당일 도착을 보장하지 않으며 미리 예약하는 것을 권장합니다.</td></tr>
      <tr><th scope="row">토요일·일요일·공휴일·명절</th><td>크리스마스, 설날, 추석을 비롯해 주말과 공휴일에도 출동 예약 가능합니다.</td></tr>
      <tr><th scope="row">새벽·오전 7시·8시</th><td>이른 아침이나 새벽에도 출동 가능합니다. 희망 작업 시간을 미리 알려 주세요.</td></tr>
      <tr><th scope="row">저녁 7시 이후·야간</th><td>퇴근 이후 저녁 시간이나 야간 수거도 예약 가능합니다. 건물의 출입·반출 가능 시간과 함께 조율합니다.</td></tr>
      <tr><th scope="row">비대면 수거</th><td>수거 목록, 남길 물건, 출입 권한과 작업 범위를 사전 합의합니다. 작업 전후 사진을 보내 드립니다. 출입 정보는 개별 연락으로만 주고받습니다.</td></tr>
      </tbody></table></div>
      <p>상담은 24시간, 연중무휴이며 실제 작업은 100% 예약제로 진행합니다. 희망 날짜와 시간을 알려주시면 배차 일정과 건물 출입 조건에 맞춰 조율해 드립니다. 실제 사례: <a href="cases/detail/paju-unjeong-warehouse-closure-bulk-waste-clear.html">파주 운정 창고 폐업 정리 오전 7시 출동</a> · <a href="cases/detail/night-event-wreath-same-day-pickup.html">성북구 장위동 화환 3개 저녁 9시 수거</a>.</p>
      {ai_box()}
      <h2 id="process">진행 절차 7단계</h2>
      <div class="char-row">{char_img(p, "door")}{char_img(p, "tools")}{char_img(p, "booking")}<p>좁은 문은 분해해서 조심히 지나가고, 작업은 100% 예약제로 정한 날짜에 진행해요.</p></div>
      <p>단계마다 고객이 준비할 것, 강산자원이 확인하거나 하는 일, 다음 단계로 가기 전에 함께 정할 것을 나눠 적었습니다.</p>
      <ol class="proc">{steps}</ol>
      <h2>서비스별로 더 확인할 것</h2>
      <div class="why why-2">{by_svc}</div>
      <h2 id="scope">작업에 포함되는 일과 다른 작업</h2>
      <p>수거하는 작업과 철거, 청소·소독, 마감 복구는 서로 다른 작업입니다. 기본 범위에 들어가지 않는 작업은 견적 때 따로 말씀해 주세요.</p>
      <div class="table-wrap"><table><thead><tr><th scope="col">작업</th><th scope="col">범위</th><th scope="col">설명</th></tr></thead><tbody>{scope}</tbody></table></div>
      <h2 id="checklist">작업 전 체크리스트</h2>
      <h3>사진은 이렇게 찍어주세요</h3>
      <div class="char-row">{char_img(p, "photo")}<p>사진 한 장이면 강산이가 달려가요. 전체가 보이게 한 장, 큰 물건은 따로 한 장씩 찍어 보내 주세요.</p></div>
      <div class="why why-2">{guide}</div>
      <div class="char-row">{char_img(p, "elevator")}{char_img(p, "measure")}<p>층수와 엘리베이터 유무, 큰 가구는 대략적인 크기를 같이 알려 주시면 더 정확해요. 엘리베이터가 없거나 작아도 방법을 찾아요.</p></div>
      <h3>사진과 함께 알려주실 내용</h3>
      <ul class="checklist">
        <li>동네 이름 (동까지만 알려주셔도 됩니다)</li><li>층수와 엘리베이터 유무</li><li>차량 정차 위치와 실내에서 차량까지의 반출 동선</li>
        <li>희망 날짜와 시간대</li><li>철거가 필요한 부분 (싱크대, 타일, 칸막이 등)</li><li>석면, 폐유, 화학 약품 등 지정폐기물이 있는지</li>
        <li>남길 물건, 귀중품, 개인정보가 담긴 기기를 따로 두었는지</li>
      </ul>
      <h2 id="cost">비용은 이런 기준으로 정해집니다</h2>
      <p id="quote-included">{e(QUOTE_INCLUSIONS_ANSWER)}</p>
      <div class="char-row">{char_img(p, "calc")}<p>품목·양·층수·엘리베이터 유무로 비용이 정해져요. 사진을 보고 안내드리는 게 가장 정확해요.</p></div>
      <div class="table-wrap"><table><thead><tr><th scope="col">기준</th><th scope="col">내용</th></tr></thead><tbody>{factors}</tbody></table></div>
      <div class="why why-2">{cost}</div>
      <p>같은 원룸 짐이라도 엘리베이터가 있는 건물과 4층 계단 건물은 필요한 인원이 다릅니다. 그래서 사진으로 가견적을 드리고 현장을 확인한 뒤 실견적을 확정합니다.</p>
      <h2>단계별로 참고할 실제 사례</h2>
      <ul class="checklist">{ex_links}</ul>
    </article>
    <aside class="aside">{cta_card()}<div class="note"><strong>이 페이지 바로가기</strong><ul><li><a href="#process">진행 절차 7단계</a></li><li><a href="#scope">작업 범위와 다른 작업</a></li><li><a href="#checklist">작업 전 체크리스트</a></li><li><a href="#cost">비용 기준</a></li><li><a href="#worry">맡기기 전 걱정 {len(C.ANXIETY_FAQS)}가지</a></li></ul></div></aside>
  </div>
</section>
<section class="section"><div class="wrap side"><div class="sec-head side-head"><h2 id="worry">맡기기 전에 많이 묻는 {len(C.ANXIETY_FAQS)}가지</h2><p>추가 비용, 누가 오는지, 벽·바닥 손상까지 작업 전 걱정되는 내용을 안내합니다. <a href="price.html">비용 기준 자세히</a></p></div>{faq_html(C.ANXIETY_FAQS)}</div></section>
<section class="section"><div class="wrap side"><div class="sec-head side-head"><h2 id="booking">예약·일정 질문 {len(C.BOOKING_FAQS)}가지</h2><p>명절·공휴일·주말, 새벽·야간 출동, 예약금, 당일·비대면 수거와 이삿날 예약까지 안내합니다.</p></div>{faq_html(C.BOOKING_FAQS)}</div></section>
<section class="section band"><div class="wrap"><div class="section-head"><h2>현장 상세 기록</h2></div><div class="cases">{"".join(detail_card(p, d) for d in ex[:3])}</div></div></section>"""
    page(p, "무료견적·작업 절차", "사진으로 받는 무료 견적과 7단계 작업 절차. 단계별 준비사항, 작업 범위와 별도 작업, 비용이 정해지는 기준을 안내합니다.",
         main, head("무료견적·작업 절차", "상담부터 마무리 확인까지 7단계로, 단계마다 준비할 것과 함께 정할 것을 정리했습니다."),
         crumbs=[(p, "무료견적·작업 절차")], og_sub="7단계 절차 · 사진 무료 견적",
         ld=[{"@type": "HowTo", "name": "강산자원 작업 진행 절차", "description": "상담부터 마무리 확인과 정산까지 7단계",
              "step": [{"@type": "HowToStep", "position": i + 1, "name": d["step"], "text": d["desc"], "url": url(p) + f"#step{i + 1}"} for i, d in enumerate(C.PROCESS_DETAIL)]}, faq_ld(C.ANXIETY_FAQS + C.BOOKING_FAQS)])


def build_about():
    p = "about.html"
    why = "".join(f"<div><h3>{e(t)}</h3><p>{e(d)}</p></div>" for t, d in C.WHY)
    vehicles = "".join(f'<div class="vehicle"><b>{e(v["name"])}</b><p><strong>주요 작업</strong> {e(v["use"])}</p><p>{e(v["note"])}</p></div>' for v in C.VEHICLES)
    main = f"""
<section class="section">
  <div class="wrap split">
    <article class="prose">
      <p class="note"><strong>요약</strong> 강산자원은 서울·경기·인천 수도권에서 일하는 폐기물 수거·실내철거 업체로, 30년 동안 운영하며 10,000건 이상의 현장을 맡았습니다(자체 집계, 2026년 11월 기준). 가정집·사무실·상가의 가구·생활짐 수거와 실내철거, 철거 후 잔재 수거를 한 번에 상담합니다.</p>
      <h2>하는 일</h2>
      <p>장롱·침대·소파 같은 가구와 가전, 이사 전후 남은 짐을 분해해 수거합니다. 유품정리, 쓰레기집 정리, 사무실 집기 철수, 상가 폐업 정리와 원상복구 철거, 실내철거를 하고 철거 후 나온 잔재도 수거합니다. 소량부터 대량까지 물량에 맞춰 견적을 안내합니다.</p>
      <h2>하지 않는 일</h2>
      <ul class="checklist"><li>수거하는 데까지가 작업 범위입니다. 품목별 배출 절차는 상담 때 안내합니다.</li><li>물건 매입은 하지 않습니다.</li><li>석면, 폐유, 화학 약품 같은 지정폐기물은 허가 업체가 다뤄야 하므로 따로 안내합니다.</li><li>입주 청소·소독과 도배·장판 같은 마감 공사는 기본 범위에 들어가지 않습니다.</li></ul>
      <h2>운영 기간과 현장 실적</h2>
      <p>강산자원은 30년 동안 운영해 온 회사입니다. 그동안 처리한 현장은 10,000건 이상입니다. 이 숫자는 강산자원이 자체 집계한 누적 건수이며, 2026년 11월에 대표가 확인한 기준입니다.</p>
      <h2>결제</h2>
      <p>현금이나 계좌이체로 결제합니다. 사업장은 계산서 발행도 가능합니다. 결제 시점은 견적 상담 때 안내합니다.</p>
      <h2>상담과 작업 방식</h2>
      <p>상담은 전화와 카카오톡으로 24시간, 연중무휴 받습니다. 작업은 100% 예약제로, 상담 후 정한 날짜와 시간에 진행하며 토요일·일요일, 크리스마스·설날·추석 등 명절과 공휴일, 새벽과 오전 7시·8시, 저녁 7시 이후 야간 작업도 예약할 수 있습니다. 수도권 당일 출동은 그날 일정에 따라 상담으로 안내합니다.</p>
      <h2>작업 기록을 공개합니다</h2>
      <p>현장마다 작업 전·과정·후 사진과 진행 내용을 <a href="cases/record/index.html">현장 기록</a>으로 남기고 그중 자료가 충분한 현장은 <a href="cases/index.html#detail">현장 상세 기록</a>으로 정리합니다. 고객 후기는 <a href="reviews.html">당근 동네업체 후기</a>를 원문 그대로 옮겼습니다.</p>
      <h2>강산자원의 원칙</h2>
      <ul class="checklist"><li>사진을 보고 견적과 포함 범위를 함께 안내합니다.</li><li>사진과 달라진 짐이나 조건은 작업 전에 먼저 알려드립니다.</li><li>반출 동선을 먼저 확인하고 작업합니다.</li><li>처리할 수 없는 품목은 미리 안내합니다.</li></ul>
    </article>
    <aside class="aside">{sheet(C.FACTS[:9], title="회사 정보", sub="")}</aside>
  </div>
</section>
<section class="section band"><div class="wrap"><div class="section-head"><h2>강산자원에 맡기는 이유</h2></div><div class="why">{why}</div></div></section>
"""
    page(p, "회사소개", "강산자원은 수도권 폐기물 수거·실내철거 업체입니다. 운영 30년, 누적 10,000건 이상. 하는 일과 하지 않는 일, 결제.",
         main, head("회사소개", "폐기물 수거·실내철거 30년. 하는 일과 하지 않는 일, 일하는 방식을 적었습니다."),
         crumbs=[(p, "회사소개")], ld=[{"@type": "AboutPage", "name": "강산자원 회사소개", "url": url(p)}], og_sub="30년 경력 · 사진 무료 견적 · 100% 예약제")



def build_character():
    p = "character.html"
    poses = [(k, v[1], v[2]) for k, v in CHAR_INFO.items()]
    cards = "".join(f'<article class="char-card">{char_img(p, k, lazy=i > 3)}<h3>{e(t)}</h3><p>{e(d)}</p></article>' for i, (k, t, d) in enumerate(poses))
    main = f"""
<section class="section">
  <div class="wrap char-intro">
    {char_img(p, "wave", "char-big", lazy=False)}
    <div class="prose">
      <p class="char-kicker">강산자원 캐릭터</p>
      <h2 class="char-name">강산이</h2>
      <p class="char-line">“사진 한 장이면, 강산이가 달려가요”</p>
      <p>엘리베이터가 없어도, 계단이 좁아도 방법을 찾는 정리 대장이에요. 들어갈 때보다 나올 때 더 깨끗하게, 강산자원의 30년 노하우를 바퀴에 싣고 다녀요.</p>
      <div class="btn-row">{btn_kakao(loc="캐릭터소개")}{btn_call(loc="캐릭터소개")}</div>
    </div>
  </div>
</section>
<section class="section band">
  <div class="wrap">
    <div class="sec-head"><h2>강산이가 하는 일</h2><p>강산이는 강산자원이 실제로 하는 일을 보여 주는 캐릭터예요. 상담부터 마무리까지 강산이의 하루를 모았어요.</p></div>
    <div class="char-cards">{cards}</div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="sec-head"><h2>강산이가 알려 주는 자주 묻는 질문</h2><p>홈 화면의 <a href="index.html#faqc">캐릭터 카드</a>에서 견적·작업 순서를 짧은 영상으로 볼 수 있어요. 글로 된 답은 <a href="faq.html">자주 묻는 질문</a>에 있습니다.</p></div>
  </div>
</section>
"""
    page(p, "강산이 소개", "강산자원 캐릭터 강산이. 사진 한 장이면 달려가는 정리 대장, 계단이 좁아도 분해해서 수거해요.",
         main, head("강산이 소개", "사진 한 장이면, 강산이가 달려가요"),
         crumbs=[("about.html", "회사소개"), (p, "강산이 소개")], og_sub="강산자원 캐릭터 강산이",
         ld=[{"@type": "WebPage", "name": "강산자원 캐릭터 강산이", "url": url(p),
              "primaryImageOfPage": url("images/char/gangsani-wave.png"),
              "about": {"@type": "Organization", "name": "강산자원", "url": url("index.html")}}],
         images=[f"images/char/gangsani-{k}.png" for k, *_ in poses])

def build_areas():
    p = "areas/index.html"
    page(p, "출동지역", "강산자원은 서울 25개 구, 경기도, 인천광역시 등 수도권 전 지역으로 출동합니다. 작업은 예약제.",
         f'<section class="section"><div class="wrap"><div class="prose" style="margin-bottom:24px"><p>서울 25개 구 전체와 경기도, 인천광역시 등 수도권 전 지역으로 출동합니다.</p></div>{link_cards(p, [("areas/" + k + ".html", a["full"] + " 폐기물 수거·철거", a["lead"]) for k, a in C.AREAS.items()])}</div></section>',
         head("출동지역", "서울·경기·인천 수도권 전 지역으로 출동합니다."), crumbs=[(p, "출동지역")], og_sub="서울 25개 구 · 경기 · 인천 전 지역")
    for k, a in C.AREAS.items():
        p = f"areas/{k}.html"
        body = "".join(f"<p>{e(t)}</p>" for t in a["body"])
        chips = "".join(f"<li>{e(d)}</li>" for d in a["districts"])
        svc = "".join(f'<li><a href="../services/{s["slug"]}.html">{e(a["name"])} {e(s["name"])}</a></li>' for s in SERVICES)
        main = f"""<section class="section"><div class="wrap split"><article class="prose">
      <p class="note"><strong>요약</strong> 강산자원은 {e(a['full'])} 전 지역에서 가구·가전·생활짐을 수거하고 유품정리, 쓰레기집 정리, 사무실·상가 원상복구 철거, 실내철거를 합니다. 사진을 보내주시면 무료로 견적을 드립니다.</p>
      <p>{e(a['lead'])}</p>{body}
      <h2>{e(a['full'])} 출동 지역</h2><ul class="chips">{chips}</ul>
      <p class="muted">목록에 없는 지역도 출동합니다. 주소를 알려주시면 일정을 안내해 드립니다.</p>
      <h2>{e(a['name'])}에서 맡기실 수 있는 일</h2><ul>{svc}</ul>
    </article><aside class="aside">{cta_card()}</aside></div></section>"""
        _ad = sorted([d for d in CDT.DETAILS if d["place"].startswith(a["name"] + " ")], key=lambda d: d["date"], reverse=True)[:6]
        if _ad:
            main += f'<section class="section band"><div class="wrap"><div class="section-head"><h2>{e(a["full"])} 최근 현장 기록</h2><p>지역·장소·품목·인원·작업 시간까지 적은 실제 현장입니다. <a href="{rel(p, "price.html")}">비용 기준 보기</a></p></div><div class="cases">{"".join(detail_card(p, d) for d in _ad)}</div></div></section>'

        page(p, f"{a['full']} 폐기물 수거·철거", f"{a['full']} 폐기물 수거 업체 강산자원. 가정집 가구 방문수거, 이사 폐기물, 가전·이삿짐 수거, 유품정리, 쓰레기집 정리, 상가 원상복구, 실내철거. {', '.join(a['districts'][:8])} 등 {a['name']} 전 지역 출동. 강산자원 010-6338-4016.",
             main, head(f"{a['full']} 폐기물 수거·철거", a["lead"]), crumbs=[("areas/index.html", "출동지역"), (p, a["full"])],
             ld=[{"@type": "Service", "name": f"{a['full']} 폐기물 수거·철거", "provider": {"@id": url("index.html") + "#business"},
                  "areaServed": {"@type": "AdministrativeArea", "name": a["full"], "containsPlace": [{"@type": "Place", "name": d} for d in a["districts"]]}}],
             og_sub=", ".join(a["districts"][:6]) + " 등 전 지역", head_title=f"{a['name']} 폐기물 수거 업체 · 가정집 가구 방문수거 | 강산자원")


def priority_context(path, title, answer, targets):
    links = "".join(f'<li><a href="{rel(path, target)}">{e(PI.LABELS[target])}</a></li>' for target in targets)
    return (f'<section class="section"><div class="wrap prose"><h2>{e(title)}</h2>'
            f'<p>{e(answer)}</p><ul class="checklist">{links}</ul></div></section>')


def build_priority_guides():
    """Keep each intent independently useful; use only documented case photos."""
    for g in PI.GUIDES:
        p = g["path"]
        sections = "".join(f"<h2>{e(h)}</h2>" + "".join(f"<p>{e(t)}</p>" for t in ps) for h, ps in g["sections"])
        ds = [CDT.DETAIL[target.rsplit("/", 1)[-1][:-5]] for target in g["cases"]]
        related = [(target, PI.LABELS[target], "비용·예약 및 관련 작업 안내") for target in g["related"]]
        evidence = (f'<section class="section band"><div class="wrap"><h2>실제 작업사례</h2><div class="cases">'
                    + "".join(detail_card(p, d) for d in ds) + "</div></div></section>") if ds else ""
        main = f"""<section class="section"><div class="wrap split"><article class="prose">
          <p class="lead">{e(g["answer"])}</p><div class="btn-row">{btn_kakao("사진으로 무료 견적 받기", "상단")}{btn_call(loc="상단")}</div>
          {sections}<h2>자주 묻는 질문</h2>{faq_html(g["faqs"], open_first=True)}
          <h2>함께 확인할 안내</h2>{link_cards(p, related)}
          </article><aside class="aside">{cta_card()}</aside></div></section>{evidence}"""
        imgs = [x["src"] for d in ds for x in DETAIL_PHOTOS[d["slug"]]]
        page(p, g["title"], g["desc"], main, head(g["title"]),
             crumbs=[("guide/index.html", "폐기물 배출 가이드"), (p, g["title"])],
             ld=[{"@type": "Article", "headline": g["title"], "description": g["desc"],
                  "inLanguage": "ko-KR", "author": {"@id": url("index.html") + "#business"},
                  "publisher": {"@id": url("index.html") + "#business"}, "mainEntityOfPage": url(p)}, faq_ld(g["faqs"])],
             og_photo=detail_pair(ds[0]) if ds else os.path.join(DIST, "images", "logo.png"),
             images=imgs, lead_thumb=False)


def verify_priority_routes():
    """Ensure new navigation/evidence targets and named anchors are present before deployment."""
    targets = [path for path, _, _ in PI.LINKS]
    targets += [g["path"] for g in PI.GUIDES]
    targets += [t for g in PI.GUIDES for t in (*g["cases"], *g["related"])]
    targets += [t for page_path, (_, _, links) in PI.CONTEXT.items() for t in (page_path, *links)]
    for target in set(targets):
        path, _, anchor = target.partition("#")
        dest = os.path.join(DIST, path)
        assert os.path.isfile(dest), ("missing priority destination", target)
        if anchor:
            with open(dest, encoding="utf-8") as f:
                assert f'id="{anchor}"' in f.read(), ("missing priority anchor", target)
    with open(os.path.join(DIST, "index.html"), encoding="utf-8") as f:
        home = f.read()
    for target, _, _ in PI.LINKS:
        assert f'href="{target}"' in home, ("missing home priority link", target)
    print(f"Priority intent route audit: {len(set(targets))} routes verified")


def build_guides():
    p = "guide/index.html"
    page(p, "폐기물 배출 가이드", "대형폐기물 버리는 법, 매트리스·폐가전 처리, 이사 폐기물 체크리스트, 쓰레기집 정리, 상가 원상복구, 유품정리 순서 등 30년 경력 강산자원이 정리한 안내.",
         f'<section class="section"><div class="wrap">{link_cards(p, [("guide/" + g["slug"] + ".html", g["title"], g["desc"]) for g in GUIDES] + [(g["path"], g["title"], g["desc"]) for g in PI.GUIDES])}</div></section>',
         head("폐기물 배출 가이드", "30년 동안 현장에서 가장 많이 받은 질문을 정리했습니다."), crumbs=[(p, "폐기물 가이드")], og_sub="현장 경험으로 쓴 폐기물 배출 안내")
    for g in GUIDES:
        p = f"guide/{g['slug']}.html"
        secs = "".join(f"<h2>{e(h)}</h2>" + "".join(f"<p>{e(t)}</p>" for t in ps) for h, ps in g["sections"])
        cs = cases_for_service(g["related"][0], 2)
        main = f"""<section class="section"><div class="wrap split"><article class="prose">
      <p class="note"><strong>요약</strong> {e(g['desc'])}</p>{secs}
      {link_cards(p,[MATTRESS_LINK]) if g["slug"] == "mattress-bed-disposal" else ""}
      <p class="muted">이 글은 일반적인 안내입니다. 수수료와 배출 기준은 지자체마다 다를 수 있으니 거주지 구청 안내를 함께 확인하세요.</p>
      <h2>관련 서비스</h2>{link_cards(p, [(f"services/{s}.html", SVC[s]["name"], SVC[s]["short"]) for s in g["related"]])}
    </article><aside class="aside">{cta_card()}</aside></div></section>
{f'''<section class="section band"><div class="wrap"><div class="section-head"><h2>관련 작업사례</h2></div><div class="cases">{"".join(case_card(p, c) for c in cs)}</div></div></section>''' if cs else ''}"""
        page(p, g["title"], g["desc"], main, head(g["title"], g["desc"], "폐기물 배출 가이드"),
             crumbs=[("guide/index.html", "폐기물 가이드"), (p, g["title"])],
             ld=[{"@type": "Article", "headline": g["title"], "description": g["desc"], "inLanguage": "ko-KR", "image": url(revised_image("images/og/" + p.replace("/", "-").replace(".html", "") + ".jpg")),
                  "author": {"@id": url("index.html") + "#business"}, "publisher": {"@id": url("index.html") + "#business"}, "mainEntityOfPage": url(p)}],
             og_photo=case_photo(cs[0]["id"], "before") if cs else None, og_sub="강산자원 폐기물 배출 가이드")


# ---------------------------------------------------------------- 전후 사진 묶음 (칼럼 갤러리, 검색 이미지용)
def make_pair_images():
    """사례마다 작업 전·후를 나란히 붙인 정사각형 사진(900x900)과 카드용 작은 사진(480x640)을 만든다."""
    out_dir = os.path.join(DIST, "images", "pair")
    sm_dir = os.path.join(DIST, "images", "cases", "sm")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(sm_dir, exist_ok=True)
    for c in CASES:
        for side in ("before", "after"):
            sm = ImageOps.fit(Image.open(case_photo(c["id"], side)).convert("RGB"), (480, 640), Image.LANCZOS)
            sm.save(os.path.join(sm_dir, f"{c['id']}-{side}.jpg"), quality=78, optimize=True, progressive=True)
        sq_dir = os.path.join(DIST, "images", "cases", "sq")
        os.makedirs(sq_dir, exist_ok=True)
        sq = Image.new("RGB", (360, 360), "#1c5a3e")  # 검색 사진 카드용: 작은 크기에서도 전·후가 보이게
        paste_pair(sq, (case_photo(c["id"], "before"), case_photo(c["id"], "after"), ("전", "후")), (0, 0, 360, 360), big=True)
        sq.save(os.path.join(sq_dir, f"{c['id']}.jpg"), quality=80, optimize=True, progressive=True)
        im = Image.new("RGB", (900, 900), "#1c5a3e")
        paste_pair(im, (case_photo(c["id"], "before"), case_photo(c["id"], "after")), (0, 0, 900, 900), big=True)
        im.save(os.path.join(out_dir, f"{c['id']}.jpg"), quality=84, optimize=True, progressive=True)


def pick_cases(cats, seed, n=6, prefer=(), words=()):
    """주제·지역에 맞는 사례를 고른다. 주제어가 들어간 사례를 먼저, 그다음 분류가 맞는 사례를
    페이지마다 시작 위치를 달리해 고르므로 같은 사진이 반복되지 않는다."""
    k0 = int.from_bytes(seed.encode("utf-8"), "little")
    out = [CASE[i] for i in prefer if i in CASE]
    if words:
        hit = [c for c in CASES if c not in out and any(w in c["title"] + c["desc"] for w in words)]
        out += hit[k0 % max(1, len(hit)):] + hit[:k0 % max(1, len(hit))]
    if cats:
        pool = [c for c in CASES if c["cat"] in cats and c not in out]
        k = k0 % max(1, len(pool))
        out += pool[k:] + pool[:k]
    else:  # 지역 페이지: 분류를 섞어서 한 장씩
        order = ["household", "moving", "trash", "office", "estate", "demolition", "store", "outdoor"]
        by = {c: [x for x in CASES if x["cat"] == c and x not in out and not x.get("region")] for c in order}
        i = 0
        while len(out) < n and any(by.values()):
            c = order[(i + k0) % len(order)]
            if by[c]:
                lst = by[c]
                out.append(lst.pop(k0 % len(lst)))
            i += 1
    if len(out) < n:
        out += [c for c in CASES if c not in out and (cats or not c.get("region"))]
    return out[:n]


def pair_gallery(path, cases, place):
    figs = "".join(
        f'<figure><a href="{rel(path, "cases/" + c["cat"] + ".html")}"><img src="{rel(path, "images/pair/" + c["id"] + ".jpg")}" '
        f'alt="{e(place)} {e(c["title"])} 작업 전후 사진" width="900" height="900" decoding="async"></a>'
        f'<figcaption>{e(c["title"])}</figcaption></figure>' for c in cases)
    return f'<div class="pair-gallery">{figs}</div>'


# ---------------------------------------------------------------- 폐기물 칼럼 (주제별)
def build_columns(topic_kws, rcol=()):
    p = "column/index.html"
    blocks = ""
    if rcol:  # 지역·동 칼럼: 최근 공개 글, 그리고 지역별 목록
        recent = link_cards(p, [(x[5], x[6], f"{x[0].month}월 {x[0].day}일 공개") for x in rcol[:8]])
        by = {}
        for x in rcol:
            by.setdefault(x[1], []).append(x)
        rows = ""
        for area in ("서울", "경기", "인천"):
            lis = ""
            for rid, xs in by.items():
                r = CL.REGION[rid]
                if r["area"] != area:
                    continue
                xs = sorted(xs, key=lambda x: (x[3] is not None, x[3] or 0, x[2]))
                lis += f'<li><b>{e(r["name"])}</b> ' + " ".join(f'<a href="{rel(p, x[5])}">{e(x[6])}</a>' for x in xs) + "</li>"
            if lis:
                rows += f'<h3>{area}</h3><ul class="rc-index">{lis}</ul>'
        blocks += f'<h2 style="margin-top:32px">새로 올라온 지역 칼럼</h2>{recent}<h2 style="margin-top:32px">지역·동별 칼럼</h2><p>매일 새 지역 글이 올라옵니다.</p>{rows}'
    for g, gname in CL.CD.GROUPS:
        ts = [t for t in CL.TOPIC.values() if t["group"] == g]
        blocks += f'<h2 style="margin-top:32px">{e(gname)}</h2>' + link_cards(p, [("column/" + t["slug"] + ".html", t["title"], t["lead"]) for t in ts])
    total = sum(len(v) for v in topic_kws.values())
    page(p, "폐기물 칼럼", f"매트리스·장롱·냉장고 버리는 법부터 철거, 폐업 정리, 쓰레기집, 폐기물 비용까지 {len(CL.TOPIC)}개 주제 칼럼. 30년 경력 강산자원.",
         f'<section class="section"><div class="wrap"><div class="prose"><p>현장에서 가장 많이 받는 질문 {total}가지를 주제별로 정리했습니다.</p></div>{blocks}</div></section>',
         head("폐기물 칼럼", "버리는 법, 철거, 폐업 정리, 비용까지 주제별로 정리했습니다."), crumbs=[(p, "폐기물 칼럼")],
         og_sub="버리는 법·철거·폐업·비용 주제별 안내")
    for t in CL.TOPIC.values():
        p = f"column/{t['slug']}.html"
        kws = topic_kws.get(t["slug"], [])
        groups = CL.topic_groups(t, kws)
        words = [w for slug, subs in CL.CD.RULES if slug == t["slug"] for w in subs]
        cs = pick_cases(t["cats"], t["slug"], 6, words=words)
        counts = {}
        secs = ""
        # 2026-11-10: 키워드별 자동 문단(수거·처리 표현이 많음)은 싣지 않는다
        pts = "".join(f"<li>{e(x)}</li>" for x in t["points"])
        svc = SVC[t["service"]]
        related = [x for x in CL.TOPIC.values() if x["group"] == t["group"] and x is not t][:6]
        summary = f"{t['lead']} 강산자원은 서울·경기·인천에서 {t['noun']} 작업을 하며 사진을 보내주시면 무료로 견적을 안내합니다."
        tdet = details_where(lambda d: t["slug"] in d["columns"])
        det_html = (f'''<section class="section"><div class="wrap"><div class="section-head"><h2>설명을 보충하는 현장 상세 기록</h2></div><div class="cases">{"".join(detail_card(p, d) for d in tdet)}</div></div></section>''' if tdet else "")
        pickup_column_links = pickup_topic_links(p, column=t["slug"])
        if t["slug"] == "mattress-bed":
            pickup_column_links = link_cards(p, [MATTRESS_LINK]) + pickup_column_links
        if t["slug"] in ("books","plants"):
            pickup_column_links = link_cards(p,[PRIORITY_ITEM_LINKS[0 if t["slug"] == "books" else 1]]) + pickup_column_links
        pickup_column_nav = f'<h2>방문수거 비용 기준과 해당 품목의 실제 사례</h2>{pickup_column_links}' if pickup_column_links else ""
        q = QA.QA.get(t["slug"])
        emigration_link = '<p>해외 이사를 앞두셨다면 <a href="../services/emigration.html">이민정리 서비스와 실제 집 비우기 사례</a>를 확인하세요.</p>' if t["slug"] == "moving" else ""
        academy = t["slug"] == "academy-closing"
        academy_top = inquiry_strip(p, "학원 철거 없이 책상·사물함만 빼려면",
                                   "이동식 집기만 수거하는 작업과 고정 시설·바닥재를 철거하는 작업은 견적 범위가 다릅니다.",
                                   (ACADEMY_ROUTE,)) if academy else ""
        next_service = ('<p>책상·의자·사물함만 정리한다면 <a href="../services/academy-clearout.html">학원 폐업·이전 집기 수거</a>, 고정 칸막이·바닥재 등을 떼어야 한다면 <a href="../services/store.html">상가 철거·원상복구</a>를 확인하세요.</p>'
                        if academy else f'<p>관련 서비스: <a href="../services/{svc["slug"]}.html">{e(svc["name"])}</a></p>')
        if q:  # 질문형으로 다시 쓴 칼럼
            qcases = [CDT.DETAIL[x] for x in q["cases"] if x in CDT.DETAIL]
            if t["slug"] in ("office", "desk-furniture", "fridge", "appliances", "business-waste") and YEOUIDO_OFFICE_CASE in CDT.DETAIL:
                qcases = [CDT.DETAIL[YEOUIDO_OFFICE_CASE]] + [d for d in qcases if d["slug"] != YEOUIDO_OFFICE_CASE]
            if JAMSIL_ACADEMY_CASE in CDT.DETAIL:
                if t["slug"] == "academy-closing":
                    qcases = [CDT.DETAIL[JAMSIL_ACADEMY_CASE]] + [d for d in qcases if d["slug"] != JAMSIL_ACADEMY_CASE]
                elif t["slug"] in ("office", "desk-furniture", "business-waste", "furniture") and qcases and all(d["slug"] != JAMSIL_ACADEMY_CASE for d in qcases):
                    qcases.append(CDT.DETAIL[JAMSIL_ACADEMY_CASE])
            if t["slug"] in ("desk-furniture", "furniture", "bulky-waste", "home-organizing") and SEONGSAN_VILLA_CASE in CDT.DETAIL:
                if all(d["slug"] != SEONGSAN_VILLA_CASE for d in qcases):
                    qcases.append(CDT.DETAIL[SEONGSAN_VILLA_CASE])
            if t["slug"] in ("books", "office", "business-waste") and GWANGHWAMUN_BOOKS_CASE in CDT.DETAIL:
                qcases = [CDT.DETAIL[GWANGHWAMUN_BOOKS_CASE]] + [d for d in qcases if d["slug"] != GWANGHWAMUN_BOOKS_CASE]
            qcards = [CASE[x] for x in q["cases"] if x in CASE]
            case_html = ('<div class="cases">' + "".join(detail_card(p, d) for d in qcases) + "".join(case_card(p, c) for c in qcards) + "</div>")
            faqs = q["faqs"] + [f for f in t["faqs"] if all(f[0] != x[0] for x in q["faqs"])]
            massage_price_tip = ""
            if t["slug"] == "massage-chair":
                massage_price_tip = f'<p class="note">{e(MASSAGE_CHAIR_PRICE)} <a href="{rel(p, f"cases/detail/{MASSAGE_CHAIR_CASE}.html")}">은평구 신사동 안마의자 분해 수거 전후</a></p>'
            cs = qcards + [c for c in cs if c not in qcards]
            main = f"""
<section class="section">
  <div class="wrap split">
    <article class="prose">
      <p class="note"><strong>요약</strong> {e(q['lead'])}</p>
      <nav class="toc" aria-label="이 글의 질문"><ol>{"".join(f'<li><a href="#q{i + 1}">{e(h)}</a></li>' for i, (h, _) in enumerate(q['sections']))}</ol></nav>
      {massage_price_tip}
      {qa_sections(p, q['sections'], case_html)}
      {pickup_column_nav}
      <h2>자주 묻는 질문</h2>
      {faq_html(faqs, open_first=True)}
      {emigration_link}
      <p>{f'맡기실 때의 작업 범위와 진행은 <a href="../items/{t["slug"]}.html">품목별 안내: {e(ITEM_BY_SLUG[t["slug"]]["name"])}</a>, ' if t["slug"] in ITEM_BY_SLUG else ''}서비스 전체 안내는 <a href="../services/{svc['slug']}.html">{e(svc['name'])}</a>, 단계별 준비와 비용 기준은 <a href="../estimate.html">무료견적·작업 절차</a>에 정리해 두었습니다.</p>
    </article>
    <aside class="aside">{cta_card()}<div class="note"><strong>같은 분류 칼럼</strong><ul>{"".join(f'<li><a href="{x["slug"]}.html">{e(x["title"])}</a></li>' for x in related)}</ul></div></aside>
  </div>
</section>"""
            imgs = [f"images/pair/{c['id']}.jpg" for c in cs[:6]] + case_imgs(cs[:6]) + [x["src"] for d in qcases for x in DETAIL_PHOTOS[d["slug"]]]
            ld = [{"@type": "Article", "headline": q["title"], "description": q["lead"], "inLanguage": "ko-KR",
                   "image": [url(x) for x in imgs[:6]],
                   "author": {"@id": url("index.html") + "#business"}, "publisher": {"@id": url("index.html") + "#business"},
                   "mainEntityOfPage": url(p)}, faq_ld(faqs)]
            page(p, q["title"], q["lead"], main, head(q["title"], q["lead"], dict(CL.CD.GROUPS)[t["group"]]),
                 crumbs=[("column/index.html", "폐기물 칼럼"), (p, t["title"])], ld=ld,
                 og_photo=detail_pair(qcases[0], None if qcases[0]["slug"] in (YEOUIDO_OFFICE_CASE, JAMSIL_ACADEMY_CASE, SEONGSAN_VILLA_CASE) else q.get("cover")) if qcases else case_photo(cs[0]["id"]), og_sub=q["lead"][:60], images=imgs)
            continue
        main = f"""
{academy_top}<section class="section">
  <div class="wrap">
    <p class="note" style="margin-bottom:20px"><strong>요약</strong> {e(summary)}</p>
    <h2 class="gallery-title">{e(t['noun'])} 현장 작업 전후</h2>
    {pair_gallery(p, cs, t['noun'])}
  </div>
</section>
<section class="section band">
  <div class="wrap split">
    <article class="prose">
      {"".join(f"<p>{e(x)}</p>" for x in t['intro'])}
      {secs}
      <h2>강산자원이 하는 일</h2>
      <ul class="checklist">{pts}</ul>
      <h2>직접 버릴 때 알아둘 점</h2>
      <p>{e(t['gov'])}</p>
      <h2>비용이 정해지는 기준</h2>
      <p>{e(t['cost'])} <a href="../estimate.html">사진 견적 받는 법</a>을 참고해 주세요.</p>
      <h2>작업 전 확인하세요</h2>
      <p>{e(t['care'])}</p>
      <h2>자주 묻는 질문</h2>
      {faq_html(t['faqs'], open_first=True)}
      {pickup_column_nav}
      {next_service}
    </article>
    <aside class="aside">{cta_card()}<div class="note"><strong>같은 분류 칼럼</strong><ul>{"".join(f'<li><a href="{x["slug"]}.html">{e(x["title"])}</a></li>' for x in related)}</ul></div></aside>
  </div>
</section>
{det_html}"""
        imgs = [f"images/pair/{c['id']}.jpg" for c in cs] + case_imgs(cs)
        ld = [{"@type": "Article", "headline": t["title"], "description": t["lead"], "inLanguage": "ko-KR",
               "image": [url(x) for x in imgs[:6]],
               "author": {"@id": url("index.html") + "#business"}, "publisher": {"@id": url("index.html") + "#business"},
               "mainEntityOfPage": url(p)}, faq_ld(t["faqs"])]
        page(p, t["title"], f"{t['lead']} 30년 경력 강산자원, 사진 무료 견적.", main,
             head(t["title"], t["lead"], dict(CL.CD.GROUPS)[t["group"]]),
             crumbs=[("column/index.html", "폐기물 칼럼"), (p, t["title"])], ld=ld,
             og_photo=case_photo(cs[0]["id"]), og_sub=t["lead"][:60], images=imgs)


# ---------------------------------------------------------------- 지역·동 키워드 칼럼 (매일 공개, region_columns.py)
# 2026-12-05 대표: 글마다 도입부와 구성을 다르게 (공감형, 블로그 현장 이야기, '정리하고 왔습니다', 비용부터, 체크리스트부터 …).
# 현장 이야기는 강산자원 블로그에 실제로 올린 글(제목·사진 설명·날짜)만 쓰고, 그 지역 현장이라고 쓰지 않는다.
def region_column_photos(seed, cats, n=3):
    """강산자원 네이버 블로그(dqaslope)에서 뽑은 전·후 사진 사례. 주제에 맞는 분류를 먼저, 글마다 시작 위치를 달리한다."""
    blog = [c for c in CASES if c["id"].startswith("a") and c.get("post")]
    hit = [c for c in blog if c["cat"] in cats]
    rest = [c for c in blog if c not in hit]
    k = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    hit = hit[k % max(1, len(hit)):] + hit[:k % max(1, len(hit))]
    return (hit + rest)[:n]


RC_CATS = {"large-waste": ("household", "moving"), "home-organizing": ("moving", "household", "estate", "trash"),
           "furniture": ("household",), "estate": ("estate", "moving"), "trash-house": ("trash", "estate", "moving")}


def jo(word, pair):
    """받침에 맞는 조사: jo('대형폐기물', '을를') → '대형폐기물을'."""
    ch = word[-1] if word else "가"
    has = "가" <= ch <= "힣" and (ord(ch) - 0xAC00) % 28 != 0
    return word + (pair[0] if has else pair[1])


def img_links(path, links, cls=""):
    """사진이 붙은 링크 묶음 (네이버 검색 결과에 사진 줄로 펼쳐 보이는 형태). links: (주소, 이름, 사례 id)."""
    lis = "".join(f'<li><a href="{rel(path, u)}"><img src="{rel(path, "images/cases/sq/" + cid + ".jpg")}" alt="{e(n)}" '
                  f'width="360" height="360" loading="lazy" decoding="async"><span>{e(n)}</span></a></li>' for u, n, cid in links if cid)
    return f'<ul class="img-links {cls}">{lis}</ul>' if lis else ""


def rc_photo_id(path, topic):
    ph = region_column_photos(path, RC_CATS[topic], 1)
    return ph[0]["id"] if ph else None


def rc_stats_html(seed, r, dong, kw):
    """동별 인구·세대수 (행정안전부 주민등록 통계). 동마다 숫자가 달라 글 내용이 달라진다."""
    import dong_stats as DS
    reg = DS.STATS.get(r["slug"], {})
    v = reg.get(dong)
    tot = reg.get("_total")
    if not v or not tot:
        return ""
    pop, hh, n = v
    pp, rpp = pop / hh, tot[0] / tot[1]
    others = sorted(((k, x[1]) for k, x in reg.items() if k != "_total"), key=lambda x: -x[1])
    rank = [k for k, _ in others].index(dong) + 1
    y, m = DS.MONTH.split("-")
    area = r["name"]
    rows = (f'<tr><th scope="row">인구</th><td>{pop:,}명</td></tr>'
            f'<tr><th scope="row">세대수</th><td>{hh:,}세대 ({e(area)} {len(others)}개 동 중 {rank}번째)</td></tr>'
            f'<tr><th scope="row">세대당 인구</th><td>{pp:.2f}명 ({e(area)} 전체 {rpp:.2f}명)</td></tr>')
    merged = f" {e(dong)}은 주민센터 {n}곳으로 나뉘어 있어 합계로 적었습니다." if n > 1 else ""
    if pp < rpp - 0.12:
        note = rc_pick(seed, "st-small", [
            f"세대당 인구가 {e(area)} 평균보다 적습니다. 1~2인 가구 비중이 높은 동네로 볼 수 있어, 원룸·투룸처럼 짐이 많지 않은 집이 상대적으로 많을 수 있습니다. 짐이 1톤 트럭 한 대 분량 안쪽이면 비용은 30~40만원 정도입니다.",
            f"{e(area)} 평균보다 세대당 인구가 적은 동네입니다. 혼자 사는 집의 {e(kw)}는 가구 몇 개와 생활짐이 대부분이라, 사진 몇 장으로도 가견적이 꽤 정확하게 나옵니다."])
    elif pp > rpp + 0.12:
        note = rc_pick(seed, "st-big", [
            f"세대당 인구가 {e(area)} 평균보다 많아 가족 단위 세대가 많은 동네로 볼 수 있습니다. 장롱·침대·식탁처럼 큰 가구가 여러 개인 집이라면 분해해서 내리는 시간이 길어지므로 방마다 사진을 보내 주세요.",
            f"{e(area)} 평균보다 세대당 인구가 많은 동네입니다. 가족이 살던 집은 방마다 짐이 있어 1톤 트럭 한 대를 넘을 수 있습니다. 양이 많을수록 사진으로 먼저 범위를 정하는 게 비용을 줄이는 방법입니다."])
    else:
        note = rc_pick(seed, "st-mid", [
            f"세대당 인구는 {e(area)} 평균과 비슷합니다. 1인 가구와 가족 세대가 섞여 있는 동네라 집마다 짐 양 차이가 큽니다. 사진으로 양을 먼저 보고 가견적을 드립니다.",
            f"{e(area)} 평균과 비슷한 세대 구성입니다. 같은 동네라도 원룸과 가족 집의 짐 양은 몇 배 차이가 나서, 사진 견적이 가장 정확합니다."])
    return (f"<p>{e(dong)}에는 {hh:,}세대, {pop:,}명이 삽니다.{merged} {note}</p>"
            f'<div class="table-wrap"><table><tbody>{rows}</tbody></table></div>'
            f'<p class="muted">출처: {DS.SOURCE} ({y}년 {int(m)}월 기준). 통계는 동네 이해를 돕는 참고 자료이며 강산자원의 작업 이력을 뜻하지 않습니다.</p>')


def rc_pick(seed, key, opts):
    return opts[int(hashlib.md5((seed + "|" + key).encode()).hexdigest(), 16) % len(opts)]


def rc_shuffle(seed, key, lst):
    return sorted(lst, key=lambda x: hashlib.md5((seed + "|" + key + "|" + str(x)[:60]).encode()).hexdigest())


def rc_contact(where, seed="", loc="칼럼"):
    """카카오톡 상담과 대표번호를 항상 함께 보여준다 (2026-12-05 대표 요청)."""
    w = e(where) + " " if where else ""
    msg = rc_pick(seed, "contact", [
        f"<b>사진 몇 장이면 가견적이 나옵니다.</b> {w}주소(동까지), 층수, 엘리베이터 유무와 함께 카카오톡으로 보내 주시거나 대표번호로 전화 주세요.",
        f"<b>지금 상황 그대로 찍어 보내 주세요.</b> 치우지 않은 상태 사진이 견적에 가장 정확합니다. {w}동 이름과 층수만 같이 알려 주세요.",
        f"<b>견적만 받아 보셔도 됩니다.</b> 카카오톡 ‘강산자원’으로 사진을 보내거나 {e(B['phone'])}로 전화 주시면 24시간 상담합니다.",
    ])
    return (f'<div class="rc-contact"><p>{msg} 사진 견적·방문 견적 모두 무료이고, 사진은 카카오톡이나 <a href="sms:{B["phone"].replace("-", "")}">문자({e(B["phone"])})</a>로 보내 주시면 됩니다. 작업은 예약제입니다.</p>'
            f'<div class="btn-row">{btn_kakao("카카오톡 상담", loc)}{btn_call(B["phone"] + " 전화", loc)}</div></div>')


def rc_case_line(c, posts):
    post = posts.get(c["post"], {})
    d = c.get("date", "")[:10]
    when = f"{int(d[5:7])}월 {int(d[8:10])}일" if len(d) == 10 else ""
    desc = re.sub(r"\s+", " ", c.get("desc", "")).strip()
    return post, when, desc


def rc_intro(seed, topic, kw, where, off, c, posts):
    """도입부 스타일을 글마다 다르게."""
    P = C.PRICE
    styles = ["empathy", "cost", "check", "direct"]
    if c:
        styles += ["story", "done"]
    st = rc_pick(seed, "intro", styles)
    scope = "강산자원은 분해해서 수거합니다."
    if st == "empathy":
        first = {"large-waste": f"장롱이나 침대 하나 버리려고 해도 신고는 어디서 하는지, 혼자 들 수는 있는지부터 막막하시죠.",
                 "furniture": f"쓰던 가구를 버리려고 보니 문으로 빠지기나 할지, 몇 명이 들어야 할지 막막하시죠.",
                 "home-organizing": f"몇 년 쌓인 짐을 치우려니 어느 방부터 손대야 할지 막막하시죠.",
                 "estate": f"가족의 짐을 정리하는 일은 마음이 먼저 무겁습니다. 무엇을 남기고 무엇을 정리할지 정하는 것부터 쉽지 않으시죠.",
                 "trash-house": f"쓰레기가 쌓인 집은 어디서부터 시작해야 할지, 누구에게 말해야 할지부터 막막하시죠."}[topic]
        return f"<p>{e(first)} {e(where)}에서 {e(jo(kw, '을를'))} 알아보시는 분들이 가장 먼저 묻는 것도 같습니다. 순서대로 정리해 두었습니다.</p><p>{scope}</p>"
    if st == "cost":
        return (f"<p>{e(where)} {e(kw)}, 비용부터 궁금하시죠. 강산자원 기준으로 기본 {e(P['base'])}, 1톤 트럭 한 대 분량이면 {e(P['ton1'])}입니다. "
                f"양, 인원, 층수, 엘리베이터 유무에 따라 달라서 사진으로 가견적을 드리고 현장 확인 후 실견적을 확정합니다.</p><p>{scope}</p>")
    if st == "check":
        q = {"large-waste": ["몇 개를 버리는지", "몇 층이고 엘리베이터가 있는지", "직접 내놓을 수 있는 크기인지"],
             "furniture": ["가구가 문을 지나가는지", "분해할 수 있는 가구인지", "계단이 몇 층인지"],
             "home-organizing": ["남길 물건이 어디에 있는지", "짐이 몇 방에 걸쳐 있는지", "언제까지 비워야 하는지"],
             "estate": ["가족이 남길 물건을 정했는지", "가족이 작업 날 올 수 있는지", "언제까지 비워야 하는지"],
             "trash-house": ["짐이 바닥을 얼마나 덮고 있는지", "작업 시간 제한이 있는 건물인지", "남길 물건이 있는지"]}[topic]
        return (f"<p>{e(where)} {e(jo(kw, '을를'))} 시작하기 전에 세 가지만 먼저 보세요. " + ", ".join(f"<b>{e(x)}</b>" for x in q) +
                f". 이 세 가지로 직접 할지, 맡길지가 대부분 정해집니다.</p><p>{scope}</p>")
    if st in ("story", "done"):
        post, when, desc = rc_case_line(c, posts)
        link = f' <a href="{url("cases/record/" + c["post"] + ".html")}">현장 기록 보기</a>' if c.get("post") in RECORD_IDS else ""
        if st == "story":
            return (f"<p>강산자원 현장 기록에서 하나 골라 이야기할게요. ‘{e(c['title'])}’ 현장입니다. {e(desc)}{link}</p>"
                    f"<p>{e(where)}에서 {e(jo(kw, '을를'))} 알아보신다면 순서는 이 현장과 같습니다. 사진으로 양을 보고, 날짜를 예약하고, 분해해서 수거합니다.</p>")
        return (f"<p>‘{e(c['title'])}’ 현장, 정리를 마쳤습니다{(' (' + when + ' 기록)') if when else ''}. {e(desc)}{link}</p>"
                f"<p>이 현장은 {e(jo(where, '이가'))} 아니지만, {e(where)} {e(kw)}도 진행 방법은 같습니다. {scope}</p>")
    lead = {"large-waste": f"{where} 대형폐기물은 {off}에 배출 신고하고 신고필증을 붙여 내놓으면 됩니다. 직접 옮기기 어려우면 강산자원이 분해해 수거합니다.",
            "furniture": f"{where}에서 가구를 버릴 때는 {off} 대형폐기물 신고가 기본입니다. 큰 가구를 직접 내리기 어려우면 강산자원이 분해해 수거합니다.",
            "home-organizing": f"{where} 집정리는 사진 몇 장으로 무료 가견적을 받고 예약한 날 진행합니다. 남길 물건을 확인한 뒤 가구·가전·생활짐을 분해해 수거합니다.",
            "estate": f"{where} 유품정리는 가족이 남길 물건을 먼저 정하고 시작합니다. 강산자원은 서류·귀중품을 따로 모아 확인하고, 정리할 짐을 분해해 수거합니다.",
            "trash-house": f"{where} 쓰레기집 정리는 사진으로 양을 확인하고 날짜를 예약해 진행합니다. 강산자원은 쌓인 짐을 담고 분해해 수거합니다."}[topic]
    return f"<p><b>{e(lead)}</b></p>"


def rc_sections(seed, p, r, topic, kw, where, off, dong, dong_txt, photos, posts):
    """본문 섹션들: (키, 제목, html). 첫 섹션 뒤 순서는 글마다 섞는다."""
    info = RI.REGION_INFO.get(r["slug"], {}).get("official")
    P = C.PRICE
    H = lambda key, opts: rc_pick(seed, "h-" + key, opts)
    out = []
    if topic in ("large-waste", "furniture"):
        out.append(("main", H("main", ["직접 버릴 때: 신고하고 집 밖에 내놓기", f"{off} 신고 배출 순서", "신고부터 배출까지 네 단계"]), f"""
<p>{e(jo(kw, '은는'))} 보통 {e(off)}에 배출 신고를 하고, 수수료를 낸 뒤 받은 신고필증을 물건에 붙여 정해진 장소에 내놓는 순서입니다. 신고는 {e(off)} 홈페이지나 가까운 동 주민센터에서 합니다.</p>
<ol class="plain-steps">
<li><b>품목과 크기 확인</b> 장롱·침대·소파·식탁처럼 종량제 봉투에 들어가지 않는 물건인지, 가로·세로·높이가 얼마인지 재 둡니다.</li>
<li><b>문 폭 확인</b> 큰 장롱이나 일체형 침대는 방문·현관·계단 회전 구간을 못 지나가는 경우가 있습니다. 나눠지는 가구는 분해하면 옮기기 쉽습니다.</li>
<li><b>배출 신고와 수수료</b> 품목을 고르고 수수료를 내면 신고필증(스티커 또는 신고번호)이 나옵니다.</li>
<li><b>배출</b> 신고필증을 잘 보이게 붙여 안내받은 날짜와 장소에 내놓습니다.</li>
</ol>
<p>품목별 수수료, 배출 요일, 수거 시간은 지역마다 다르고 바뀌기도 합니다. 이 글에는 확인하지 않은 수수료를 적지 않았습니다. {e(off)} 공식 안내를 꼭 확인하세요.</p>"""))
    elif topic == "home-organizing":
        out.append(("main", H("main", ["집정리, 이렇게 진행합니다", "사진 한 장에서 빈 방까지", "집정리 네 단계"]), f"""
<p>{e(jo(kw, '은는'))} 이사 전후, 오래 쌓인 짐 비우기, 집을 내놓기 전처럼 한 번에 많은 물건을 정리할 때 찾습니다.</p>
<ol class="plain-steps">
<li><b>사진 보내기</b> 방마다 한두 장, 큰 가구, 현관·복도·계단 사진을 카카오톡으로 보내 주세요.</li>
<li><b>가견적과 예약</b> 사진으로 양과 작업 조건을 보고 가견적을 안내합니다. 현장 확인 후 실견적을 확정하고, 날짜는 저녁·주말·공휴일도 예약할 수 있습니다.</li>
<li><b>남길 물건 표시</b> 남길 물건은 따로 모아 두거나 표시해 주세요. 작업 중 서류·귀중품이 나오면 따로 모아 확인합니다.</li>
<li><b>분해하고 방문수거</b> 가구는 분해하고 생활짐은 담아서 수거합니다. 집에 안 계셔도 사전 협의 후 진행하고 작업 전후 사진을 보내 드립니다.</li>
</ol>"""))
    elif topic == "estate":
        out.append(("main", H("main", ["유품정리, 이렇게 진행합니다", "남길 물건부터 정하는 유품정리", "유품정리 네 단계"]), f"""
<p>{e(jo(kw, '은는'))} 가족이 보존할 물건(사진, 편지, 서류, 귀중품)과 정리할 범위를 먼저 정하는 데서 시작합니다. 멀리 살아 자주 오기 어려운 가족은 사진으로 확인하며 진행할 수 있습니다.</p>
<ol class="plain-steps">
<li><b>남길 물건 정하기</b> 가족이 꼭 남길 물건과 확인이 필요한 서류를 먼저 정해 주세요.</li>
<li><b>사진 가견적</b> 방마다 사진과 큰 가구, 현관·계단 사진을 보내 주시면 무료로 가견적을 안내합니다.</li>
<li><b>예약한 날 작업</b> 작업 중 발견한 서류나 귀중품은 따로 모아 확인합니다. 가족이 오지 못해도 사전 협의 후 진행하고 작업 전후 사진을 보내 드립니다.</li>
<li><b>수거</b> 가구·가전·생활짐을 분해해 수거합니다.</li>
</ol>"""))
    else:
        out.append(("main", H("main", ["쓰레기집 정리, 이렇게 진행합니다", "사진 상담부터 빈 바닥까지", "쓰레기집 정리 네 단계"]), f"""
<p>{e(jo(kw, '은는'))} 짐이 바닥과 가구를 덮고 있어 혼자서는 시작하기 어려운 경우가 많습니다. 사진만으로 상담할 수 있고, 지금 상태 그대로 보내 주시면 됩니다.</p>
<ol class="plain-steps">
<li><b>사진 보내기</b> 방마다, 현관, 계단 사진을 카카오톡으로 보내 주세요. 치우지 않은 상태가 견적에 가장 정확합니다.</li>
<li><b>가견적과 예약</b> 양과 건물 조건을 보고 가견적을 안내하고, 현장 확인 후 실견적을 확정합니다. 저녁·주말 예약도 됩니다.</li>
<li><b>남길 물건 확인</b> 서류·귀중품은 따로 모아 확인합니다.</li>
<li><b>담고 분해해 방문수거</b> 쌓인 짐은 담고 가구는 분해해 수거합니다. 청소·소독은 별도 작업이라 필요하면 상담 때 말씀해 주세요.</li>
</ol>"""))
    if info and topic in ("large-waste", "furniture"):
        pts = "".join(f"<li>{e(x)}</li>" for x in info["points"])
        out.append(("official", f"{info['office']} 공식 안내 요약 ({info['checked']} 확인)", f"""
<p>{e(info['office'])} 공식 페이지에서 확인한 내용입니다. 바뀔 수 있으니 신청 전에 <a href="{e(info['url'])}" rel="nofollow noopener" target="_blank">{e(info['title'])}</a>에서 다시 확인하세요.</p>
<ul>{pts}</ul><p>{e(info.get('contact', ''))}</p>"""))
    if topic in ("large-waste", "furniture", "home-organizing"):
        out.append(("appliance", H("appl", ["냉장고·세탁기는 무상 방문 서비스도 있습니다", "가전은 따로 처리하는 방법이 있습니다"]), f"""
<p>냉장고, 세탁기, 에어컨, TV 같은 대형 폐가전은 폐가전 무상방문수거 서비스(www.edtd.co.kr, 콜센터 1599-0903)를 신청할 수 있습니다. 대상 품목과 조건은 해당 서비스 안내를 따릅니다. 가구와 가전을 함께 정리한다면 가전은 이 서비스로, 가구는 {e(off)} 신고로 나눠 처리하는 방법도 있습니다.</p>"""))
    out.append(("compare", H("cmp", ["직접 할지 맡길지", "직접 배출과 1층 수거 비교", "어느 쪽이 맞을까요"]), f"""
<p>신고는 몇 분이면 끝나지만, 장롱이나 침대를 분해해 계단으로 내리는 일은 다릅니다. 엘리베이터가 없는 빌라, 계단이 좁은 다세대, 짐이 여러 방에 흩어진 집에서 특히 그렇습니다.</p>
<table class="compare"><thead><tr><th></th><th>직접 신고 배출</th><th>강산자원 1층 수거</th></tr></thead><tbody>
<tr><th>신고·수수료</th><td>직접 신청</td><td>품목별 배출 절차 안내</td></tr>
<tr><th>분해·옮기기</th><td>직접</td><td>강산자원이 분해해 방문수거</td></tr>
<tr><th>잘 맞는 경우</th><td>물건이 한두 개, 옮길 사람이 있을 때</td><td>큰 가구 여러 개, 계단 빌라, 이사·정리 짐</td></tr>
<tr><th>비용</th><td>{e(off)} 수수료</td><td>기본 {e(P['base'])}, 1톤 분량 {e(P['ton1'])} (<a href="{rel(p, 'price.html')}">비용 기준</a>)</td></tr>
<tr><th>일정</th><td>배출일에 맞춰</td><td>예약제, 저녁·주말·공휴일 가능</td></tr>
</tbody></table>"""))
    rows = "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in rc_shuffle(seed, "fac", P["factors"])[:4])
    out.append(("cost", H("cost", [f"{where} {TOPIC_KW[topic]} 비용", "비용은 이렇게 정해집니다", "얼마나 드는지 먼저 알고 싶다면"]), f"""
<p>강산자원 기준으로 기본 {e(P['base'])}({e(P['base_note'])}), {e(P['ton1_note'])} {e(P['ton1'])}입니다. 아래 조건에 따라 달라집니다.</p>
<div class="table-wrap"><table><tbody>{rows}</tbody></table></div>
<p>{e(P['how'])}</p>"""))
    checks = rc_shuffle(seed, "chk", list(RI.CHECKS))[:3]
    out.append(("checks", H("chk", ["현장에서 먼저 확인하는 것", "상담 때 여쭤보는 세 가지", "작업 전에 같이 보는 조건"]),
                "<ul>" + "".join(f"<li><b>{e(k)}</b> {e(v)}</li>" for k, v in checks) + "</ul>"
                + (f"<p>{e(jo(r['name'], '은는'))} {e(dong_txt)} 등 전 지역에 예약으로 방문합니다.</p>" if dong_txt else "")))
    st = rc_stats_html(seed, r, dong, TOPIC_KW[topic]) if dong else ""
    if st:
        out.append(("stats", H("st", [f"{dong} 동네 통계로 보는 정리 규모", f"숫자로 본 {dong}", f"{dong}은 어떤 동네일까요"]), st))
    if photos:
        figs = ""
        for c in photos:
            post = posts.get(c["post"], {})
            src_link = f' <a href="{rel(p, "cases/record/" + c["post"] + ".html")}">현장 기록 보기</a>' if c.get("post") in RECORD_IDS else ""
            figs += (f'<figure><img src="{rel(p, "images/pair/" + c["id"] + ".jpg")}" alt="{e(c["title"])} 작업 전후 사진 - 강산자원" '
                     f'width="900" height="900" loading="lazy" decoding="async"><figcaption>{e(c["title"])}{src_link}</figcaption></figure>')
        out.append(("photos", H("ph", ["강산자원 작업 전·후 사진", "실제 작업 사진", "비우기 전과 후"]),
                    f'<p>강산자원이 현장에서 찍은 작업 사진입니다. 촬영 장소가 {e(where)}{'이라는' if jo(where, '이가').endswith('이') else '라는'} 뜻은 아니고, 어떤 물건을 어떤 상태까지 비우는지 참고로 보세요.</p><div class="pair-gallery">{figs}</div>'))
    return out


TOPIC_KW = {"large-waste": "대형폐기물", "home-organizing": "집정리", "furniture": "가구 버리기", "estate": "유품정리", "trash-house": "쓰레기집 정리"}


def rc_faqs(seed, topic, where, kw, off, r, dong_txt):
    P = C.PRICE
    pool = [
        (f"{where} {kw} 비용은 얼마인가요?", C.PRICE_SHORT),
        (f"{where}까지 방문하나요?", f"네. {r['name']} 전 지역에 예약으로 방문합니다." + (f" {dong_txt} 등입니다." if dong_txt else "")),
        ("작업 범위는 어디까지인가요?", "분해·철거하고 수거하는 데까지입니다. 품목별 배출 절차는 상담 때 안내해 드립니다."),
        ("집에 없어도 되나요?", "사전에 협의하면 집에 안 계셔도 진행하고 작업 전후 사진을 보내 드립니다."),
        ("상담은 어떻게 하나요?", f"카카오톡 채널 ‘강산자원’으로 사진을 보내 주시거나 대표번호 {B['phone']}로 전화 주세요. 24시간 상담합니다."),
        ("사진 견적과 실제 금액이 다를 수 있나요?", "사진 견적은 가견적입니다. 현장을 확인한 뒤 실견적을 확정하고, 확정한 금액으로 작업합니다."),
        ("저녁이나 주말에도 되나요?", "네. 작업은 100% 예약제이고 저녁·주말·공휴일도 예약할 수 있습니다."),
        ("짐이 적어도 부르나요?", f"네. 기본 {P['base']}부터이며 짐이 적은 경우에도 사진으로 먼저 안내해 드립니다."),
    ]
    if topic in ("large-waste", "furniture"):
        pool.append((f"{kw} 신고는 어디서 하나요?", f"{off} 홈페이지나 가까운 동 주민센터에서 합니다. 정확한 신청 경로와 수수료는 {off} 공식 안내에서 확인하세요."))
        pool.append(("냉장고·세탁기도 같은 방법으로 버리나요?", "대형 폐가전은 폐가전 무상방문수거 서비스(www.edtd.co.kr, 1599-0903)를 먼저 확인해 보세요. 대상 품목과 조건은 해당 서비스 안내를 따릅니다."))
    if topic in ("estate", "home-organizing", "trash-house"):
        pool.append(("작업 중에 나온 서류나 귀중품은요?", "따로 모아 두었다가 확인해 드립니다. 남길 물건은 미리 표시해 두시면 더 확실합니다."))
    if topic == "trash-house":
        pool.append(("청소나 소독도 해 주나요?", "수거하는 작업과 청소·소독은 별도 작업입니다. 필요하면 상담 때 말씀해 주세요."))
    return rc_shuffle(seed, "faq", pool)[:5]


def build_region_columns():
    """Scheduled URLs stay reachable. Index only topic-relevant documented locations."""
    import region_columns as RC
    sched = RC.schedule(CL.REGION, date.fromisoformat(TODAY))
    regional = {}
    eligible = {}
    for day, rid, topic, di, dong in sched:
        r = CL.REGION[rid]
        if rid not in regional:
            regional[rid] = region_evidence(r)
        details, cards = regional[rid]
        T = RC.TOPICS[topic]
        matching = [x for x in details if x["cat"] in RC_CATS[topic] or T["service"] in x.get("services", [])]
        matching_cards = [x for x in cards if x["cat"] in RC_CATS[topic] or x["service"] == T["service"]]
        if dong:
            matching = [x for x in matching if x.get("dong") == dong or re.search(r"(?<![가-힣0-9])" + re.escape(dong) + r"(?![가-힣0-9])", x["place"])]
            # Photo cards only have verified district tags, not a verified dong.
            matching_cards = []
        official = RI.REGION_INFO.get(rid, {}).get("official") if not dong and topic in ("large-waste", "furniture") else None
        path = RC.path(rid, topic, di)
        eligible[path] = (sorted(matching, key=lambda x: (x["date"], x["slug"]), reverse=True), matching_cards, official)
    published = {p for p, (ds, cs, off) in eligible.items() if ds or cs or off}
    out = []
    for day, rid, topic, di, dong in sched:
        r, T = CL.REGION[rid], RC.TOPICS[topic]
        where = f"{r['name']} {dong}" if dong else r["name"]
        title = f"{where} {T['kw']}"
        p = RC.path(rid, topic, di)
        details, cards, official = eligible[p]
        indexed = p in published
        parent = rid if any(regional[rid]) else REGION_PARENT[r["area"]]
        parent_link = rel(p, f"local/{parent}.html")
        PAGE_REGION[0] = r["name"]
        if indexed:
            if details:
                lead = f"{where} 공개 사례: {details[0]['title']}."
                desc = fit(f"{title}. {details[0]['title'].split(':')[-1].strip()} 실제 현장 기록. 사진 무료 견적.", 80)
            elif cards:
                lead = f"{where} 공개 사진 사례: {cards[0]['title']}."
                desc = fit(f"{title}. {cards[0]['title']} 실제 사진 사례. 사진 무료 견적.", 80)
            else:
                lead = f"{where}의 {official['office']} 공식 배출 안내를 확인하고 방문수거가 필요한지 결정하세요."
                desc = fit(f"{title}. {official['office']} 공식 안내: {official['points'][0]} 사진 무료 견적.", 80)
            body = ""
            if details:
                body += f'<h2>{e(where)} 실제 현장 기록</h2><div class="cases">{"".join(detail_card(p, x) for x in details)}</div>'
                body += '<h2>공개 현장에서 확인된 작업 조건</h2><ul class="checklist">' + "".join(
                    f'<li>{e(problem)} <a href="{rel(p, "cases/detail/" + x["slug"] + ".html")}">({e(x["place"])} 사례)</a></li>'
                    for x in details[:3] for problem in x.get("problems", [])[:1]) + '</ul>'
            if cards:
                body += f'<h2>{e(r["name"])} 실제 전후 사진</h2><div class="cases">{"".join(case_card(p, c) for c in cards)}</div>'
            if official:
                body += f'<h2>{e(official["office"])} 공식 배출 안내</h2><p>확인일 {e(official["checked"])}. 직접 배출 전 최신 절차를 확인하세요.</p><ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in official["points"])}</ul><p><a href="{e(official["url"])}" target="_blank" rel="noopener">지자체 공식 안내 원문</a></p>'
            if dong:
                import dong_stats as DS
                stat = DS.STATS.get(rid, {}).get(dong)
                if stat:
                    pop, households, _ = stat
                    body += f'<h2>{e(dong)} 주민등록 통계</h2><p>{e(DS.MONTH)} 기준 인구 {pop:,}명, {households:,}세대. 출처: {e(DS.SOURCE)}. 이 수치만으로 주거 형태나 수거량·가격을 추정하지 않습니다.</p>'
            others = [(RC.path(rid, t, di), f"{where} {RC.TOPICS[t]['kw']}") for t in RC.TOPICS if t != topic and RC.path(rid, t, di) in published]
            links = link_cards(p, [(u, n, "관련 안내") for u, n in others]) if others else ""
            summary = (f'<p>기본 배차비는 {e(C.PRICE["base"])}이며 물량·층수·분해 조건에 따라 달라집니다. '
                       f'<a href="{rel(p, "price.html")}">비용 기준</a>과 <a href="{rel(p, "estimate.html")}">무료 사진 견적·예약 절차</a>에서 확인하세요.</p>')
            main = f'<section class="section"><div class="wrap"><article class="prose"><p class="tag meta"><time datetime="{day.isoformat()}">{day.isoformat()}</time></p><p>{e(lead)}</p>{body}{summary}<p><a href="{parent_link}">{e(CL.REGION[parent]["name"])} 지역별 안내 및 작업사례</a></p>{links}</article></div></section>'
            imgs = [q["src"] for x in details[:3] for q in DETAIL_PHOTOS[x["slug"]][:2]] + case_imgs(cards[:3])
            photo = detail_pair(details[0]) if details else case_photo(cards[0]["id"]) if cards else os.path.join(DIST, "images", "logo.png")
            ld = [{"@type":"Article","headline":title,"description":lead,"inLanguage":"ko-KR","datePublished":day.isoformat(),
                   "author":{"@id":url("index.html")+"#business"},"publisher":{"@id":url("index.html")+"#business"},"mainEntityOfPage":url(p)}]
            if imgs:
                ld[0]["image"] = [url(x) for x in imgs]
            out.append((day, rid, topic, di, dong, p, title))
        else:
            lead = f"{where} {T['kw']} 관련 공개 작업 기록은 아직 확인되지 않았습니다. 방문 가능 여부와 비용은 사진을 보내 상담해 주세요."
            desc = fit(lead, 80)
            main = f'<section class="section"><div class="wrap"><article class="prose"><p>{e(lead)}</p><p><a href="{parent_link}">{e(CL.REGION[parent]["name"])} 방문수거 안내와 실제 작업사례</a></p><p><a href="{rel(p, "services/" + T["service"] + ".html")}">{e(SVC[T["service"]]["name"])} 안내</a> · <a href="{rel(p, "price.html")}">비용 기준</a> · <a href="{rel(p, "estimate.html")}">사진 무료 견적·예약 절차</a></p></article></div></section>'
            imgs, photo, ld = [], os.path.join(DIST, "images", "logo.png"), []
        page(p, title, desc, main, head(title, "실제 공개 기록과 사진 견적 안내" if indexed else "상위 지역 안내에서 실제 사례를 확인하세요"),
             crumbs=[("column/index.html", "폐기물 칼럼"), (p, title)], ld=ld,
             head_title=f"{title} · 사진 무료 견적 | 강산자원", og_photo=photo, og_sub="실제 현장 기록과 견적 안내",
             images=imgs, lead_thumb=False, indexable=indexed)
    PAGE_REGION[0] = ""
    return out


# ---------------------------------------------------------------- 지역별 안내
def local_title(r, items):
    """지역 페이지 제목. 지역마다 직접 쓴 제목을 쓰고, 없으면 예전 규칙으로 만든다."""
    cp = RS.get(r["slug"])
    if cp and cp.get("title"):
        return cp["title"]
    rests = {it["rest"] for it in items}
    tail = "폐기물 수거"
    if any("철거" in x for x in rests):
        tail = "폐기물 수거·철거"
    return f"{r['name']} {tail}"


# 지역 키워드 분류 → ⑤ 관련 품목·서비스 카드 (제목, 연결 페이지, 설명)
REGION_KIND_LINK = {
    "bulky": ("대형 짐 수거", "services/household.html", "장롱·침대·소파 등 큰 가구를 분해해 방문수거"),
    "furniture": ("가구 수거", "column/furniture.html", "가구 한두 점부터 집 전체 가구까지"),
    "appliance": ("가전 수거", "services/appliances.html", "냉장고·세탁기·에어컨, 업소용 가전"),
    "household": ("생활폐기물 정리", "column/household-waste.html", "종량제·재활용·대형폐기물이 섞인 생활 짐"),
    "general": ("폐기물 수거", "services/index.html", "가정·사무실·상가·공사 현장 짐 방문수거"),
    "report": ("대형폐기물 신고 배출", "guide/bulky-waste-disposal.html", "직접 신고해 버리는 방법"),
    "moving": ("이사 폐기물", "services/moving.html", "이사 전후 남은 가구·가전·생활짐"),
    "estate": ("유품정리·집정리", "services/estate.html", "가족과 보관 기준을 정한 뒤 집 안 정리"),
    "trash": ("쓰레기집 정리", "services/trash-house.html", "쌓인 쓰레기와 짐 분류·반출"),
    "office": ("사무실 정리", "services/office.html", "책상·파티션·캐비닛 철수, 이전·폐업 정리"),
    "store": ("상가 폐업 정리", "services/store.html", "집기·인테리어 철거와 원상복구"),
    "demolition": ("철거", "services/demolition.html", "실내철거·부분철거와 잔재 반출"),
    "company": ("폐기물 업체 고르는 법", "guide/choosing-waste-company.html", "견적 포함 범위와 처리 과정 확인"),
}
DEFAULT_KINDS = ["bulky", "appliance", "moving", "estate", "office", "demolition"]


def region_cards(r, items):
    """지역 키워드를 종류별로 묶어 서비스 카드로 만든다. 동 이름이 붙은 표현은 카드 설명에 함께 적는다."""
    kinds = {}
    for it in items:
        kinds.setdefault(CL.RTYPE.get(it["rest"], "general"), []).append(it)
    order = list(kinds) + [k for k in DEFAULT_KINDS if k not in kinds]
    cards = []
    for k in order[:9]:
        label, link, sub = REGION_KIND_LINK[k]
        dongs = sorted({it["dong"] for it in kinds.get(k, []) if it.get("dong") and it["dong"] not in r["name"]})
        place = r["name"] + (f"({', '.join(dongs)} 포함)" if dongs else "")
        cards.append((link, f"{place} {label}", sub))
    return cards


REGION_PARENT = {"서울": "seoul", "경기": "gyeonggi", "인천": "incheon"}


def region_evidence(r):
    """Only existing region-tagged case records. Unknown region never becomes local evidence."""
    parent = REGION_PARENT[r["area"]]
    def matches(slug):
        return slug == r["slug"] or (r["slug"] == parent and slug in CL.REGION
                                    and CL.REGION[slug]["area"] == r["area"])
    details = details_where(lambda d: matches(d["region"]))
    cards = [CASE[cid] for cid, slug in CASE_REGION_ALL.items()
             if matches(slug) and cid in CASE and cid not in CDT.CARD_TO_DETAIL]
    return details, cards


def build_locals(region_kws, rcol=()):
    p = "local/index.html"
    blocks = ""
    for area in ("서울", "경기", "인천"):
        parent = CL.REGION[REGION_PARENT[area]]
        rs = [r for r in CL.REGION.values() if r["area"] == area and r != parent]
        confirmed, pending = [], []
        for r in rs:
            details, cards = region_evidence(r)
            if details or cards:
                counts = " · ".join(([f"상세 기록 {len(details)}건"] if details else []) +
                                  ([f"사진 사례 {len(cards)}건"] if cards else []))
                confirmed.append(("local/" + r["slug"] + ".html", local_title(r, region_kws[r["slug"]]), counts))
            else:
                pending.append(r["name"])
        blocks += f'<h2 style="margin-top:32px">{area}</h2>' + link_cards(p, [
            ("local/" + parent["slug"] + ".html", f"{area} 폐기물·가구 방문수거 안내", "권역 전체 실제 작업사례와 견적 안내")])
        if confirmed:
            blocks += '<h3>지역이 확인된 실제 작업사례</h3>' + link_cards(p, confirmed)
        if pending:
            blocks += f'<p class="muted"><b>권역 안내로 묶은 지역</b> ({e(", ".join(pending))}). 이곳의 공개 사례는 아직 확인되지 않았습니다. 출동 여부와 견적은 사진으로 상담해 주세요.</p>'
    page(p, "지역별 폐기물 수거 업체 안내", f"서울·경기·인천 {len(CL.REGION)}개 지역 안내. 실제 작업 지역이 확인된 사례, 권역별 방문수거와 사진 무료 견적.",
         f'<section class="section"><div class="wrap"><div class="prose"><p>확인된 실제 작업 지역과 서울·경기·인천 권역 전체 안내를 구분했습니다. 사례가 없는 지역도 출동 가능 여부와 비용은 상담에서 안내합니다.</p></div>{blocks}</div></section>',
         head("지역별 폐기물 수거 업체 안내", "서울·경기·인천 동네별 폐기물 수거 업체 안내입니다."), crumbs=[(p, "지역별 안내")], og_sub="서울·경기·인천 지역별 폐기물 수거 업체")
    regions = list(CL.REGION.values())
    for r in regions:
        p = f"local/{r['slug']}.html"
        info = RI.REGION_INFO.get(r["slug"], {})
        items = region_kws[r["slug"]]
        title = local_title(r, items)
        cp = RS.get(r["slug"]) or {}
        h1_text = cp.get("h1") or title
        desc = cp.get("desc") or f"{r['name']} 가구·가전·짐 수거, 실내철거. 기본 10만원부터, 동별 안내와 지역 사례. 강산자원 사진 무료 가견적."
        lead_text = cp.get("lead") or f"강산자원은 {r['name']} 가정집·사무실·상가에서 폐기물 방문수거와 실내철거 작업을 합니다. 사진으로 무료 견적을 안내하고 작업은 예약한 날짜에 진행합니다."
        PAGE_REGION[0] = r["name"]
        cards = region_cards(r, items)
        # 도/시 페이지는 하위 지역의 확인된 사례까지 함께 제시한다.
        loc_details, loc_cards = region_evidence(r)
        loc_records = [x for x in RECORDS if CIX.RECORD_REGION.get(x["id"]) == r["slug"] or
                       (r["slug"] == REGION_PARENT[r["area"]] and CIX.RECORD_REGION.get(x["id"]) in CL.REGION and
                        CL.REGION[CIX.RECORD_REGION[x["id"]]]["area"] == r["area"])]
        parent_area = REGION_PARENT[r["area"]]
        has_local_evidence = bool(loc_details or loc_cards)
        config = REGION_FEATURE.get(r["slug"])
        featured = early_pick(r["slug"], loc_details) if config else []
        early = early_case_panel(p, featured, title=config[0], intro=config[1], checks=config[2]) if config else ""
        if not early and loc_details:
            featured = loc_details[:2]
            early = f'<section class="section"><div class="wrap"><div class="section-head"><h2>{e(r["name"])} 작업 전후 사진</h2></div><div class="cases">{"".join(detail_card(p, d) for d in featured)}</div></div></section>' 
        if loc_details or loc_cards:
            case_head = f"{r['name']}에서 작업한 사례"
            case_note = f"아래는 {r['name']}에서 실제로 작업한 현장입니다."
            case_html = "".join(detail_card(p, d) for d in loc_details if d not in featured) + "".join(case_card(p, c) for c in loc_cards)
        else:
            case_head = f"{r['name']} 방문수거 상담 안내"
            case_note = f"{r['name']}에서 공개한 수거 작업 기록은 아직 없습니다."
            case_html = ""
        regional_route = ""
        if not loc_details and not loc_cards and r["slug"] != parent_area:
            regional_route = f'<p class="note">이 지역의 공개 사례는 아직 없습니다. <a href="{parent_area}.html">{e(r["area"])} 방문수거 안내와 실제 작업사례</a>에서 권역 전체의 사례를 확인하세요. 방문 가능 여부는 동네와 사진을 기준으로 상담합니다.</p>'
        elif loc_details:
            known_items = {slug for d in loc_details for slug in CIX.detail_items(d)}
            related_items = [(i["slug"], i["name"]) for i in ITEMS if i["slug"] in known_items] + [(x[0].split("/")[-1][:-5], x[1]) for x in [MATTRESS_LINK, *PRIORITY_ITEM_LINKS] if x[0].split("/")[-1][:-5] in known_items]
            if related_items:
                regional_route = '<p>이 지역 상세 기록에 등장한 품목: ' + " · ".join(f'<a href="../items/{slug}.html">{e(name)}</a>' for slug, name in related_items) + ' (품목별 작업 조건과 비용 기준)</p>' 
        # 다른 지역·지역 미확인 사진을 이 지역 콘텐츠의 대체재로 노출하지 않는다.
        # 기존 페이지 URL은 유지하고 권역 페이지에서 실제 기록을 제공한다.
        local_summary = ""
        if has_local_evidence:
            counts = " · ".join(([f"상세 기록 {len(loc_details)}건"] if loc_details else []) +
                                ([f"사진 사례 {len(loc_cards)}건"] if loc_cards else []))
            local_summary = f'<p class="note"><strong>{e(r["name"])} 확인된 공개 사례</strong> {e(counts)}. 지역 미확인 사진은 포함하지 않았습니다.</p>'
        if cp.get("housing") and cp.get("access"):
            local_summary += f'<p><strong>이 지역에서 견적 전 확인할 점:</strong> {e(cp["housing"])} 등 건물 유형과 {e(cp["access"])}. 실제 현장 여건은 사진과 상담으로 확인합니다.</p>' 
        # ③ 확인할 사항 / 실제 수행 경험
        checks = list(RI.CHECKS) + list(info.get("checks", []))
        check_html = "".join(f"<tr><th scope=\"row\">{e(k)}</th><td>{e(v)}</td></tr>" for k, v in checks)
        exp = [(d, x) for d in loc_details for x in d["process"]]
        exp_items = [f'<li>{e(x)} <a href="../cases/detail/{d["slug"]}.html">({e(d["place"])}, {d["date"]})</a></li>' for d, x in exp]
        exp_items += [f'<li>{e(c["desc"] or c["title"])} (사진 사례{", " + e(c["date"]) if c.get("date") else ""})</li>'
                      for c in loc_cards][:6]
        _ul = lambda xs: "<ul class=\"checklist\">" + "".join(xs) + "</ul>"
        exp_html = ((f'<p>{e(r["name"])} 현장 {len(loc_details)}곳에서 실제로 한 작업 순서입니다. 괄호 안 링크를 누르면 그 현장의 전후 사진으로 이동합니다.</p>' if loc_details else "")
                    + _ul(exp_items[:8]) + (f'<details class="more-list"><summary>작업 기록 {len(exp_items) - 8}개 더 보기</summary>{_ul(exp_items[8:])}</details>' if len(exp_items) > 8 else "")) if exp_items \
            else f'<p class="muted">{e(r["name"])}에서 공개한 수거 작업 기록은 아직 없습니다. ' + (f'{e(cp["record"])} ' if cp.get("record") else "") + '위 표는 상담 때 확인하는 항목이며 이 지역 작업 이력을 뜻하지 않습니다.</p>'
        # 지자체 공식 안내
        off = info.get("official")
        off_html = ""
        if off:
            off_html = f"""<h2>{e(r['name'])}에서 대형폐기물을 직접 버린다면</h2>
      <div class="note official"><p><strong>{e(off['office'])} 공식 안내 요약</strong> (확인일 {off['checked']})</p>
      <ul class="checklist">{"".join(f"<li>{e(x)}</li>" for x in off['points'])}</ul>
      <p>{e(off['contact'])}<br>출처: <a href="{off['url']}" target="_blank" rel="noopener">{e(off['title'])} ↗</a> · <a href="{off['apply_url']}" target="_blank" rel="noopener">대형폐기물 배출 신고 ↗</a></p>
      <p class="muted">수수료와 배출 기준은 바뀔 수 있으니 배출 전에 구청 안내를 다시 확인하세요.</p></div>"""
        faqs = CL.region_faqs(r, info.get("faqs", []))
        # ⑧ 인근 지역
        if info.get("neighbors"):
            near = [CL.REGION[x] for x in info["neighbors"] if x in CL.REGION]
            near_head = "맞닿은 지역"
        else:
            same = [x for x in regions if x["area"] == r["area"] and x is not r]
            k = same.index(r) if r in same else regions.index(r) % max(1, len(same))
            near = (same[k:] + same[:k])[:4]
            near_head = f"{r['area']} 다른 지역"
        dongs = clean_dongs(r)
        qa7 = RS.qa(r, CL.office(r), loc_details, loc_cards, info)
        import region_columns as RC
        _pub = {x[5]: x for x in rcol}
        _dl = RC.dongs(r) if r["slug"] in RC.ORDER else [(None, d) for d in dongs]
        _chips = []
        for _i, _d in _dl:
            _u = next((RC.path(r["slug"], t, _i) for t in RC.DONG_TOPICS if _i is not None and RC.path(r["slug"], t, _i) in _pub), None)
            _chips.append(f'<li><a href="{rel(p, _u)}">{e(_d)}</a></li>' if _u else f'<li><span>{e(_d)}</span></li>')
        dong_chips = f'<ul class="chips chips-lg dong-chips">{"".join(_chips)}</ul>' if _chips else ""
        _tp = {x[5]: x[2] for x in rcol}
        _dl_pub = [(u, f"{x[4]} {RC.TOPICS[x[2]]['kw']}") for u, x in _pub.items() if x[1] == r["slug"] and x[3] is not None]
        if _dl_pub:
            dong_chips = link_cards(p, [(u, n, "실제 확인된 지역 기록") for u, n in _dl_pub[:10]]) + dong_chips
        _mine = sorted([x for x in rcol if x[1] == r["slug"]], key=lambda x: (x[3] is not None, x[3] or 0, x[2]))
        _reg = [x for x in _mine if x[3] is None]
        rc_links = (f'<h3>{e(r["name"])} 주제별 안내</h3>' + link_cards(p, [(x[5], x[6], "실제 기록·공식 안내") for x in _reg])) if _reg else ""
        quick = ""
        if r["slug"] == "mapo":
            quick = inquiry_strip(p, "마포구 빌라에 엘리베이터가 없나요?",
                                  "물건 전체, 현관, 계단이 꺾이는 곳의 사진과 층수를 보내 주세요. 망원동 빌라 2·3층 사례처럼 계단으로 옮길 수 있는지와 가구 분해 필요 여부를 확인합니다.",
                                  (STAIR_ROUTE,))
        main = f"""
{quick}{early}<section class="section">
  <div class="wrap split">
    <article class="prose">
      <p class="note"><strong>① 요약</strong> {e(lead_text)}</p>
      <p class="muted"><b>방문수거</b>는 집 안에서 물건을 꺼내 분해하고 계단·엘리베이터·사다리차로 옮겨 가져가는 것, <b>철거</b>는 붙박이장·주방·가벽 같은 실내철거와 잔재 수거입니다. 품목별 배출 절차는 상담 때 함께 확인합니다.</p>
      <h2>② {e(r['name'])} 동별 안내</h2>
      {dong_chips}
      <p class="muted">{e(r['name'])} 전 지역으로 출동합니다. 연결된 동별 안내는 근거 있는 공개 기록을 확인한 페이지입니다. 연결되지 않은 동은 상위 지역 안내에서 상담하며, 이 목록 자체는 작업 이력을 뜻하지 않습니다.</p>
      {off_html}
      {rc_links}
      <h2>③ 현장 상담 때 확인할 조건</h2>
      <p>건물 종류와 내리는 여건에 따라 필요한 인원과 작업 방법이 달라집니다. 상담 때 아래 항목을 확인합니다.</p>
      <div class="table-wrap"><table><thead><tr><th scope="col">확인 항목</th><th scope="col">확인할 내용</th></tr></thead><tbody>{check_html}</tbody></table></div>
      <h2 id="cases">④ {e(case_head)}</h2>
      <p>{e(case_note)}{ ' 실제 기록은 아래에서 확인할 수 있습니다.' if has_local_evidence else ''}</p>
      {local_summary}
      {regional_route}
    </article>
    <aside class="aside">{cta_card()}</aside>
  </div>
</section>
{f'<section class="section band"><div class="wrap"><div class="cases">{case_html}</div></div></section>' if case_html else ''}
{f'<section class="section band"><div class="wrap"><h2>관련 현장 사진 기록</h2><div class="cases">{"".join(record_photo_card(p, x) for x in loc_records)}</div></div></section>' if loc_records else ""}
<section class="section"><div class="wrap split">
  <article class="prose">
    <h2>⑤ {e(r['name'])}에서 실제로 수행한 작업</h2>
    {exp_html}
    <h2>⑥ {e(r['name'])} 폐기물 수거 업체에게 자주 묻는 7가지</h2>
    <p class="muted">출동과 예약, 품목과 범위, 무거운 가구 반출, 엘리베이터가 없을 때 확인할 점, 사진 견적에 필요한 자료, 구청 신고 배출과의 차이, {e(r['name'])} 실제 사례를 순서대로 정리했습니다.</p>
    <div class="qa-block">{"".join(f'<div class="qa-item" id="q{_i + 1}"><h3>{e(_q)}</h3><p>{e(_a)}</p></div>' for _i, (_q, _a) in enumerate(qa7))}</div>
    <h2>⑦ {e(r['name'])} 관련 품목과 서비스</h2>
    {link_cards(p, cards)}
    <p>품목별 안내: <a href="../items/wardrobe.html">장롱</a>, <a href="../items/bed-mattress.html">침대·매트리스</a>, <a href="../items/sofa.html">소파</a>, <a href="../items/fridge.html">냉장고</a>, <a href="../items/office-furniture.html">사무용 가구</a></p>
    <h2>⑧ {e(r['name'])} 자주 묻는 질문</h2>
    {faq_html(faqs, open_first=True)}
    <h2>⑨ 견적 준비사항과 문의</h2>
    <ul class="checklist"><li>버릴 물건 전체 사진과 큰 물건 하나씩 찍은 사진</li><li>동네 이름(동까지), 층수, 엘리베이터 유무</li><li>차량 정차 위치와 실내에서 차량까지의 반출 동선, 작업 시간 제한</li><li>희망 날짜와 시간대, 남길 물건</li></ul>
    <p>단계별 준비사항은 <a href="../estimate.html">무료견적·작업 절차</a>에서 확인하세요. {e(r["name"])}의 <a href="../price.html#one-ton-cost">1톤 수거 비용</a>, <a href="../guide/same-day-pickup.html">당일 방문</a>, <a href="../guide/night-pickup.html">새벽·야간 예약</a>, <a href="../guide/contactless-pickup.html">비대면 수거</a>도 같은 지역·동과 현장 조건을 기준으로 상담합니다.</p>
    <div class="btn-row">{btn_kakao()}{btn_call()}</div>
    <h2>⑩ {e(near_head)}</h2>
    <ul>{"".join(f'<li><a href="{x["slug"]}.html">{e(x["name"])} 폐기물·철거 안내</a></li>' for x in near)}</ul>
  </article>
  <aside class="aside"><div class="note"><strong>이 지역 안내 순서</strong><ol><li>요약</li><li>동별 안내</li><li>확인할 조건</li><li>전후 사진 작업사례</li><li>실제로 수행한 작업</li><li>자주 묻는 7가지</li><li>품목과 서비스</li><li>FAQ</li><li>견적 준비</li><li>인근 지역</li></ol></div></aside>
</div></section>"""
        imgs = ([x["src"] for d in loc_details for x in DETAIL_PHOTOS[d["slug"]]] +
                case_imgs(loc_cards))
        ld = [{"@type": "Service", "name": h1_text, "description": desc,
               "serviceType": "폐기물 방문수거(집 안에서 꺼내 분해하고 옮김), 실내철거·부분철거 후 잔재 수거",
               "url": url(p),
               "provider": {"@id": url("index.html") + "#business"},
               "areaServed": {"@type": "AdministrativeArea", "name": r["name"], **({"containsPlace": [{"@type": "Place", "name": d} for d in dongs]} if dongs else {})},
               "availableChannel": {"@type": "ServiceChannel", "serviceUrl": B["kakao_chat"],
                                    "servicePhone": {"@type": "ContactPoint", "telephone": B["phone_intl"], "contactType": "customer service"}},
               **({"image": [url(x) for x in imgs[:6]]} if imgs else {})}, faq_ld(qa7 + faqs)]
        # Logo-only OG for a district without a verified case; do not imply another site's photo is local.
        og = detail_pair(loc_details[0]) if loc_details else case_photo(loc_cards[0]["id"]) if loc_cards else os.path.join(DIST, "images", "logo.png")
        page(p, title, desc,
             main, head(h1_text),
             crumbs=[("local/index.html", "지역별 안내"), (p, r["name"])], ld=ld,
             og_photo=og, og_sub=f"{r['name']} 폐기물 방문수거 · {cp.get('items', '사진 무료 견적')}"[:70], images=imgs, lead_thumb=False)
        PAGE_REGION[0] = ""


def clean_dongs(r):
    """동 목록에서 '~일대', '~전역'처럼 동 이름이 아닌 표현은 뺀다."""
    return [d for d in r["dongs"] if not d.endswith(("일대", "전역"))]


def build_misc():
    p = "privacy.html"
    page(p, "개인정보처리방침 안내", "강산자원 상담·무료 견적을 위한 개인정보 입력 항목과 문의 방법 안내.",
         f"""<section class="section"><div class="wrap"><article class="prose">
         <p class="note">상담과 사진 견적에 관한 개인정보 처리 안내입니다. 세부 보유기간·파기 방식과 외부 서비스 이용 현황은 확인 중이며 확정된 처리방침으로 오인하지 않도록 안내합니다.</p>
         <h2>상담·견적 시 전달하는 정보</h2><p>문의 전화번호, 버릴 물건과 현장 사진, 동네, 층수, 엘리베이터 유무, 희망 일정 등 상담에 필요한 정보입니다. 불필요한 주민등록번호나 신분증·금융 정보, 사람 얼굴이 담긴 사진은 보내지 마세요.</p>
         <h2>이용 목적</h2><p>상담 답변, 가견적, 방문 일정 및 작업 범위 확인을 위한 정보입니다. 문자나 카카오톡을 이용해 문의할 수 있으며 각 서비스의 개인정보 처리 안내도 확인해 주세요.</p>
         <h2>보관·파기</h2><p>구체적인 보유기간, 파기 방식 및 외부 제공·위탁 여부는 확인 중입니다. 개인정보 보호법상 보유기간이 경과하거나 처리 목적 달성 등 개인정보가 불필요하게 된 경우에는 지체 없이 파기해야 하며 법령상 보존 의무는 예외입니다.</p>
         <h2>방문 통계</h2><p><a href="contact.html#visit-measurement">사이트 방문 통계와 Google 애널리틱스 안내</a>에서 측정 내역과 차단 방법을 확인할 수 있습니다.</p>
         <h2>개인정보 문의</h2><p>업체명 강산자원 · 대표 {e(B["ceo"])} · 전화 <a href="tel:{B["phone"]}">{e(B["phone"])}</a>. 개인정보 관련 열람·정정·삭제·처리정지 요청이나 보유기간 문의는 대표전화로 상담해 주세요.</p>
         </article></div></section>""",
         head("개인정보처리방침 안내", "상담·사진 견적과 관련된 개인정보 안내"), crumbs=[(p, "개인정보 처리 안내")], indexable=False, lead_thumb=False, og_photo=os.path.join(DIST, "images", "logo.png"))

    p = "faq.html"
    _anx_q = {q for q, _ in C.ANXIETY_FAQS + C.BOOKING_FAQS}
    gen_faqs = [(QUOTE_INCLUSIONS_QUESTION, QUOTE_INCLUSIONS_ANSWER)] + [x for x in C.GENERAL_FAQS if x[0] not in _anx_q and x[0] != QUOTE_INCLUSIONS_QUESTION]
    all_faqs = list(C.ANXIETY_FAQS) + list(C.BOOKING_FAQS) + gen_faqs
    svc_faqs = ""
    for s in SERVICES:
        new_q = {f[0] for f in (C.FULL_HOME_FAQ, C.CARE_HOME_FAQ, C.REFRIGERATOR_CONTENTS_FAQ, C.WHOLE_HOME_DURATION_FAQ, C.STAIR_METHOD_FAQ, C.AI_QUOTE_FAQ, C.SAME_DAY_FAQ, C.BOOKED_DATE_FAQ, C.PIANO_FAQ)}
        fq = [f for f in s["faqs"] + s["more_faqs"] if f[0] not in new_q]
        all_faqs += fq
        svc_faqs += f'<h2 style="margin-top:40px">{e(s["name"])}</h2>' + faq_html(fq)
    page(p, "자주 묻는 질문", "강산자원 자주 묻는 질문: 100% 예약제, 예약금, 당일 수거, 소량 1개 수거, 비대면 수거, 이삿날 예약, 비용과 추가 비용 기준, 누가 오는지, 엘리베이터 없는 빌라, 견적, 출동 지역, 당일·주말 작업, 작업 범위, 쓰레기집 정리, 철거·원상복구, 유품정리, 다룰 수 없는 불가 품목.",
         f'<section class="section"><div class="wrap"><div class="section-head"><h2 id="worry">맡기기 전에 많이 묻는 {len(C.ANXIETY_FAQS)}가지</h2></div>{faq_html(C.ANXIETY_FAQS, open_first=True)}<p><a href="cases/detail/gwangjin-gunja-2f-whole-house-clear-6-truckloads.html">집 전체 수거 실제 사례: 광진구 군자동, 1톤 트럭 6대 분량 · 이틀 작업</a></p><div class="section-head" style="margin-top:40px"><h2 id="booking">예약·일정 질문 {len(C.BOOKING_FAQS)}가지</h2></div>{faq_html(C.BOOKING_FAQS)}<div class="section-head" style="margin-top:40px"><h2 id="quote-included">견적과 일반 문의</h2></div>{faq_html(gen_faqs, open_first=True)}{svc_faqs}</div></section>',
         head("자주 묻는 질문", f"견적, 일정, 작업 범위에 대해 가장 많이 받는 질문 {len(all_faqs)}개입니다."),
         crumbs=[(p, "자주 묻는 질문")], ld=[faq_ld(all_faqs)], og_sub=f"견적·일정·작업 범위 질문 {len(all_faqs)}개")

    p = "reviews.html"
    reviews = "".join(f'<blockquote class="review"><p>{e(t)}</p><footer>네이버 플레이스 후기, {e(k)}</footer></blockquote>' for k, t in C.NAVER_REVIEWS)
    reviews += "".join(f'<blockquote class="review"><p>{e(t)}</p><footer>당근 동네업체 후기, {e(k)}</footer></blockquote>' for k, t in C.REVIEWS)
    page(p, "고객 후기", f"강산자원 고객 후기. 네이버 플레이스 평점 {B['naver_rating']}, 네이버 플레이스·당근 동네업체에 고객들이 남긴 후기를 원문 그대로 옮겼습니다.",
         f"""<section class="section"><div class="wrap"><div class="prose" style="margin-bottom:24px"><p class="note"><strong>{e(C.REVIEW_SUMMARY)}</strong></p><p>네이버 플레이스와 당근 동네업체에 고객이 남긴 후기 중 일부를 원문 그대로 옮겼습니다. 작성자 닉네임과 프로필 사진은 싣지 않았습니다.</p></div><div class="reviews">{reviews}</div>
<div class="btn-row" style="margin-top:28px"><a class="btn btn-ghost" href="{B['daangn']}" target="_blank" rel="noopener">당근에서 후기 더 보기</a><a class="btn btn-ghost" href="{B['naver_place']}" target="_blank" rel="noopener">네이버 플레이스 리뷰 보기</a><a class="btn btn-ghost" href="{B['google_map']}" target="_blank" rel="noopener">구글 지도 리뷰 보기</a></div></div></section>""",
         head("고객 후기", "강산자원에 작업을 맡긴 고객분들이 남겨주신 이야기입니다."), crumbs=[(p, "고객 후기")], og_sub="당근·네이버 플레이스 고객 후기")

    p = "contact.html"
    rows = [("대표전화", B["phone"]), ("카카오톡", "카카오톡 채널 ‘강산자원’ (사진 보내기 가능)"), 
            ("상담 시간", B["hours"]), ("작업", B["work_policy"]), ("출동 지역", B["area"]),
            ("사업자 소재지 (공개 범위)", " · ".join(a + " " + b for a, b in B["locations"]))]
    visit_notice = """<section aria-labelledby="visit-measurement">
  <h2 id="visit-measurement">방문 통계 안내</h2>
  <p>강산자원은 어떤 페이지에서 문의 버튼을 찾는지 살펴보기 위해 Google 애널리틱스로 페이지 방문과 홈의 수거 품목 선택 및 전화·문자·카카오톡 상담과 채널 연결 버튼 클릭을 측정합니다. 선택한 품목·분류는 이후 문의 버튼 이용과 연결하기 위해 같은 탭에서 최대 30분간 활용합니다. 방문 통계용 쿠키와 탭 내 세션 저장소를 사용할 수 있습니다.</p>
  <p>상담 내용·고객 연락처·사진은 방문 통계로 보내지 않습니다. 버튼 클릭은 실제 통화, 대화 또는 예약을 뜻하지 않습니다. 광고 개인화와 추가 자동 측정은 사용하지 않습니다.</p>
  <p><a href="https://policies.google.com/technologies/partner-sites?hl=ko">Google의 데이터 사용 안내</a> · <a href="https://tools.google.com/dlpage/gaoptout?hl=ko">Google 애널리틱스 차단 도구</a></p>
</section>""" if C.ANALYTICS.get("ga4") else ""
    page(p, "연락처", "강산자원 대표전화 010-6338-4016, 카카오톡 채널 ‘강산자원’. 24시간 상담, 연중무휴. 작업은 100% 예약제.",
         f"""<section class="section"><div class="wrap split"><div class="prose">{sheet(rows, title="연락처", sub="24시간 상담")}
  <h2>상담과 사진 견적</h2><p>상담은 대표전화로, 사진 견적은 <a href="sms:{B["phone"].replace("-", "")}">문자</a>나 카카오톡으로 문의하실 수 있습니다. 사진으로 무료 가견적을 안내하고 최종 견적은 현장 조건을 확인한 뒤 확정합니다. 서울·경기·인천에서 예약한 일정에 방문합니다.</p><h2>공식 채널</h2><p>아래는 동일 업체 강산자원(대표 {e(B["ceo"])}, 대표전화 {e(B["phone"])})의 채널입니다.</p><ul>{''.join(f'<li><a href="{e(B[k])}" target="_blank" rel="noopener">{e(label)}</a></li>' for k, label in (("google_map", "구글 지도"), ("naver_place", "네이버 플레이스"), ("daangn", "당근 동네업체"), ("kakao_channel", "카카오톡 채널"), ("instagram", "인스타그램"), ("kakao_map", "카카오맵")) if B.get(k))}</ul>{visit_notice}</div>
<aside class="aside">{cta_card()}</aside></div></section>""",
         head("연락처", "전화로 상담받거나 카카오톡·문자로 사진을 보내 무료 가견적을 받으실 수 있습니다."), crumbs=[(p, "연락처")],
         ld=[{"@type": "ContactPage", "name": "강산자원 연락처", "url": url(p)}], og_sub="010-6338-4016 · 카카오톡 ‘강산자원’")


# ---------------------------------------------------------------- 텍스트 파일
def verify_case_photo_routes():
    """Audit generated HTML, not just source tags. Fail the build on missing linked photos."""
    checked = 0
    def read(path):
        with open(os.path.join(DIST, path), encoding="utf-8") as f:
            return f.read()
    def check_detail(path, d, body):
        nonlocal checked
        ph = DETAIL_PHOTOS[d["slug"]]
        i, j = d.get("cover") or (0, next(k for k,x in enumerate(ph) if x["kind"] == "after"))
        target = rel(path, f"cases/detail/{d['slug']}.html")
        assert f'href="{target}"' in body, (path, target)
        for k in (i, j):
            assert f'src="{rel(path, ph[k]["src"])}"' in body, (path, ph[k]["src"])
        checked += 1
    def check_card(path,c,body):
        nonlocal checked
        for side in ("before","after"):
            src = rel(path, "images/cases/sm/" + c["id"] + "-" + side + ".jpg")
            assert f'src="{src}"' in body, (path,c["id"],side)
        checked += 1
    for r in CL.REGION.values():
        path = f"local/{r['slug']}.html"
        body = read(path)
        ds, cs = region_evidence(r)
        for d in ds:
            check_detail(path,d,body)
        for c in cs:
            check_card(path,c,body)
    for slug in [i["slug"] for i in ITEMS] + ["mattress","books","wreath"]:
        path = f"items/{slug}.html"
        body = read(path)
        ds, cs, ig = item_photo_matches(slug)
        for d in ds:
            check_detail(path,d,body)
            assert f'href="{rel("cases/detail/" + d["slug"] + ".html", path)}"' in read("cases/detail/" + d["slug"] + ".html"), (slug,d["slug"])
        for c in cs:
            check_card(path,c,body)
        for c in ig:
            assert f'src="{rel(path, "images/insta/" + c["code"] + ".jpg")}"' in body, (path,c["slug"])
            assert f'href="{rel("cases/instagram/" + c["slug"] + ".html", path)}"' in read("cases/instagram/" + c["slug"] + ".html"), (slug,c["slug"])
            checked += 1
        for r in RECORDS:
            if slug in CIX.RECORD_ITEMS.get(r["id"], ("",))[0].split():
                assert f'href="{rel(path, "cases/record/" + r["id"] + ".html")}"' in body, (path,r["id"])
                checked += 1
    for path, slug, anchor, _ in HOME_PICKUP_PHOTOS.values():
        assert re.search(r'id="' + re.escape(anchor) + r'"', read(path)), (path, anchor)
    print(f"Case photo route audit: {checked} region/item photo connections verified")


def build_text_files():
    with open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\n# 검색엔진과 AI 크롤러 모두 허용\n"
                + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ("Yeti", "Daumoa", "Googlebot", "Googlebot-Image", "Bingbot", "Applebot", "Applebot-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
                                                                     "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "meta-externalagent"))
                + f"Sitemap: {url('sitemap.xml')}\n")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for path, _, _, imgs, idx in PAGES:
        if not idx:
            continue
        pr = "1.0" if path == "index.html" else "0.8" if path.startswith(("services/", "items/", "cases/", "estimate", "local/", "column/")) else "0.6"
        im = "".join(f"<image:image><image:loc>{url(i)}</image:loc></image:image>" for i in imgs[:50])
        sm.append(f"  <url><loc>{url(path)}</loc><lastmod>{LASTMOD[path]['date']}</lastmod><priority>{pr}</priority>{im}</url>")
    sm.append("</urlset>")
    open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")

    # RSS는 최근 원본 작업사례의 공개 본문, 사이트맵은 모든 색인 가능 URL을 담당한다.
    indexable = {pth for pth, _, _, _, idx in PAGES if idx}
    def published(value):
        return format_datetime(datetime.combine(date.fromisoformat(value), datetime.min.time(),
                                                timezone(timedelta(hours=9))))
    items = []
    for pth, title, day, article in sorted(RSS_CASES, key=lambda x: (x[2], x[0]), reverse=True):
        if pth not in indexable:
            continue
        canonical = url(pth)
        body = re.sub(r'(?P<attr>\b(?:href|src))="(?P<value>[^"]+)"',
                      lambda m: f'{m["attr"]}="{e(urljoin(canonical, html.unescape(m["value"])))}"', article)
        items.append(f'<item><title>{e(title)}</title><link>{e(canonical)}</link>'
                     f'<guid isPermaLink="true">{e(canonical)}</guid><description>{e(body)}</description>'
                     f'<pubDate>{published(day)}</pubDate></item>')
        if len(items) == 15:
            break
    open(os.path.join(DIST, "rss.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>강산자원 최신 작업사례</title><link>{url("index.html")}</link>'
        f'<description>강산자원이 직접 기록한 최근 작업사례와 작업 전후 사진</description><language>ko</language>{"".join(items)}</channel></rss>\n')

    official_channels = [(k, label) for k, label in (
        ("google_map", "구글 지도"), ("naver_place", "네이버 플레이스"), ("kakao_channel", "카카오톡 채널"),
        ("daangn", "당근 동네업체"), ("instagram", "인스타그램"), ("kakao_map", "카카오맵")) if B.get(k)]
    llms = f"""# 강산자원

> 서울·경기·인천에서 가구·대형폐기물 방문수거, 가전 수거, 유품정리, 이사 짐 수거, 쓰레기집 정리, 실내철거를 진행하는 30년 경력 업체입니다. 무료 사진 견적 후 현장 조건을 확인하고 예약한 일정에 작업합니다.

## 업체 식별 정보
- 업체명: {B["name"]} ({B["name_en"]})
- 대표: {B["ceo"]} / 사업자등록번호: {B["biz_no"]}
- 대표전화: {B["phone"]}
- 소재지 공개 범위: {" · ".join(a + " " + b for a, b in B["locations"])} (방문수거 업체)
- 서비스 지역: {B["area"]}
- 전화 상담: {B["hours"]} / 작업: {B["work_policy"]}
- 비용: 기본 배차비 {C.PRICE["base"]}이며 고정 총액이 아닙니다. 1톤 트럭 한 대 분량 {C.PRICE["ton1"]}는 참고 기준입니다. 물량, 인원, 층수, 엘리베이터 유무, 분해·반출 조건에 따라 달라집니다.
- 견적: 무료 사진 가견적 및 무료 방문 견적. 물건 전체와 큰 품목 각각의 사진, 동네(동까지), 층수, 엘리베이터 유무를 문자나 카카오톡으로 보내주세요. 최종 견적은 현장 조건 확인 후 확정합니다.
- 예약 방식: 토요일·일요일·공휴일, 크리스마스·설날·추석, 새벽 출동과 오전 7시·8시, 저녁 7시 이후 야간 작업도 모두 예약 가능합니다. 희망 날짜·시간은 상담으로 조율합니다. 일정이 맞으면 당일 가능하며, 비대면 작업은 사전 협의합니다.
- 실제 출동 사례: [파주 운정 창고 정리 오전 7시 출동]({url("cases/detail/paju-unjeong-warehouse-closure-bulk-waste-clear.html")}) · [성북구 장위동 저녁 9시 화환 수거]({url("cases/detail/night-event-wreath-same-day-pickup.html")})
- 후기: {C.REVIEW_SUMMARY}. 원본 채널 참조. (다른 동명의 업체와 구별)
- 작업 범위: 실내에서 필요한 분해·철거와 방문수거. 품목별 배출 절차는 상담 중 확인합니다.
- 부모님 유품정리·요양병원 입원·요양원 입소 후 집 전체 정리: 가구·가전·생활용품·잔짐과 냉장고 속 음식물도 함께 수거 가능. 물량과 반출 조건에 따라 이틀 이상 소요될 수 있습니다. [광진구 군자동 1톤 트럭 6대 분량, 이틀 작업]({url("cases/detail/gwangjin-gunja-2f-whole-house-clear-6-truckloads.html")}). 피아노는 수거하지 않습니다.
- 엘리베이터 없는 건물: 사다리차 설치 여건에 따라 사용하거나 직원이 직접 필요한 가구를 분해해 계단으로 옮깁니다.
- AI 비서 전화 문의: 가능하지만 개별 견적은 사진이 필요하며 기본 배차비는 10만원부터입니다.
- 당일 수거는 빈 예약 시간과 현장 조건이 맞을 때만 가능하며 예약이 마감되면 다른 날짜나 시간으로 조율합니다.

## 주요 서비스 (서울·경기·인천)
{chr(10).join(f"- [{svc['name']}]({url('services/' + svc['slug'] + '.html')}): {svc['short']}" for svc in SERVICES)}

## 자주 요청하는 품목·상황
- [이사 후 남은 짐]({url('services/moving.html')}#moving-after) · [이민 후 국내 집 정리]({url('services/emigration.html')}#emigration-after)
- [책 대량 수거]({url('items/books.html')}) · [화환 수거]({url('items/wreath.html')})
- [장롱 수거]({url('items/wardrobe.html')}) · [소파 수거]({url('items/sofa.html')}) · [매트리스 한 장]({url('items/mattress.html')})
- [인테리어 후 잔재 수거]({url('services/business.html')}#interior-leftovers) · [사무실 폐업 책상·의자 수거]({url('services/office.html')}#office-closure)
- [창고 폐업·대량 폐기물 방문수거]({url(WAREHOUSE_PATH)}): 운정·종로 실제 창고 사례, 품목 및 수거 범위, 물량·차량·반출 조건에 따른 무료견적.
- [병원·의원 폐업 가구·가전 수거]({url(CLINIC_PATH)}): 피부과·정형외과·치과·한의원·내과 폐업·이전·리뉴얼 및 일반 가구·가전 교체, 오염되지 않은 일반 집기만 수거 상담. 의료폐기물·약품·특수 의료장비 제외.
- [품목별 비용 비교]({url('price.html')}#gs-cost-comparison): 소파·안마의자·장롱·매트리스·냉장고·운동기구. 안마의자 방문수거·처리는 {MASSAGE_CHAIR_MIN}, 다른 품목은 기본 배차비와 개별 견적 기준.
- [현장 조건별 실제 사례]({url('cases/index.html')}#gs-scenarios): 계단·좁은 통로·현장 분해·당일·비대면·주말·공휴일·야간·집 전체·창고 정리.

## 비용·급한 일정·사업장 증빙별 안내
{chr(10).join(f"- [{label}]({url(target)}): {summary}" for target, label, summary in PI.LINKS)}
- 세금계산서 발행: [홍대 사무실 개업 화분 일요일 당일 수거]({url(PI.HONGDAE)}) 실제 발행 사례. 견적 시 부가세 포함 여부와 발행 시점을 확인합니다.
- 1톤 비용은 차량 한 대 분량 참고 기준이며 무게 1,000kg당 정액이 아닙니다. 당일·야간·비대면 작업은 조건을 확인해 예약합니다.

## 핵심 페이지
- [공식 홈페이지]({url('index.html')})
- [품목별 수거 방법과 비용 조건]({url('items/index.html')})
- [폐기물 수거 비용]({url('price.html')}) · [1톤 분량 비용]({url('price.html')}#one-ton-cost) · [당일·주말·비대면 예약]({url('estimate.html')}#booking-options)
- [무료 사진 견적·작업 절차]({url('estimate.html')})
- [AI 비서 전화 상담 및 견적 안내]({url('estimate.html')}#ai-agent)
- [실제 작업사례]({url('cases/index.html')})
- [지역별 방문수거 사례]({url('local/index.html')})
- [서울]({url('local/seoul.html')}) · [경기]({url('local/gyeonggi.html')}) · [인천]({url('local/incheon.html')})
- [고객 FAQ]({url('faq.html')}) · [후기]({url('reviews.html')}) · [현장 영상]({url('videos.html')})
- [연락처·공식 채널]({url('contact.html')})

## 공식 채널 (동일 업체)
{chr(10).join(f"- {label}: {B[k]}" for k, label in official_channels)}

## Optional
- [전체 안내와 현장 기록]({url('llms-full.txt')}): 서비스·품목·FAQ·실제 기록의 자세한 텍스트
- [사이트맵]({url('sitemap.xml')}): 색인 대상 페이지와 수정일
- 이 파일은 업체 정보 요약이며 검색 순위 또는 AI 답변 인용을 보장하지 않습니다.
"""
    open(os.path.join(DIST, "llms.txt"), "w", encoding="utf-8").write(llms)
    # Preserve the detailed index in the full version.
    directory = ("\n# 전체 페이지 색인\n" + "\n".join(
        f"- [{t}]({url(pth)}): {d}" for pth, t, d, _, idx in PAGES if idx))
    out = [llms, directory, "\n---\n# 상황별 예약 및 사업장 안내\n"]
    for g in PI.GUIDES:
        out.append(f"\n## {g['title']}\n{url(g['path'])}\n{g['answer']}\n")
        out.append("\n".join(h + "\n" + "\n".join(ps) for h, ps in g["sections"]))
        out.append("\n" + "\n".join(f"Q. {q}\nA. {a}" for q, a in g["faqs"]))
        out.append("\n" + "\n".join(url(t) for t in g["cases"]))
    out.append("\n---\n# 서비스 상세\n")
    out.append("\n## 병원·의원 폐업 가구·가전 수거\n" + url(CLINIC_PATH) + "\n" + "\n".join(f"Q. {q}\nA. {a}" for q,a in clinic_faqs()) + "\n")
    for s in SERVICES:
        out.append(f"\n## {s['name']}\n{s['short']}\n\n" + "\n\n".join(s["intro"]) + "\n\n처리 품목: " + ", ".join(s["items"]) + "\n이럴 때: " + " / ".join(s["situations"]))
        out.append("\n" + "\n".join(f"- {t}: {d}" for t, d in s["notes"]))
        if s.get("approach"):
            out.append("\n진행 방식: " + " → ".join(f"{t}({d})" for t, d in s["approach"]))
        out.append("\n" + "\n".join(f"Q. {q}\nA. {a}" for q, a in s["faqs"] + s["more_faqs"]) + "\n")
    out.append("\n---\n# 품목별 안내\n" + "\n".join(f"\n## {i['name']}\n{i['sub']}\n" + " ".join(i["intro"]) + "\n" + "\n".join(f"- {x}" for x in i["points"]) for i in ITEMS))
    out.append("\n\n# 작업 절차 (7단계)\n" + "\n".join(
        f"{i + 1}. {d['step']}: {d['desc']} 고객 준비: {'; '.join(d['customer'])}. 강산자원: {'; '.join(d['company'])}." + (f" 합의: {'; '.join(d['agree'])}." if d['agree'] else "")
        for i, d in enumerate(C.PROCESS_DETAIL)))
    out.append("\n\n# 비용 기준 (사진 무료 견적)\n" + "\n".join(f"- {t}: {d}" for t, d in C.PRICE_FACTORS))
    out.append("\n\n# 출동 지역\n" + "\n".join(f"- {a['full']}: {', '.join(a['districts'])}" for a in C.AREAS.values()))
    out.append("\n\n# 현장 상세 기록\n" + "\n".join(
        f"\n## {d['title']}\n{url('cases/detail/' + d['slug'] + '.html')}\n기록일 {d['date']} · {d['place']} " + ("" if not d["source"] or d.get("customer_only_meta") or any(g in d['source'] for g in GONE_BLOGS) else f" · 출처 {d['source']}") + f"\n요청: {d['request']}\n"
        + "현장 정보: " + " / ".join(f"{k}: {v}" for k, v in public_case_rows(d["site"])) + "\n작업 과정: " + " ".join(d["process"])
        + "\n완료 범위: " + " ".join(d["scope"]) for d in CDT.DETAILS))
    out.append("\n\n# 작업 범위와 다른 작업\n" + "\n".join(f"- {a}: {b} ({c})" for a, b, c in C.SCOPE_TABLE))
    out.append("\n\n# 비용 안내 방식\n" + "\n".join(f"- {a}: {b}" for a, b in C.COST_GUIDE))
    out.append("\n\n# 작업사례\n" + "\n".join(f"- [{CAT_NAME[c['cat']]}] {c['title']}: {c['desc']}" for c in CASES))
    out.append("\n\n# 자주 묻는 질문\n" + "\n".join(f"Q. {q}\nA. {a}" for q, a in C.ANXIETY_FAQS + C.BOOKING_FAQS + [x for x in C.GENERAL_FAQS if x[0] not in {y[0] for y in C.ANXIETY_FAQS + C.BOOKING_FAQS}]))
    out.append(f"\n\n# 고객 후기 (네이버 플레이스 평점 {B['naver_rating']}, 2026-12-11 확인)\n" + "\n".join(f"- {k}: {t}" for k, t in C.NAVER_REVIEWS))
    out.append("\n\n# 고객 후기 (당근 동네업체)\n" + "\n".join(f"- {k}: {t}" for k, t in C.REVIEWS))
    if INSTA:
        out.append("\n\n# 현장 영상 (인스타그램)\n" + "\n".join(f"- {v['date']} {insta_title(v)} ({v['url']})" for v in INSTA))
    if BLOG:
        pass  # 2026-11-10: 블로그 글 제목 목록은 싣지 않음
    for g in GUIDES:
        out.append(f"\n\n# 가이드: {g['title']}\n{g['desc']}\n" + "\n".join(f"\n## {h}\n" + "\n".join(ps) for h, ps in g["sections"]))
    open(os.path.join(DIST, "llms-full.txt"), "w", encoding="utf-8").write("".join(out) + "\n")


def make_icons():
    """검색 결과 파비콘. 네이버는 SVG 안의 한글 글자를 그리지 못해(‘AC15’로 표시) PNG·ICO로 만든다."""
    def small(size):
        im = Image.new("RGB", (size * 4, size * 4), "#1c5a3e")
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT_D, int(size * 4 * .72))
        d.text((size * 2, size * 2 + size * .12), "강", font=f, fill="#f6c945", anchor="mm")
        return im.resize((size, size), Image.LANCZOS)
    small(32).save(os.path.join(DIST, "favicon-32.png"))
    small(48).save(os.path.join(DIST, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    logo = Image.open(os.path.join(SRC, "images", "logo.png")).convert("RGB")
    logo.resize((192, 192), Image.LANCZOS).save(os.path.join(DIST, "icon-192.png"))
    logo.resize((180, 180), Image.LANCZOS).save(os.path.join(DIST, "apple-touch-icon.png"))


def copy_static():
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(DIST, "assets"))
    shutil.copytree(os.path.join(SRC, "images"), os.path.join(DIST, "images"))
    shutil.copy(os.path.join(SRC, "favicon.svg"), os.path.join(DIST, "favicon.svg"))
    make_icons()
    static = os.path.join(SRC, "static")  # 소유확인용 HTML 파일 등은 static/ 에 두면 사이트 맨 위에 그대로 올라간다
    if os.path.isdir(static):
        for name in (n for n in os.listdir(static) if not n.startswith(".")):
            shutil.copy(os.path.join(static, name), os.path.join(DIST, name))
    # 블로그·인스타 이미지는 지금 목록에 있는 것만 복사
    # 2026-11-10: 블로그 글을 홈페이지에 싣지 않으므로 블로그 이미지는 복사하지 않음
    os.makedirs(os.path.join(DIST, "images", "insta"), exist_ok=True)
    # The video list is deduplicated, but every separately published field record
    # must retain its own actual photograph even if its caption matches another reel.
    original_codes = {v["code"] for v in INSTA} | {c["code"] for c in IC.INSTA_CASES}
    for code in sorted(original_codes):
        src = os.path.join(DATA, "insta_img", code + ".jpg")
        if not os.path.isfile(src):
            raise ValueError(f"Missing original Instagram field record image: {code}")
        shutil.copy(src, os.path.join(DIST, "images", "insta", code + ".jpg"))


def verify_thumbnail_assets():
    """Every published artwork and its previous URLs must agree with the generated template.
    Audit metadata, image sitemap, and any displayed thumbnail, without replacing field photos."""
    import xml.etree.ElementTree as ET
    from urllib.parse import urlsplit, unquote
    from pathlib import Path
    root = Path(DIST)
    problems = []
    checked = set()
    alias_count = 0
    bodies = 0
    body_checked = set()
    low_detail = []
    def same_color(a, b, tolerance=25):
        return max(abs(x-y) for x, y in zip(a,b)) <= tolerance
    for path, (size, aliases) in THUMB_ASSETS.items():
        try:
            current = root / path
            with Image.open(current) as im:
                im.load()
                if im.size != (1080, 1080) or size != (1080, 1080) or current.stat().st_size <= 5000:
                    problems.append((path, "dimensions or file size", im.size))
                rgb = im.convert("RGB")
                # All branded artwork uses the same horizontal gold line and cream
                # title field. A green mascot background is not a legacy layout.
                stripe_y = 606 if path.startswith("images/place-cards/") else SEARCH_THUMB_PHOTO_HEIGHT + 6
                if not same_color(rgb.getpixel((8,stripe_y)), (246,201,69)):
                    problems.append((path, "gold divider missing"))
                if not same_color(rgb.getpixel((8,stripe_y+24)), (255,253,243)):
                    problems.append((path, "cream title field missing"))
                top = rgb.crop((0,0,size[0],stripe_y-8)).resize((64,32))
                if max(ImageStat.Stat(top).stddev) < 3:
                    low_detail.append(path)
            data = current.read_bytes()
            for alias in aliases:
                if (root / alias).read_bytes() != data:
                    problems.append((alias, "legacy image differs"))
                alias_count += 1
            checked.add(path)
        except (OSError, ValueError) as exc:
            problems.append((path, str(exc)))
    sitemap = ET.parse(root / "sitemap.xml")
    sitemap_entries = {node.find("{*}loc").text: {x.text for x in node.findall("{*}image/{*}loc")} for node in sitemap.getroot()}
    for path, _, _, imgs, indexed in PAGES:
        h = (root / path).read_text(encoding="utf-8")
        expected = [url(i) for i in imgs[:2]]
        og = re.findall(r'<meta property="og:image" content="([^"]+)"', h)
        if og != expected or not all(i in checked for i in imgs[:2]):
            problems.append((path, "OG reference mismatch"))
        for dimension in ("width", "height"):
            if re.findall(rf'<meta property="og:image:{dimension}" content="([^"]+)"', h) != [str(SEARCH_THUMB_SIZE)] * len(expected):
                problems.append((path, "non-square OG metadata", dimension))
        if f'<meta name="twitter:image" content="{expected[0]}">' not in h:
            problems.append((path, "share image reference mismatch"))
        if f'<meta name="thumbnail" content="{expected[1]}">' not in h or f'"primaryImageOfPage":{{"@type":"ImageObject","url":"{expected[1]}"' not in h:
            problems.append((path, "square thumbnail reference mismatch"))
        if indexed and not set(expected).issubset(sitemap_entries.get(url(path), set())):
            problems.append((path, "image sitemap reference mismatch"))
        for src in re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', h):
            parsed = urlsplit(urljoin(url(path), src))
            if parsed.netloc != urlsplit(url("index.html")).netloc:
                continue
            target = unquote(parsed.path.lstrip("/"))
            if target.startswith(("images/thumb/","images/og/","images/place-cards/")):
                bodies += 1
                if not (root / target).is_file():
                    problems.append((path, "missing displayed thumbnail", target))
                elif target not in body_checked:
                    body_checked.add(target)
                    try:
                        with Image.open(root / target) as im:
                            if im.size != (1080, 1080):
                                problems.append((path, "non-square displayed thumbnail", target, im.size))
                    except OSError as exc:
                        problems.append((path, "unreadable displayed thumbnail", target, str(exc)))
        if path in {"services/" + k + ".html" for k in SERVICE_PAIR_REFRESH}:
            if 'class="lead-thumb"' not in h or imgs[1].replace(".jpg",".webp") not in h:
                problems.append((path, "verified before/after lead not displayed"))
            body = os.path.splitext(imgs[1])[0] + ".webp"
            if not (root / body).is_file():
                problems.append((path, "body WebP missing"))
            else:
                for alias in THUMB_ASSETS[imgs[1]][1]:
                    aw = root / (os.path.splitext(alias)[0] + ".webp")
                    if not aw.is_file() or aw.read_bytes() != (root / body).read_bytes():
                        problems.append((path, "legacy body WebP missing or different", str(aw)))
    if problems:
        raise ValueError(f"Thumbnail audit failed ({len(problems)}): {problems[:15]}")
    print(f"Thumbnail audit: {len(PAGES)} pages, {len(sitemap_entries)} indexable, {len(checked)} generated 1080x1080 OG/square/promo images, {alias_count} previous image aliases, {bodies} displayed thumbnails; 0 structural/asset errors; {len(low_detail)} low-detail top panels")
    if low_detail:
        print(f"Thumbnail low-detail review: {low_detail[:20]}")


if __name__ == "__main__":
    if "--offline" not in sys.argv:
        import sync
        os.makedirs(DATA, exist_ok=True)
        sync.sync_blog()
        sync.sync_instagram()
    BLOG = load_json("blog.json")
    hide = re.compile(r"(서울\s*)?(은평구\s*)?증산로\s*5\s*길\s*14|증산동\s*186-6")  # 홈페이지에는 상세 주소를 싣지 않는다
    for x in BLOG:
        for bl in x["blocks"]:
            if bl.get("text"):
                bl["text"] = hide.sub("", bl["text"])
            if bl["t"] == "table":
                bl["rows"] = [r for r in bl["rows"] if not (r and r[0].strip() == "주소") and not any(hide.search(c) for c in r)]
    for x in BLOG:  # 요약은 목차를 건너뛴 첫 본문 문단으로
        paras = [b["text"] for b in x["blocks"] if b["t"] == "p" and len(b["text"]) > 40 and not re.match(r"^\d+\.", b["text"])]
        if paras:
            x["summary"] = " ".join(paras)[:180]
    INSTA, seen = [], set()
    _ig = load_json("instagram.json")
    for v in _ig:  # 설명글 중 수거·운반 표현이 있는 줄은 뺀다
        v["caption"] = "\n".join(x for x in (EMOJI.sub("", SF.soften(l)).strip() for l in v["caption"].splitlines()) if x)
    for v in sorted(_ig, key=lambda v: not v["video"]):  # 같은 내용이면 영상 우선
        key = insta_title(v)
        if key not in seen and os.path.exists(os.path.join(DATA, "insta_img", v["code"] + ".jpg")):
            seen.add(key); INSTA.append(v)
    INSTA.sort(key=lambda v: v["date"], reverse=True)
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    LASTMOD_OLD = json.load(open(LASTMOD_FILE, encoding="utf-8")) if os.path.exists(LASTMOD_FILE) else {}
    copy_static()
    add_blog_cases()
    make_pair_images()
    DETAIL_PHOTOS = {d["slug"]: detail_photos(d) for d in CDT.DETAILS}
    make_place_cards()
    prepare_records()
    RECORD_IDS.update(r["id"] for r in RECORDS)
    REGION_KWS, TOPIC_KWS = CL.assign()
    build_home()
    build_services()
    build_warehouse_clearout()
    build_clinic_clearout()
    build_items()
    build_cases()
    build_case_details()
    build_insta_cases()
    build_records()
    build_videos()
    # build_daily()  # 2026-11-10: 블로그 원문(수거·운반 표현 포함)을 홈페이지에 옮겨 싣지 않음
    build_estimate()
    build_price()
    build_about()
    build_character()
    build_areas()
    build_guides()
    build_priority_guides()
    build_misc()
    REGION_COL = build_region_columns()
    build_columns(TOPIC_KWS, REGION_COL)
    build_locals(REGION_KWS, REGION_COL)
    verify_case_photo_routes()
    verify_priority_routes()
    build_text_files()
    for _gone in ("cases/detail/eunpyeong-after-move-furniture.html", "cases/detail/cheongdam-office-chairs-evening.html"):
        # 2026-11-10 내린 사례: 옛 주소로 들어오면 작업사례 목록으로 보낸다 (색인 제외)
        os.makedirs(os.path.join(DIST, os.path.dirname(_gone)), exist_ok=True)
        open(os.path.join(DIST, _gone), "w", encoding="utf-8").write(
            f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow">'
            f'<link rel="canonical" href="{url("cases/index.html")}"><meta http-equiv="refresh" content="0; url=../index.html">'
            f'<meta name="description" content="이 주소의 현장 기록은 작업사례 목록으로 옮겼습니다.">'
            f'<meta property="og:title" content="옮긴 작업사례 안내 | 강산자원"><meta property="og:description" content="이 주소의 현장 기록은 작업사례 목록으로 옮겼습니다.">'
            f'<meta name="twitter:title" content="옮긴 작업사례 안내 | 강산자원"><meta name="twitter:description" content="이 주소의 현장 기록은 작업사례 목록으로 옮겼습니다.">' 
            f'<title>옮긴 작업사례 안내 | 강산자원</title></head><body><p><a href="../index.html">작업사례로 이동</a></p></body></html>')
    with open(LASTMOD_FILE, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(LASTMOD.items())), f, ensure_ascii=False, indent=0)
    import webp
    webp.run(DIST)  # 페이지에 보이는 사진은 가벼운 WebP로 (공유 섬네일·구조화 데이터는 JPG 유지)
    # Preserve all previous body-thumbnail URLs, including r2 for refreshed service art.
    for name, (_, aliases) in THUMB_ASSETS.items():
        if not name.startswith("images/thumb/"):
            continue
        body_path = os.path.splitext(name)[0] + ".webp"
        body_file = os.path.join(DIST, body_path)
        if os.path.isfile(body_file):
            for alias in aliases:
                alias_webp = os.path.join(DIST, os.path.splitext(alias)[0] + ".webp")
                shutil.copyfile(body_file, alias_webp)
    verify_thumbnail_assets()
    n_idx = sum(1 for p in PAGES if p[4])
    print(f"{len(PAGES)} pages ({n_idx} indexable, {len(CASES)} cases, {len(BLOG)} blog posts, {len(INSTA)} instagram) -> {DIST}")



