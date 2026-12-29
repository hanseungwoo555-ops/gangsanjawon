# -*- coding: utf-8 -*-
"""메타 설명 보정.

문구 정리(soften.py)가 '처리·수거' 표현이 든 문장을 빼면서 일부 안내·칼럼 페이지의
설명이 비거나 같은 문장으로 겹쳤다(2026-11-21 확인). 그 페이지만 설명을 직접 적는다.
문구 정리를 거치지 않는 값이라 여기서는 '수거' 기준으로 쓴다.
"""

PAGE_DESC = {
    "guide/bulky-waste-disposal.html":
        "구청 신고 배출, 나눔, 방문수거 서비스까지 큰 가구와 가전을 버리는 방법을 비용과 준비물 기준으로 비교합니다.",
    "guide/mattress-bed-disposal.html":
        "매트리스와 침대 프레임을 버리는 방법, 엘리베이터가 없을 때 계단으로 내리는 조건과 준비물을 정리했습니다.",
    "guide/appliance-disposal.html":
        "폐가전 무상방문수거와 강산자원 수거의 차이, 냉장고·에어컨·업소용 가전을 비우는 순서를 안내합니다.",
    "guide/office-move-cleanup.html":
        "사무실 이전·폐업 때 책상·파티션·캐비닛을 정리하고 원상복구까지 가는 순서와 준비물을 정리했습니다.",
    "column/moving.html":
        "이사 전후 남은 가구·가전·생활짐을 이삿짐센터와 어떤 범위로 나눌지, 준비 순서와 비용 기준을 안내합니다.",
    "column/estate.html":
        "유품정리 전에 가족이 정할 보관 기준과 맡길 범위, 장롱·주방 살림을 비우는 순서를 정리했습니다.",
    "column/store-closing.html":
        "상가·매장 폐업 정리와 원상복구 범위, 집기 철거와 바닥·벽 마감 순서를 정리했습니다.",
    "column/cost-company.html":
        "폐기물 수거 비용이 무엇으로 정해지는지, 업체를 고를 때 확인할 견적 범위와 배출 방법을 안내합니다.",
    "column/business-waste.html":
        "사업장·산업 폐기물과 창고 적재물을 정리할 때 확인할 분류 기준과 내리는 조건을 정리했습니다.",
    "column/plastic-vinyl.html":
        "플라스틱·비닐·스티로폼처럼 분리배출이 헷갈리는 생활 폐기물의 배출 기준과 맡길 때 확인할 점을 안내합니다.",
    "column/wood-pallet.html":
        "폐목재·파렛트·판넬을 내릴 때 필요한 반출 조건과 현장에서 나누는 기준을 정리했습니다.",
    "column/household-waste.html":
        "생활·가정 폐기물을 종량제·대형폐기물과 나눠 정리하는 방법과 방문 견적에서 확인할 점을 안내합니다.",
    "column/construction-waste.html":
        "건설·공사 폐기물과 인테리어 잔재를 내릴 때 필요한 마대 담기, 내리는 동선, 견적 기준을 정리했습니다.",
}


# 중요한 랜딩페이지는 검색 의도에 직접 답하는 제목과 설명을 우선 적용.
PAGE_TITLE = {
    "index.html": "서울·경기·인천 대형폐기물·가구 방문수거, 주말·야간 | 강산자원",
    "services/index.html": "서울·경기·인천 폐기물 수거·실내철거 서비스 | 강산자원",
    "items/index.html": "품목별 가구·가전 방문수거 안내 | 강산자원",
    "items/aircon.html": "에어컨·실외기 방문 철거 및 수거 | 강산자원",
    "column/aircon.html": "에어컨 버리는 법·철거 비용 안내 | 강산자원",
    "price.html": "폐기물 수거 비용·기본 배차비 10만원부터 | 강산자원",
    "estimate.html": "폐기물 방문수거 사진 무료견적·예약 절차 | 강산자원",
    "faq.html": "폐기물 수거 비용·예약·주말·야간 FAQ | 강산자원",
    "contact.html": "폐기물 방문수거 상담·연락처 | 강산자원",
    "about.html": "강산자원 회사소개 | 폐기물 수거·실내철거 30년",
    "reviews.html": "강산자원 고객 후기 | 네이버·당근·구글 지도",
    "cases/index.html": "폐기물·가구 방문수거 실제 작업사례 | 강산자원",
}
PAGE_DESC.update({
    "index.html": "서울·경기·인천 대형폐기물·가구 방문수거, 실내철거 30년. 24시간 상담, 주말·공휴일·새벽·야간·심야 예약. 집 안에서 분해·수거. 사진 무료견적 010-6338-4016.",
    "services/index.html": "가구·가전, 이사 폐기물, 유품정리, 실내철거 등 15가지 방문 서비스와 실제 사례.",
    "items/index.html": "장롱·침대·안마의자·냉장고 등 품목별 방문수거 방법과 준비사항, 작업사례.",
    "price.html": "기본 배차비 10만원부터, 1톤 분량 30~40만원 정도. 현장 조건별 견적 안내.",
    "estimate.html": "물건별 사진, 동네, 층수, 엘리베이터 유무를 보내면 무료 가견적. 현장 확인 후 확정하고 예약 방문.",
    "faq.html": "기본 배차비·예약금, 해체·운반·폐기 포함 견적, 카드 결제 불가·세금계산서 발행, 당일·비대면·계단·주말·심야 예약 FAQ.",
    "contact.html": "대표전화 010-6338-4016, 카카오톡·문자로 24시간 상담. 방문 작업은 100% 예약제.",
    "about.html": "대표 한성근, 폐기물 수거·실내철거 30년 강산자원. 운영 방식과 사업자 정보, 실제 작업 범위 안내.",
    "reviews.html": "강산자원 네이버 플레이스·당근 고객 후기와 공식 원본 채널, 구글 지도 리뷰 링크.",
})


# 품목별 방문수거 의도: 기존 URL 유지, 새 상세 안내와 제목/설명을 연결한다.
PAGE_TITLE.update({
    "items/sofa.html": "소파·안마의자 방문수거 비용과 분해 기준 | 강산자원",
    "items/wardrobe.html": "장롱·붙박이장 해체 및 방문수거 비용 | 강산자원",
    "items/fridge.html": "엘리베이터에 안 들어가는 냉장고 방문수거 | 강산자원",
    "items/bed-mattress.html": "침대·매트리스·모션베드 방문수거 비용 | 강산자원",
    "items/aircon.html": "에어컨·실외기 철거 및 방문수거 비용 | 강산자원",
    "items/plants.html": "화분·화환 방문수거 비용과 버리는 방법 | 강산자원",
    "items/fitness.html": "런닝머신·운동기구 방문수거 비용 | 강산자원",
    "items/office-furniture.html": "사무실 책상·의자·캐비닛 방문수거 비용 | 강산자원",
})
PAGE_DESC.update({
    "items/sofa.html": "소파와 안마의자의 분해·수거 비용 기준, 좁은 현관 반출과 실제 작업사례.",
    "items/wardrobe.html": "장롱 통수와 붙박이장 고정 상태에 따른 해체·수거 비용 조건과 사례.",
    "items/fridge.html": "엘리베이터에 안 들어가는 양문형 냉장고 반출·분해 조건과 실제 사례.",
    "items/bed-mattress.html": "매트리스 한 장, 침대 프레임, 전동침대·모션베드 수거 조건과 작업 기록.",
    "items/aircon.html": "벽걸이·스탠드 에어컨과 실외기 설치 상태별 철거·수거 비용 기준.",
    "items/plants.html": "흙이 든 화분과 행사 화환의 직접 배출 방법, 방문수거 비용 기준과 사례.",
    "items/fitness.html": "접히지 않는 런닝머신과 무거운 운동기구 방문수거 기준 및 실제 사례.",
    "items/office-furniture.html": "책상·의자·캐비닛 수량과 회의 테이블 분해, 건물 작업 조건별 견적.",
})


# 세부 품목별 검색 의도: 매트리스 단독 페이지는 침대 전체 안내와 구분.
PAGE_TITLE.update({
    "items/mattress.html": "매트리스 한 장 방문수거·폐기 비용 | 서울·경기·인천 강산자원",
    "items/bed-mattress.html": "침대 프레임·돌침대·모션베드 해체 및 방문수거 | 강산자원",
    "items/storage-furniture.html": "책장·책상·서랍장·화장대·식탁 방문수거 비용 | 강산자원",
    "items/washer.html": "드럼·통돌이 세탁기·건조기 방문수거 비용 | 강산자원",
    "items/partition.html": "사무실 파티션·칸막이 철거 및 수거 비용 | 강산자원",
    "items/pallet-wood.html": "파렛트·폐목재·합판 방문수거 비용 기준 | 강산자원",
})
PAGE_DESC.update({
    "items/mattress.html": "싱글·슈퍼싱글·퀸·킹 매트리스 한 장, 프레임은 남기고 방문수거. 계단·승강기 조건별 사진 무료견적.",
    "items/bed-mattress.html": "침대 프레임·수납형·벙커·돌침대·전동침대 해체 수거 조건과 실제 사례.",
    "items/storage-furniture.html": "책장·서랍장·화장대·거실장·식탁·거울·행거 수거 기준과 실제 가구 정리 사례.",
    "items/washer.html": "드럼·통돌이 세탁기와 건조기 설치 상태·좁은 세탁실 반출 조건별 견적 안내.",
    "items/partition.html": "파티션·칸막이 고정 상태와 철거 범위, 사무실 반출 조건 및 실제 작업 사진.",
    "items/pallet-wood.html": "나무 파렛트·폐목재·합판, 연구실 대형 목재 포장박스 해체·방문수거. 수량·현장 조건별 견적과 실제 작업 기록.",
})


# 문의가 자주 들어오는 상황과 품목을 기존 서비스/품목 URL에 연결.
PAGE_TITLE.update({
    "services/moving.html":"이사 전후 남은 짐·폐가구 방문수거 | 강산자원",
    "services/emigration.html":"이민 전후 국내 집 짐정리·방문수거 | 강산자원",
    "services/office.html":"사무실 폐업·이전 책상·의자·집기 수거 | 강산자원",
    "services/business.html":"인테리어 후 폐기물·공사 잔재·사업장 수거 | 강산자원",
    "items/books.html":"책·헌책 대량 방문수거 비용 | 서울·경기·인천 강산자원",
    "items/wreath.html":"행사 후 화환 방문수거 비용·예약 | 서울·경기·인천 강산자원",
    "items/wardrobe.html":"장롱 한 통·붙박이장 해체 및 방문수거 비용 | 강산자원",
    "items/sofa.html":"소파 한 개·대형 소파·안마의자 방문수거 비용 | 강산자원",
})
PAGE_DESC.update({
    "services/moving.html":"이사 전후 남은 가구·가전·책·생활짐 방문수거. 집 인도일과 남길 물건을 확인합니다.",
    "services/emigration.html":"이민·출국 전후 국내 집에 남은 가구·가전·책 정리. 대리인 및 방문 일정 협의.",
    "services/office.html":"사무실 폐업 후 책상·의자·캐비닛·박스 수거. 집기만 정리하는 비용 기준과 사례.",
    "services/business.html":"인테리어 후 마대·폐목재·잔재, 사업장 짐 수거. 재질·수량·반출 조건별 무료 견적.",
    "items/books.html":"이사·이민 뒤 헌책·전집·책장 정리, 책 1,500권 실제 사례와 대량 수거 견적 기준.",
    "items/wreath.html":"행사·개업 후 화환과 받침대 수거. 저녁·당일 예약은 배차 확인, 실제 수거 사례.",
    "items/wardrobe.html":"장롱 한 통·여러 통, 붙박이장 문짝 수와 고정 상태별 해체·수거 견적 및 현장 사례.",
    "items/sofa.html":"1·3·4인용 소파, 코너형·리클라이너·안마의자 방문수거와 분해·반출 비용 기준.",
})

def meta_title(path, title, custom=None):
    """짧은 검색 제목보다 고유 품목·지역·작업 정보를 우선 보존한다."""
    raw = PAGE_TITLE.get(path) or custom or f"{title} | 강산자원"
    raw = " ".join(raw.split())
    if "강산자원" not in raw:
        raw += " | 강산자원"
    return raw


def meta_description(path, title, desc, fit):
    """고유한 설명과 완결된 문장을 우선하고, 견적 안내를 끝에 둔다."""
    import re
    desc = PAGE_DESC.get(path) or desc
    desc = " ".join(desc.split()).strip(" .")
    if path == "index.html":
        return desc + "."
    # 기존 말미의 반복 CTA를 정리한다. 앞부분의 실제 지역/품목은 그대로 보존한다.
    desc = re.sub(r"(?:서울·경기·인천(?: 수도권)?(?: (?:전 지역|출동|수거))?[,· ]*)?사진 ?무료 ?(?:가)?견적(?: 010-6338-4016)?[. ]*$", "", desc).strip(" ,·.")
    suffix = "사진 무료견적." if ("서울·경기·인천" in desc or path.startswith(("local/", "areas/"))) else "서울·경기·인천 상담 · 사진 무료견적."
    # 인스타 사례의 시작 문장("이사 폐기물 수거 실제 현장" 등)은 여러 사례에서 반복된다.
    # 고유 사례 제목 또는 그 다음 구체적인 문장을 우선한다.
    if path.startswith("cases/instagram/") and " 실제 현장. " in desc:
        desc = desc.split(" 실제 현장. ", 1)[1].strip() or title
        if len(desc) < 25:
            desc = title + ". " + desc
    limit = 84 - len(suffix) - 2
    if len(desc) <= limit:
        lead = desc
    else:
        sentences = re.split(r"(?<=[.!?])\s+", desc)
        complete = []
        for sentence in sentences:
            if len(" ".join(complete + [sentence])) > limit:
                break
            complete.append(sentence)
        if complete and len(" ".join(complete)) >= 22:
            lead = " ".join(complete)
        elif len(sentences[0]) <= 120:
            # 문장 중간을 어색하게 자르지 않는다. 검색엔진의 표시 길이는 화면마다 달라진다.
            lead = sentences[0]
        else:
            # 지나치게 긴 목록·한 문장은 페이지 고유 제목을 활용한 짧은 설명으로 대체.
            kind = ("실제 작업사례" if path.startswith("cases/") else
                    "비용과 방문수거 안내" if path.startswith(("items/", "services/", "local/", "areas/")) else
                    "확인할 사항과 참고 안내")
            lead = f"{title} — {kind}"
    return f"{lead.rstrip(' .')}. {suffix}"
