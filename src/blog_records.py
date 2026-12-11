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
