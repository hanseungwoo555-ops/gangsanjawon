# -*- coding: utf-8 -*-
"""블로그 글을 홈페이지 '현장 기록'으로 옮긴다 (2026-12-11 대표 요청).

- 블로그는 나중에 지워질 수 있어 블로그로 가는 링크는 걸지 않고 글과 사진만 홈페이지에 둔다.
- 블로그 글의 지역 키워드(예: '인천연수구대형폐기물')는 촬영지가 아니므로 그 낱말이 든 문장은 뺀다.
- 글자를 넣은 대표 이미지(-1.jpg, 일부는 '예시' 사진)는 쓰지 않는다.
- 설명에 '가림 필요·인물·트럭·적재'가 적힌 사진은 쓰지 않는다.
- 문장은 soften 으로 거른다(가져감·수거·차량 표현 제거). 그래도 남은 문장은 뺀다.
"""
import re

import soften as SF

# 제목 앞에 붙은 검색 키워드 토큰
KW = re.compile(r"폐기물|수거|처분|버리|버릴|폐기|철거|처리|업체|비용|반출|운송|배출|쓰레기|마대|트럭|대행|방법|폐가구|폐가전|폐목|폐비닐|"
                r"폐박스|목재|나무쓰레기|가전제품|가전가구|프레임|매트리스|TV|플라스틱|스티로폼|창고정리|침대|소파|의자|책상|장롱|옷장|"
                r"서랍장|세탁기|냉장고|이불|행거|선반|책장|생활용품|재활용품")
# 이런 말이 든 문장은 뺀다 (촬영지 설명, 썸네일·예시, 목차, 가림 메모)
SKIP_SENT = re.compile(r"촬영지|썸네일|예시|합성|현장을 뜻하지|목차|가림|가려|가리고|인물|얼굴|라벨|연락처|식별|지역 안내|안내용|"
                       r"후사진이 아니|완료 사진이 아니|자료로 해석|물량을 더하지|후기")
BAD_IMG = re.compile(r"가림|가려|인물|얼굴|라벨|연락처|트럭|적재|운반|작업자|예시|썸네일")
LABEL = re.compile(r"^(사진 ?\d+ ?· ?)?([^|]{1,24}?) ?\| ?")
SENT = re.compile(r"(?<=[.!?요다])\s+")


# 자동으로 다듬기 어려운 제목은 직접 고친다
TITLE_FIX = {
    "224476846182": "소파와 거실 가구, 수납칸을 나누어 살펴요",
    "224465349181": "부서진 판재는 개수보다 형태를 먼저 기록해요",
    "224465347829": "창가에 쌓인 물건부터 읽어보는 지하 공간 준비",
    "224465352123": "실내 작업 전후 사진으로 보는 정리 범위",
}


def clean_title(t):
    if "|" in t:
        return t.split("|", 1)[1].strip()
    if "안내," in t:
        return t.split("안내,", 1)[1].strip()
    toks = t.split()
    i = 0
    # 붙여 쓴 검색어(예: 세탁기수거)만 떼고, 낱말 하나(예: 세탁기)는 제목에 남긴다
    while i < len(toks) - 2 and (KW.search(toks[i]) and not KW.fullmatch(toks[i]) or toks[i] == "가정"):
        i += 1
    return " ".join(toks[i:])


def _kw_tokens(title):
    head = title.split("|")[0].split("안내,")[0].split()
    out = []
    for tok in head:
        if KW.search(tok) and not KW.fullmatch(tok):
            out.append(tok)
        else:
            break
    return [t for t in out if len(t) >= 3]


def _clean_text(text, kws):
    keep = []
    for s in SENT.split(text.strip()):
        if not s or any(k in s for k in kws) or SKIP_SENT.search(s):
            continue
        s = SF.soften(s)
        if not s or SF.leftovers(s):
            continue
        keep.append(s)
    return " ".join(keep).strip()


def convert(post, emoji=None):
    kws = _kw_tokens(post["title"])
    bl = post["blocks"]
    out, used_caps = [], set()
    for i, b in enumerate(bl):
        if i in used_caps:
            continue
        if b["t"] == "img":
            src = b.get("src", "")
            if src.endswith("-1.jpg"):
                continue
            nxt = bl[i + 1] if i + 1 < len(bl) and bl[i + 1]["t"] == "p" else None
            cap_raw = nxt["text"].strip() if nxt else ""
            is_cap = bool(nxt) and (LABEL.match(cap_raw) or len(cap_raw) < 70)
            if is_cap:
                used_caps.add(i + 1)
            if BAD_IMG.search(cap_raw if is_cap else "") or SF.DROP.search(cap_raw if is_cap else "") and "차량용" not in cap_raw:
                continue
            cap = ""
            if is_cap:
                m = LABEL.match(cap_raw)
                body = cap_raw[m.end():] if m else cap_raw
                label = (m.group(2).strip() if m else "")
                label = re.sub(r"^(수거|반출)", "작업", label)
                cap = _clean_text(body, kws)
                if label and not SF.leftovers(label) and not SKIP_SENT.search(label):
                    cap = (label + " · " + cap) if cap else label
            out.append(("img", src, cap))
        elif b["t"] in ("p", "h", "quote"):
            t = _clean_text(b.get("text", ""), kws)
            if emoji:
                t = emoji.sub("", t).strip()
            if len(t) < 8:
                continue
            if b["t"] == "p" and re.match(r"^(핵심 요약|①|②|③)", t):
                t = re.sub(r"^핵심 요약\s*", "", t)
                out.append(("li", t, ""))
                continue
            out.append((b["t"], t, ""))
    # 제목 뒤에 본문 없이 이어진 소제목은 뺀다
    res = []
    for k, x in enumerate(out):
        if x[0] == "h" and (k + 1 >= len(out) or out[k + 1][0] == "h"):
            continue
        res.append(x)
    imgs = [x for x in res if x[0] == "img"]
    paras = [x for x in res if x[0] == "p"]
    if len(imgs) < 2 or len(paras) < 3:
        return None
    return dict(id=post["id"], date=post["date"], title=TITLE_FIX.get(post["id"]) or clean_title(post["title"]),
                summary=paras[0][1][:160], blocks=res, cover=imgs[0][1])


# 공개 기록에 남은 편집·검수 메모만 제거한다. 작업 방법, 상담 준비와
# 실제 작업 범위를 구분하는 고객 안내는 유지한다. 사진/기록 수는 바꾸지 않는다.
_EDITORIAL = re.compile(
    r"원문 메모|제공 메모|첨부 자료의 실제 촬영 지역|"
    r"(?:독자를 위한|독자에게 드리는|관련 검색에 맞춘|에서 문의를 준비할 때 참고할) (?:일반 |준비 )?(?:안내|글)|"
    r"(?:자료사진|사진 속 창고|촬영지|촬영 지역|현장이라고|현장으로)\S*.*(?:확인되지|확인된 .*아니|특정하지|뜻은 아니|의미는 아니)|"
    r"같은 창고.*(?:카메라|각도|바닥 지점|자리 대응|위치 대응|촬영 위치|물건 하나씩 대응)|"
    r"(?:동일|정확한|정확히 같은|개별|세부|앞 사진|전사진).*?(?:각도|구도|자리|지점|위치|서랍).*?(?:미확인|확인되지|대응하지)|"
    r"사진 밖.*(?:확인할 수 없|확인된 것은 아니|뜻은 아니|뜻도 아니|확대하지)|"
    r"사진.*(?:임의로 추가하지|물건 하나씩 대응시키지)|"
    r"(?:자료사진|자료로|사진으로|지금 자료로|사진만으로|이번 자료로).*(?:확인되지 않|확인할 수 없|확정하지|해석하지 |단정하지)|"
    r"뒤 사진 어디인지 특정하지|사진에 없으면 확인 전으로|사진의 수가 작업 횟수|보수했다는 증거|자료에 보이지 않는 부품|"
    r"흔들림으로 세부 확인|밝기 한계로 표면 상태|특정 물건과 위치 대응|앞 사진의 특정 포대|"
    r"보일러 모델이나 설비 점검 결과는 확인된 자료|"
    r"작업 전체가 끝났다고 해석하지|사진 밖의 상태까지 좋다고 단정|"
    r"사진.*방 전체가 비워졌다는 뜻|사진.*모두 처리됐다는 뜻"
)
_PUBLIC_SENT = re.compile(r"(?<=[.!?])\s+")


def clean_public_record(record):
    """내부 검토 설명만 공개 본문·사진 캡션에서 뺀다."""
    cleaned = []
    for b in record["blocks"]:
        idx = 2 if b[0] == "img" else 1
        value = b[idx]
        value = value.replace("내용을 모르는 포대는 추측 대신 미확인으로 남겨요", "내용물을 모르는 포대는 따로 구분해 주세요")
        value = value.replace("미확인 상자를 포함한 목록으로 시작해요", "상자별 목록부터 준비해요")
        value = value.replace("미확인이라고 남겨도 돼요", "아는 범위만 알려주셔도 돼요")
        value = value.replace("미확인이라고 적어도 괜찮아요", "아는 내용만 적어도 괜찮아요")
        value = value.replace("미확인이라고 적어도 돼요", "사진과 함께 알려주세요")
        value = value.replace("미확인이라고 표시해요", "상담할 때 함께 알려주세요")
        value = " ".join(
            s for s in _PUBLIC_SENT.split(value) if not _EDITORIAL.search(s)
        ).strip()
        if b[0] == "img":
            cleaned.append((b[0], b[1], value))
        elif value:
            cleaned.append((b[0], value, b[2]))
    # 편집 메모만 들어 있던 소제목 제거로 다른 제목이 연달아 남지 않게 한다.
    cleaned = [
        b for i, b in enumerate(cleaned)
        if b[0] != "h" or (i + 1 < len(cleaned) and cleaned[i+1][0] != "h")
    ]
    record["blocks"] = cleaned
    record["summary"] = next((b[1][:160] for b in cleaned if b[0] == "p"), record["title"])
    return record
