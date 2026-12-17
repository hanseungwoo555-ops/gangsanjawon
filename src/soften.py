# -*- coding: utf-8 -*-
"""홈페이지 문구 정리.
2026-11-10: '1층까지 내려드림' 표현으로 통일했었다.
2026-12-17: 대표 확인 — 물건은 실어 가지만 폐기물 처리 허가는 확인되지 않았다. 그래서 '수거·방문수거'로 통일하고,
허가·처리업·처리장·소각·재활용처럼 최종 처리를 말하는 문장과 차량·장비 문장은 계속 뺀다.

build.py 가 콘텐츠 데이터를 쓰기 전에 walk() 로 한 번 거른다.
- 차량·적재·가져감·처분 등을 말하는 문장은 통째로 뺀다.
- '반출·처리' 같은 말은 '수거'로 바꾼다.
- 구청 신고·무상방문수거처럼 공공 배출 절차를 설명하는 문장은 그대로 둔다.
- 고객 후기 같은 인용문은 고치지 않는다 (build.py 에서 해당 문구가 있는 후기는 싣지 않음).
"""
import re

# 이 낱말이 있는 문장은 통째로 뺀다
DROP = re.compile(r"🚚|처리!|일괄 처리|처리 경로|차량|트럭|집게차|적재|싣|실어|실은|실고|수집|운반업|처분|처리비|처리까지|처리해|처리합|처리했|처리하|처리됩|처리할|처리를|처리가|처리 방법|처리 업체|처리업체|처리 과정|처리장|재활용|재사용|폐기 대상|폐기해|폐기합|폐기했|소각|허가|처리업")
# 공공 배출 절차를 설명하는 문장은 그대로 둔다
KEEP = re.compile(r"구청|시청|지자체|주민센터|무상방문수거|신고필증|스티커|허가 업체|허가받은|지정폐기물")

# 강산자원 이야기인지 (공공 절차 문장이라도 강산자원 이야기면 거른다)
OURS = re.compile(r"강산자원|업체|저희|직원")
# 품목별 배출 절차는 확인되지 않았으므로 '신고·스티커 필요 없음' 문장은 뺀다
NO_NEED = re.compile(r"신고 없이|필요 없(습니다|어요|음)|스티커 없이|신고나 스티커|스티커 구매나|신고와 스티커가")

# (바꿀 말, 새 말) — 긴 것부터. 2026-12-17: '내려드림' 대신 '수거·방문수거'로 통일 (대표 요청).
# 수거는 그대로 두고, 허가·처리업으로 읽힐 수 있는 '처리'와 '반출'만 수거로 바꾼다.
REPL = [
    ("폐기물 처리·실내철거", "폐기물 수거·실내철거"),
    ("폐기물 처리·쓰레기집 정리", "폐기물 수거·쓰레기집 정리"),
    ("폐기물 처리 30년", "폐기물 수거·철거 30년"),
    ("폐기물 수거·반출", "폐기물 수거"), ("수거·반출", "수거"), ("수거·처리", "수거"), ("반출·처리", "수거"),
    ("방문 수거", "방문수거"),
    ("반출합니다", "수거합니다"), ("반출했습니다", "수거했습니다"), ("반출하고", "수거하고"),
    ("반출해", "수거해"), ("반출한", "수거한"), ("반출할", "수거할"), ("반출하는", "수거하는"), ("반출하면", "수거하면"),
    ("반출 동선", "옮기는 동선"), ("반출 경로", "옮기는 경로"), ("반출 지점", "옮겨 둘 곳"), ("반출 조건", "옮기는 조건"),
    ("반출 여건", "옮기는 여건"), ("반출 방법", "옮기는 방법"), ("반출 시간", "작업 시간"), ("반출", "수거"),
    ("폐기물 처리", "폐기물 수거"),
    ("운반이", "옮기는 일이"), ("운반은", "옮기는 일은"), ("운반을", "옮기는 일을"), ("운반과", "옮기는 일과"),
    ("운반 중", "옮기는 중"), ("운반하", "옮기"), ("운반", "옮기기"),
]
# 공공 서비스 이름처럼 바꾸면 안 되는 말 (잠시 다른 글자로 바꿔 두었다가 되돌린다)
PROTECT = ["폐가전 무상방문수거", "무상방문수거", "무상수거"]
# 바꾼 뒤 어색해진 조사·어미를 고친다
FIX = [
    ("버리기와 내림", "버리는 법"),
    ("내림하나요", "내려 주나요"), ("내림하거나", "내리거나"), ("내림하여", "내려"), ("내림해", "내려"),
    ("내림하기", "내리기"), ("내림하지", "내리지"), ("내림하고", "내리고"), ("내림합니다", "내립니다"), ("내림하는", "내리는"),
    ("내림와의", "내림과의"), ("내림와 ", "내림과 "), ("내림가 ", "내림이 "), ("내림는 ", "내림은 "), ("내림를 ", "내림을 "),
    ("옮기기이 ", "옮기는 일이 "), ("옮기기은 ", "옮기는 일은 "), ("옮기기을 ", "옮기는 일을 "), ("옮기기 중", "옮기는 중"),
    ("내려드리여", "내려드려"),
]
_FIX_RE = re.compile("|".join(re.escape(a) for a, _ in FIX))
_FIX_MAP = dict(FIX)
_REPL_RE = re.compile("|".join(re.escape(a) for a, _ in REPL))
_REPL_MAP = dict(REPL)
_SENT = re.compile(r"(?<=[.!?。])\s+|(?<=다\.)|(?<=요\.)")


def soften(text):
    if not isinstance(text, str) or not re.search(r"[가-힣]", text):
        return text
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for p in parts:
        if NO_NEED.search(p):  # '신고·스티커 필요 없음'은 이제 맞지 않는 안내라 뺀다
            continue
        if KEEP.search(p) and not OURS.search(p):
            out.append(p)
            continue
        if DROP.search(p):
            continue
        for i, w in enumerate(PROTECT):
            p = p.replace(w, f"\x00{i}\x00")
        p = _REPL_RE.sub(lambda m: _REPL_MAP[m.group(0)], p)
        for i, w in enumerate(PROTECT):
            p = p.replace(f"\x00{i}\x00", w)
        out.append(_FIX_RE.sub(lambda m: _FIX_MAP[m.group(0)], p))
    return " ".join(out).strip()


def _empty(x):
    return x == "" or (isinstance(x, (tuple, list)) and len(x) > 0 and any(isinstance(v, str) and v == "" for v in x))


def walk(obj):
    """문자열·리스트·튜플·딕셔너리를 돌며 soften 을 적용한다. 리스트 안에서 비게 된 항목은 뺀다."""
    if isinstance(obj, str):
        return soften(obj)
    if isinstance(obj, tuple):
        return tuple(walk(v) for v in obj)
    if isinstance(obj, list):
        res = [walk(v) for v in obj]
        return [v for v in res if not _empty(v)]
    if isinstance(obj, dict):
        return {k: walk(v) for k, v in obj.items()}
    return obj


FORBIDDEN = re.compile(r"내려드|실어|싣|적재|운반|수집|처분|트럭|집게차|차량|폐기물 처리")


def leftovers(text):
    """점검용: 공공 절차 문장을 뺀 나머지에서 남은 표현을 찾는다."""
    found = []
    for p in re.split(r"(?<=[.!?])\s+|\n", text):
        if KEEP.search(p) and not OURS.search(p):
            continue
        for m in FORBIDDEN.finditer(p):
            found.append((m.group(0), p.strip()[:80]))
    return found
