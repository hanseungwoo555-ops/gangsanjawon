# -*- coding: utf-8 -*-
"""Frequently requested pickup situations. Public copy based on confirmed operating terms."""
import content as C
import service_policy as SP
import field_cases as FC

SP.apply(C, FC)

PRICE = "price.html#one-ton-cost"
SAME_DAY = "guide/same-day-pickup.html"
NIGHT = "guide/night-pickup.html"
REMOTE = "guide/contactless-pickup.html"
INVOICE = "guide/business-invoice.html"
HONGDAE = "cases/detail/mapo-hongdae-office-dead-opening-plants-same-day-pickup.html"
WREATH = "cases/detail/night-event-wreath-same-day-pickup.html"
PAJU = "cases/detail/paju-unjeong-warehouse-closure-bulk-waste-clear.html"
YEOUIDO = "cases/detail/yeouido-office-closure-same-day-desk-chair-fridge.html"
RESTAURANT = "cases/detail/yeouido-restaurant-closure-table-chair-removal.html"
SOFA_CASE = "cases/detail/apartment-white-leather-corner-sofa.html"
MASSAGE_CASE = "cases/detail/eunpyeong-sinsa-massage-chair-disassembly-pickup.html"

LINKS = (
    (PRICE, "폐기물 수거 1톤 비용", f"1톤 트럭 한 대 분량 {C.PRICE['ton1']} · 필요 해체·운반·폐기물 처리비 포함 총견적"),
    (SAME_DAY, "오늘 급한 폐기물 당일 수거", "오늘 안에 비워야 하는 집·사무실·매장, 배차와 반출 가능 시간 확인"),
    (NIGHT, "24시간 상담·새벽·야간 수거", "퇴근 후, 밤 9시·자정 이후, 오전 7시·주말 등 희망 시간 예약"),
    ("items/sofa.html", "소파·안마의자 방문수거 비용", "기본 배차비와 안마의자 별도 시작가, 분해·계단 반출 조건"),
    (REMOTE, "비대면 폐기물 방문수거", "현장에 없어도 수거 목록·출입 권한·완료 사진을 사전 협의"),
    ("items/plants.html", "개업 화분·화환 수거", "죽은 화분·흙·화환 받침대, 사무실·매장 방문수거"),
    (INVOICE, "세금계산서 발행 가능 여부", "현금·계좌이체, 카드 결제 불가 · 세금계산서 발행 가능"),
    ("local/index.html", "구·동별 폐기물 방문수거", "서울·경기·인천 지역별 안내와 실제 작업사진"),
    ("services/office.html", "사무실 야간 폐업 정리", "업무 종료 뒤 책상·의자·캐비닛·박스 수거 예약"),
    ("services/store.html", "식당·카페 야간 폐업 정리", "영업 종료 후 집기 수거와 고정 시설 철거 범위 구분"),
)
GUIDES = (
    dict(path=SAME_DAY, title="당일·급한 폐기물 방문수거 예약",
         desc="서울·경기·인천 오늘 급한 폐기물 수거. 24시간 상담, 배차 및 건물 반출 조건 확인 후 당일 예약. 실제 당일 사례.",
         answer="오늘 안에 가구·가전·생활짐을 비워야 한다면 지역과 수거할 물건 사진, 반드시 끝내야 하는 시간을 알려 주세요. 강산자원은 24시간 상담을 받고 해당 지역의 차량 배차와 반출 가능 시간을 확인해 당일 방문을 조율합니다. 실제 작업은 100% 예약제이며 즉시 출동이나 당일 완료를 보장하지 않습니다.",
         sections=(
             ("어떤 상황에서 당일 수거를 요청하나요?", (
                 "이삿짐센터가 떠난 뒤 남은 침대·소파·장롱을 퇴거 전에 치워야 하거나, 집을 인도하기 전에 원룸·오피스텔의 짐을 정리하는 경우입니다.",
                 "사무실 이전·임대차 종료일이 임박했거나 매장 행사 뒤 개업 화환과 죽은 화분을 오늘 치워야 하는 경우도 상담할 수 있습니다.",
             )),
             ("빠르게 배차 가능 여부를 확인하는 방법", (
                 "① 수거할 물건 전체와 큰 가구 사진 ② 시·구·동과 층수, 엘리베이터 유무 ③ 오늘 방문 가능한 시간과 완료 희망 시간 ④ 차량 정차 위치, 출입·반출 제한을 함께 보내 주세요.",
                 "사진으로 무료 가견적을 안내하고, 배차 가능 시간과 작업 범위를 합의합니다. 현장 확인 후 실견적을 확정합니다. 시간이 맞지 않으면 가능한 다음 예약 시간을 안내받을 수 있습니다.",
             )),
             ("당일 폐기물 수거 비용은?", (
                 f"기본 배차비는 {C.PRICE['base']}이고 1톤 트럭 한 대 분량은 {C.PRICE['ton1']}가 참고 기준입니다. 당일 수거도 분량·분해·층수와 필요한 인원을 확인한 뒤 견적을 안내합니다.",
             )),
         ),
         faqs=(("지금 바로 폐기물을 수거하러 올 수 있나요?", "24시간 문의할 수 있습니다. 현재 배차, 지역 및 반출 여건을 확인한 후 가능한 예약 시간을 안내합니다. 즉시 출동을 보장하지 않습니다."),
               ("일요일 당일 수거도 가능한가요?", "주말·공휴일에도 예약하며 빈 배차와 반출 여건을 확인한 뒤 당일 방문을 조율합니다. 홍대 개업 화분의 일요일 당일 수거 사례가 있습니다."),
               ("큰 가구를 집 밖에 미리 내놓아야 하나요?", "실내에서 필요한 분해 및 반출을 함께 상담할 수 있습니다. 사진과 층수·이동 경로를 알려 주세요."), C.SAME_DAY_FAQ, C.BOOKED_DATE_FAQ),
         cases=(HONGDAE, WREATH, YEOUIDO), related=(PRICE,NIGHT,REMOTE,"estimate.html","local/index.html")),
    dict(path=NIGHT, title="24시간 폐기물 수거 상담·새벽·야간 방문 예약",
         desc="연중무휴 24시간 상담. 저녁 7시 이후, 밤 8~11시, 자정 이후 심야·새벽, 오전 7·8시 방문 예약 안내.",
         answer="강산자원은 연중무휴 24시간 상담을 받습니다. 새벽이나 밤 12시 이후 심야, 오전 7시·8시, 저녁 7시 이후 밤 8시·9시·10시·11시에도 방문수거 예약을 받을 수 있습니다. 실제 작업은 100% 예약제이며 배차·건물 출입·소음·반출 가능 시간을 확인한 뒤 확정합니다.",
         sections=(
             ("원하는 시간대에 맞춰 예약하는 방법", (
                 "새벽·이른 아침: 이사 시작 전, 사무실 문을 열기 전, 창고 정리처럼 오전 일찍 작업이 필요한 경우 희망 시작 시간을 알려 주세요.",
                 "저녁·야간·심야: 퇴근 후 집에 돌아온 시간, 사무실 업무 종료 뒤, 식당·카페의 마지막 손님이 나간 뒤 등 작업 가능한 시간을 알려 주세요. 공동주택과 업무시설의 출입·승강기 제한을 함께 확인합니다.",
                 "토요일·일요일·대체공휴일·크리스마스·설날·추석 연휴도 예약 상담이 가능합니다. 늦은 밤에 급하게 요청하는 경우 당일 가능 여부는 배차 확인이 필요합니다.",
             )),
             ("야간 작업 전에 확인하는 사항", (
                 "수거 대상과 사진, 거주 지역(동까지), 층수·엘리베이터, 건물 관리실에서 정한 작업 시간, 차량 정차 가능 여부를 알려 주세요. 필요한 분해 작업의 범위와 소음 제한도 확인합니다.",
                 "사진 무료 가견적과 작업시간 확인 후 예약을 확정합니다. 실제 작업 비용은 품목·분량·현장 조건과 별도 작업 여부에 따라 안내합니다.",
             )),
         ),
         faqs=(("24시간 폐기물 수거라는 말은 언제든 즉시 출동한다는 뜻인가요?", "아닙니다. 상담은 24시간·연중무휴이고 실제 작업은 배차와 현장 여건을 확인한 100% 예약제입니다."),
               ("밤 10시나 자정 이후에도 수거 예약할 수 있나요?", "희망 시간으로 예약을 문의할 수 있습니다. 그날 배차 및 건물 출입·소음·반출 조건을 확인해 확정합니다."),
               ("주말이나 명절에도 예약하나요?", "토요일·일요일·공휴일과 설날·추석·크리스마스 연휴에도 예약 상담을 받습니다.")),
         cases=(WREATH,PAJU), related=(SAME_DAY,PRICE,"services/office.html","services/store.html","estimate.html")),
    dict(path=REMOTE, title="비대면 폐기물 방문수거·집에 없어도 수거 예약",
         desc="직장·타지역·이사·출국으로 현장에 있기 어려울 때 수거 목록, 출입 권한, 작업 범위를 사전 합의하고 완료 사진 확인.",
         answer="고객님이 현장에 직접 계시기 어려운 경우 강산자원에 비대면 방문수거를 상담할 수 있습니다. 예약 전에 수거 목록과 남길 물건, 출입 권한 및 작업 범위를 합의하고, 작업 전후 사진으로 확인합니다. 물품 선택이나 출입 제한 때문에 현장 확인이 필요한 경우에는 별도로 조율합니다.",
         sections=(
             ("비대면 수거를 요청하는 상황", (
                 "평일 회사에 출근해 방문 시간에 집을 비우는 경우, 다른 지역에 사는 가족이 부모님 댁을 정리하는 경우, 이사·출국 뒤 국내 집에 남은 가구·가전을 정리하는 경우입니다.",
                 "사무실이나 상가의 담당자가 현장에 계속 머무르기 어렵다면 수거 권한과 건물 출입 가능 시간을 담당자와 합의합니다.",
             )),
             ("비대면 예약에 필요한 정보", (
                 "수거할 물건과 남길 물건을 사진 또는 목록으로 구분해 주세요. 귀중품·서류·개인정보가 담긴 기기는 미리 분리하는 것이 좋습니다.",
                 "현장에 출입할 권한과 방법은 예약이 확정된 뒤 개별 연락으로만 협의합니다. 공개 댓글이나 문의 사진에 출입 비밀번호를 올리지 마세요.",
                 "사진 무료 가견적을 받은 후 작업 범위와 일정, 비용 확인 방법을 합의합니다. 현장 상황이나 범위가 사진과 다르면 변경 사항을 먼저 확인합니다. 완료 후 작업 전후 사진을 전달합니다.",
             )),
         ),
         faqs=(("집에 사람이 없어도 소파와 침대를 수거할 수 있나요?", "수거 대상과 남길 물건, 출입 권한, 현장 반출 조건을 사전에 합의할 수 있으면 비대면 수거를 상담할 수 있습니다."),
               ("작업 전에 사진으로 견적을 받을 수 있나요?", "네. 물건 전체와 각 품목, 층수와 출입 동선 사진을 보내면 무료 가견적을 안내합니다. 최종 비용은 현장 확인 후 확정합니다."),
               ("수거가 완료되면 어떻게 확인하나요?", "합의한 작업 범위를 마친 후 작업 전후 사진을 보내 드립니다.")),
         cases=("cases/detail/gangnam-samseong-contactless-moving-waste-2-truckloads.html",), related=("estimate.html","services/moving.html","services/emigration.html","services/estate.html",PRICE,NIGHT)),
    dict(path=INVOICE, title="세금계산서 발행 가능한 폐기물 방문수거·사업장 견적",
         desc="사무실·식당·카페·매장·대학교 연구실 방문수거 세금계산서 발행 가능. 현금·계좌이체, 카드 결제 불가. 홍대 사무실 실제 발행 사례.",
         answer=SP.PAYMENT_DOCUMENT_FAQ[1] + " 서울 마포구 홍대 사무실 개업 화분 당일 수거에서 고객 요청에 따라 실제로 세금계산서를 발행했습니다.",
         sections=(
             ("사업장 비용 증빙이 필요한 수거", (
                 "사무실 이전·폐업 시 책상·의자·캐비닛·박스, 식당·카페 폐업 시 테이블·의자·잔여 집기, 개업 후 죽은 화분이나 행사 화환의 방문수거를 상담할 수 있습니다.",
                 "기존 집기만 반출하는 작업인지 고정 시설 철거 또는 원상복구가 필요한지도 미리 구분해 주세요. 수거비와 별도 작업비는 사진 및 현장 조건으로 확인합니다.",
                 SP.TOTAL_QUOTE_FAQ[1],
                 SP.RESEARCH_PICKUP_FAQ[1],
             )),
             ("견적 전에 확인할 항목", (
                 "업체명, 수거할 품목과 수량, 건물의 층수·엘리베이터, 작업 희망일, 세금계산서 발행 필요 여부를 알려 주세요.",
                 "세금계산서 발행에 필요한 사업자 정보와 수신 연락처는 발행 협의 시 개별 연락으로 전달해 주세요. 부가세 포함 여부 및 발행 시점은 견적 단계에서 확인합니다.",
             )),
         ),
         faqs=(("화분 몇 개만 수거해도 세금계산서 발행을 상담할 수 있나요?", "네. 홍대 사무실에서 개업 화분 3개를 수거하면서 요청받은 세금계산서를 발행한 실제 기록이 있습니다. 발행 조건은 견적 요청 시 확인해 주세요."),
               ("견적 금액에는 부가세가 포함되어 있나요?", "사업장 견적 시 공급가액과 부가세 포함 여부를 확인해 주세요. 작업 범위, 수량, 현장 조건을 확인해 최종 금액을 안내합니다."),
               ("사무실·식당 영업 종료 후 작업도 예약하나요?", "업무·영업 종료 후 야간 방문을 상담할 수 있으며, 배차와 출입·반출 가능 시간을 확인해 예약합니다."), *SP.INQUIRY_POLICY_FAQS, SP.RESEARCH_PICKUP_FAQ),
         cases=(HONGDAE,), related=("services/office.html","services/store.html","items/plants.html","items/pallet-wood.html",NIGHT,PRICE)),
)
# Existing canonical pages get specific supporting answers and links rather than duplicate pages.
CONTEXT = {
    "price.html": ("급한 수거·사업장 견적도 함께 확인하세요", "오늘 안에 수거하거나 늦은 밤 수거를 원할 때는 배차와 반출 조건을 확인합니다. 사업장 비용 증빙이 필요하면 세금계산서 발행을 견적 요청 시 상담해 주세요.", (SAME_DAY,NIGHT,INVOICE,REMOTE)),
    "estimate.html": ("일정과 상황에 맞는 방문수거", "오늘 급한 수거, 늦은 밤·새벽, 현장 부재, 사업장 증빙 등 필요한 조건을 먼저 확인해 주세요.", (SAME_DAY,NIGHT,REMOTE,INVOICE)),
    "faq.html": ("상황별 폐기물 수거 질문", "배차가 필요한 당일 작업과 야간 예약, 비대면 수거, 사업장 비용 증빙에 관한 안내입니다.", (SAME_DAY,NIGHT,REMOTE,INVOICE)),
    "items/sofa.html": ("소파와 안마의자 수거 비용을 비교할 때", f"소파의 방문수거 기본 배차비는 {C.PRICE['base']}이고 안마의자는 방문수거·처리 별도 시작가 20만원부터입니다. 소파는 좌석 수와 연결부, 안마의자는 무게·분해 범위와 계단·승강기 여건에 따라 최종 금액이 달라집니다. 폐기물 종류가 여러 가지라면 한 번에 사진을 보내 주세요.", (PRICE,SOFA_CASE,MASSAGE_CASE,SAME_DAY)),
    "items/plants.html": ("죽은 개업 화분·행사 화환 방문수거", "흙이 든 화분은 개수와 크기, 화분 재질 및 계단 반출 조건을 확인합니다. 꽃과 받침대가 남은 화환은 행사 종료 후 희망 시간을 알려 주세요. 홍대에서는 일요일 당일 예약으로 계단 반출을 진행하고 세금계산서를 발행했으며, 장위동에서는 밤 9시에 화환을 수거했습니다.", (HONGDAE,WREATH,"items/wreath.html",INVOICE,SAME_DAY)),
    "items/wreath.html": ("개업·행사 종료 후 화환을 오늘 치워야 한다면", "화환 전체와 받침대의 사진, 수량, 행사 종료 시간과 건물 출입 조건을 보내 주세요. 장위동에서는 당일 요청 후 저녁 9시에 화환 3개를 방문수거했습니다.", (WREATH,NIGHT,SAME_DAY,"items/plants.html")),
    "services/office.html": ("사무실 폐업·이전 야간 수거와 비용 증빙", "업무 종료 후 책상·의자·캐비닛·박스를 정리해야 한다면 건물 작업 가능 시간과 승강기 예약, 차량 정차 조건을 확인합니다. 세금계산서가 필요하면 견적 요청 시 알려 주세요. 집기 수거와 고정 시설 철거는 작업 범위를 나누어 상담합니다.", (NIGHT,INVOICE,YEOUIDO,PRICE)),
    "services/store.html": ("식당·카페 영업 종료 후 야간 폐업 정리", "마지막 영업 후 홀 테이블·의자, 잔여 집기를 철수해야 한다면 희망 종료 시점, 건물 출입·소음 제한, 주방 설비와 고정 시설의 철거 여부를 알려 주세요. 여의도 음식점에서는 홀의 테이블과 의자 등 집기를 수거한 실제 사례가 있습니다.", (NIGHT,INVOICE,RESTAURANT,PRICE)),
    "services/outdoor.html": ("사무실·매장 개업 화분과 화환 정리", "죽은 화분이나 행사 화환만 몇 개 남았거나 흙 무게 때문에 계단으로 옮기기 어렵다면 사진으로 상담해 주세요.", ("items/plants.html","items/wreath.html",HONGDAE,WREATH)),
    "services/moving.html": ("이사 후 남은 폐기물, 현장에 없어도 상담", "퇴거일이 임박했거나 이사 후 현장에 계시기 어렵다면 희망 방문 시간과 남길 물건을 알려 주세요.", (SAME_DAY,REMOTE,PRICE)),
    "services/emigration.html": ("출국 이후 국내 집 비대면 정리", "현장에 계시기 어렵다면 수거 대상과 출입 권한을 사전에 협의해 방문수거를 상담합니다.", (REMOTE,PRICE)),
    "local/index.html": ("구·동별 폐기물 방문수거 예약", "서울·경기·인천에서 구와 동, 수거 품목 및 반출 조건과 희망 시간을 알려 주세요. 가까운 지역 안내에서 실제 작업사진을 확인하고, 당일·야간 배차 및 비대면 작업은 별도로 상담할 수 있습니다.", ("local/seoul.html","local/gyeonggi.html","local/incheon.html",SAME_DAY,NIGHT,REMOTE,PRICE)),
    "local/mapo.html": ("홍대·마포구 당일 화분 수거와 세금계산서", "홍대 사무실에서 죽은 개업 화분 3개를 일요일 당일 예약으로 수거하고 세금계산서를 발행한 사례가 있습니다.", (HONGDAE,"items/plants.html",INVOICE,SAME_DAY)),
    "local/seongbuk.html": ("성북구 장위동 당일 야간 화환 수거", "장위동 행사 화환 3개를 당일 요청 후 밤 9시에 방문수거한 실제 사례입니다.", (WREATH,NIGHT,"items/wreath.html")),
    HONGDAE: ("같은 상황의 수거 예약 안내", "개업 화분 수거와 당일 예약, 세금계산서 발행에 필요한 정보를 확인하세요.", ("items/plants.html",SAME_DAY,INVOICE,"local/mapo.html")),
    WREATH: ("화환 당일·야간 수거를 예약하려면", "행사 종료 시간과 건물 반출 가능 시간을 알려 주세요.", ("items/wreath.html",NIGHT,SAME_DAY,"local/seongbuk.html")),
    PAJU: ("이른 아침·새벽 작업 예약", "창고나 사업장의 작업 시작 시간을 조율할 수 있습니다.", (NIGHT,"services/business.html",PRICE)),
    YEOUIDO: ("급한 사무실 집기 정리", "현재 배차 및 건물 반출 조건을 확인해 예약을 안내합니다.", (SAME_DAY,"services/office.html",INVOICE)),
    RESTAURANT: ("식당·카페 폐업 집기 수거와 야간 예약 안내", "홀 집기만 철수하는 작업과 철거·원상복구 범위를 구분해 상담해 주세요.", ("services/store.html",NIGHT,INVOICE)),
}

LABELS = {path: label for path, label, _ in LINKS}
LABELS.update({
    "estimate.html": "무료 사진 견적·작업 절차",
    "items/wreath.html": "화환 방문수거 안내",
    "services/moving.html": "이사 전후 남은 짐 수거",
    "services/emigration.html": "이민·출국 전후 집정리",
    "services/estate.html": "부모님 댁·유품정리",
    "services/business.html": "창고·사업장 폐기물 수거",
    "local/seoul.html": "서울 구·동별 방문수거",
    "local/gyeonggi.html": "경기 지역별 방문수거",
    "local/incheon.html": "인천 지역별 방문수거",
    "local/mapo.html": "마포구 방문수거 사례",
    "local/seongbuk.html": "성북구 방문수거 사례",
    HONGDAE: "홍대 일요일 당일 개업 화분 수거·세금계산서 발행",
    WREATH: "장위동 밤 9시 화환 3개 당일 수거",
    PAJU: "파주 운정 오전 7시 창고 폐업 정리",
    YEOUIDO: "여의도 사무실 당일 폐업 집기 수거",
    RESTAURANT: "여의도 음식점 홀 집기 수거",
    SOFA_CASE: "목동 대형 코너 소파 수거",
    MASSAGE_CASE: "신사동 안마의자 분해 수거",
})

# Public policy answers on the existing canonical pages, without new landing-page duplication.
_PUBLIC_POLICY_SUMMARY = "강산자원은 합의한 수거 물품의 필요한 해체·분해 비용, 운반비, 폐기물 처리비를 포함한 총비용을 견적으로 안내합니다. 직접 방문수거하며, 현금·계좌이체로 결제할 수 있습니다. 카드 결제는 불가능하고 세금계산서 발행은 가능합니다. 부가세 포함 여부와 발행 시점은 견적 때 확인해 주세요."
def _add_policy_context(path, new_title, copy, links):
    if path in CONTEXT:
        title, old_copy, old_links = CONTEXT[path]
        CONTEXT[path] = (title, old_copy + " " + copy, tuple(dict.fromkeys((*old_links, *links))))
    else:
        CONTEXT[path] = (new_title, copy, links)

_add_policy_context("price.html", "해체·운반·폐기 포함 총견적 및 결제", SP.TOTAL_QUOTE_FAQ[1] + " " + SP.PAYMENT_DOCUMENT_FAQ[1], (INVOICE,"estimate.html"))
_add_policy_context("estimate.html", "방문수거 견적과 결제 방법", _PUBLIC_POLICY_SUMMARY, (INVOICE, "price.html"))
for _path in ("services/office.html", "services/business.html"):
    _add_policy_context(_path, "기업·대학 연구실 방문수거 및 비용 증빙", SP.RESEARCH_PICKUP_FAQ[1] + " " + _PUBLIC_POLICY_SUMMARY, ("items/pallet-wood.html", INVOICE, "price.html"))
for _path in ("services/academy-clearout.html", "services/store.html", "services/warehouse-clearout.html", "services/clinic-clearout.html", "services/household.html", "services/stair-carry.html"):
    _add_policy_context(_path, "방문수거 총비용·결제 안내", _PUBLIC_POLICY_SUMMARY, (INVOICE, "price.html"))
_add_policy_context("items/pallet-wood.html", "대학·연구실 대형 목재 포장박스·나무 팔레트 방문수거", SP.RESEARCH_PICKUP_FAQ[1] + " " + _PUBLIC_POLICY_SUMMARY, (INVOICE,"price.html","services/business.html"))
_add_policy_context("items/office-furniture.html", "사업장 방문수거 총견적·세금계산서", _PUBLIC_POLICY_SUMMARY, (INVOICE,"price.html"))
_add_policy_context("about.html", "결제 방법과 세금계산서", SP.PAYMENT_DOCUMENT_FAQ[1], (INVOICE,"price.html"))
_add_policy_context("contact.html", "방문수거와 결제 방법", SP.VISIT_PICKUP_FAQ[1] + " " + SP.PAYMENT_DOCUMENT_FAQ[1], (INVOICE,"estimate.html"))

LABELS.update({"price.html": "폐기물 수거 총비용 및 견적 기준", "items/pallet-wood.html": "목재 포장박스·나무 팔레트 수거 안내"})
