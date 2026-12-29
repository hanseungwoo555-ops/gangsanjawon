# 방문수거 총견적·사업장 결제 관련 공통 고객 안내.
TOTAL_QUOTE_FAQ = (
    "해체·운반·폐기 비용이 모두 포함된 총비용인가요?",
    "네. 강산자원은 수거하기로 협의한 물품에 필요한 현장 분해·해체 비용, 운반비, 폐기물 처리비를 모두 포함한 총비용을 견적으로 안내합니다. 확정 견적에 포함된 작업의 해체비·운반비·폐기비를 별도로 다시 청구하지 않습니다. 사진과 같으면 확정 견적대로 진행하고, 추가 물품이나 현장 조건이 달라지는 경우에는 작업 전에 변경 범위와 금액을 먼저 안내하고 동의를 받은 뒤 진행합니다. 별도 시설 철거·원상복구 등은 작업 범위를 미리 협의합니다."
)
VISIT_PICKUP_FAQ = (
    "직접 방문해서 수거하나요? 미리 밖에 내놓아야 하나요?",
    "네. 강산자원은 서울·경기·인천의 가정집, 사무실, 사업장 등 수거 현장에 직접 방문합니다. 수거할 물건을 미리 1층이나 건물 밖에 내놓지 않으셔도 됩니다. 필요한 분해와 실내 반출을 포함해 작업 범위를 정합니다. 희망 날짜와 시간은 사진 견적 후 예약 가능한 일정에 맞춰 조율합니다."
)
PAYMENT_DOCUMENT_FAQ = (
    "카드 결제 또는 세금계산서 발행이 가능한가요?",
    "카드 결제는 불가능합니다. 현금 또는 계좌이체로 결제하실 수 있으며 세금계산서 발행은 가능합니다. 기업·학교·대학 연구실 등 비용 증빙이 필요하다면 견적 요청 시 세금계산서 발행 필요 여부, 부가세 포함 여부 및 발행 시점을 확인해 주세요. 연구비 카드 결제가 필수라면 기관의 계좌이체 및 세금계산서 정산 가능 여부를 먼저 확인해 주세요."
)
RESEARCH_PICKUP_FAQ = (
    "대학교·연구실의 대형 목재 포장박스나 나무 팔레트도 방문수거하나요?",
    "연구실이나 기업에서 장비·로봇 배송 후 남은 대형 목재 포장박스, 나무 팔레트(파렛트), 합판 등 일반 목재·포장재도 수거 상담이 가능합니다. 크기·수량·재질과 못이나 금속 부품, 운반 동선, 층수·엘리베이터 유무를 사진으로 보내 주시면 필요한 해체와 반출을 포함한 총비용 및 방문 가능 일정을 안내합니다. 실험 폐기물, 시약, 오염된 물품이나 특수 장비는 일반 목재·포장재 수거 범위와 구분합니다."
)
INQUIRY_POLICY_FAQS = [TOTAL_QUOTE_FAQ, VISIT_PICKUP_FAQ, PAYMENT_DOCUMENT_FAQ]


def apply(content, field_cases=None):
    """Update public policy copy without changing the site's configuration."""
    content.ANXIETY_FAQS.extend(INQUIRY_POLICY_FAQS)
    for i, (q, a) in enumerate(content.GENERAL_FAQS):
        if q == "결제는 어떻게 하나요?":
            content.GENERAL_FAQS[i] = (q, "현금이나 계좌이체로 결제합니다. 카드 결제는 불가능하며 세금계산서 발행은 가능합니다. 결제 시점과 부가세 포함 여부는 견적 상담 때 확인해 주세요.")
    for i, (label, value) in enumerate(content.FACTS):
        if label == "결제":
            content.FACTS[i] = (label, "현금·계좌이체. 카드 결제 불가, 세금계산서 발행 가능")
    for step in content.PROCESS_DETAIL:
        step["agree"] = [x.replace("결제 방법(현금·계좌이체, 사업장은 계산서 발행 가능)과 시점", "결제 방법(현금·계좌이체, 카드 결제 불가, 세금계산서 발행 가능)과 시점") for x in step["agree"]]

    if field_cases is not None:
        correct_cheongna(field_cases.DETAILS)

def correct_cheongna(details):
    # Keep original assets; put each confirmed before/after angle next to each other.
    case = next(d for d in details if d["slug"] == "incheon-seo-cheongna-two-queen-beds-mattress-frame-pickup")
    prefix = "field:incheon-seo-cheongna-two-queen-beds-mattress-frame-pickup-"
    photos = [
        ("queen-beds-before-video-still.jpg", "before", "퀸사이즈 침대 두 개를 붙여 사용하던 실제 현장 영상 캡처"),
        ("frame-long-process.jpg", "before", "청라 침대 프레임 긴 부품이 놓인 엘리베이터 앞 수거 전"),
        ("elevator-route-before.jpg", "after", "침대 프레임을 모두 수거한 뒤 비워진 같은 각도의 엘리베이터 앞"),
        ("frame-panel-process.jpg", "before", "다른 각도의 엘리베이터 앞에 놓인 침대 프레임 판재와 부품 수거 전"),
        ("elevator-side-before.jpg", "after", "침대 프레임 판재와 부품 수거 후 비워진 엘리베이터 옆 공간"),
        ("mattress-process.jpg", "before", "건물 출입구 쪽에 놓인 퀸 매트리스 방문수거 전"),
        ("entry-route-before.jpg", "after", "퀸 매트리스 수거 후 짐 없이 비워진 건물 출입구 통로"),
    ]
    assert {p[0] for p in case["photos"]} == {prefix + photo for photo, _, _ in photos}
    case["photos"] = [(prefix + photo, None, kind, caption) for photo, kind, caption in photos]
    case["cover"] = (1, 2)
    line = "프레임 및 매트리스 반출 후 엘리베이터 앞과 출입구 공용 공간 비우기"
    if line not in case["scope"]:
        case["scope"].append(line)
