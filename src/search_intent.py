# -*- coding: utf-8 -*-
"""Search intent improvements after the 2026-12-20 unbranded 100-query audit.
Only confirmed operating terms and published examples. Existing URLs are retained.
"""
TITLES = {
    "local/seoul.html": "서울 대형폐기물 방문수거 업체·가구 수거 | 강산자원",
    "local/eunpyeong.html": "은평구 대형폐기물 방문수거·매트리스·안마의자 | 강산자원",
    "local/goyang.html": "고양시 덕양구·일산 폐기물 방문수거 | 강산자원",
    "local/incheon.html": "인천 가정집 대형폐기물·가구 방문수거 | 강산자원",
    "local/gyeonggi.html": "경기도 가정집 폐기물·집정리·유품정리 방문수거 | 강산자원",
    "services/household.html": "서울·경기·인천 대형폐기물·가구 방문수거 업체 | 강산자원",
    "services/moving.html": "서울·경기·인천 이사 폐기물 수거·이사 후 남은 짐 정리 | 강산자원",
    "services/small.html": "소량 폐기물 방문수거 비용·가구 한 개 수거 | 강산자원",
    "services/estate.html": "서울·경기·인천 유품정리·부모님 집 가구 수거 | 강산자원",
    "services/business.html": "인테리어 후 폐기물 수거·공사 잔재 방문견적 | 강산자원",
    "items/mattress.html": "매트리스 수거 비용·킹사이즈 한 장 방문수거 | 서울·경기·인천 강산자원",
    "items/wardrobe.html": "장롱 분해 수거 비용·붙박이장 해체 | 서울·경기·인천 강산자원",
    "items/sofa.html": "소파 방문수거 비용·안마의자 폐기 비용 | 강산자원",
    "items/bed-mattress.html": "모션베드·전동침대 폐기 수거·침대 프레임 해체 | 강산자원",
    "items/fridge.html": "양문형 냉장고 문짝 분해·대형 냉장고 방문수거 | 강산자원",
    "items/books.html": "헌책 대량 수거·책 1,000권 이상·책장 방문수거 | 강산자원",
    "price.html": "폐기물 수거 1톤 비용·기본 배차비 10만원부터 | 강산자원",
    "estimate.html": "당일·주말·비대면 폐기물 수거 예약·사진 무료견적 | 강산자원",
    "column/cost-company.html": "대형폐기물 방문수거 업체 고르는 법·비용과 범위 비교 | 강산자원",
    "reviews.html": "폐기물 수거 고객 후기·실제 작업사진 | 강산자원",
}
DESCRIPTIONS = {
    "local/seoul.html": "서울 25개 구에서 대형폐기물·가구·생활짐을 집 안에서 분해해 방문수거. 실제 사례와 비용 기준.",
    "local/eunpyeong.html": "은평구 갈현동 매트리스·수납침대, 신사동 안마의자, 수색동 이사 후 짐정리 실제 사례.",
    "local/goyang.html": "고양시 덕양구 화정1동 안마의자, 화정동 옥상 정리와 일산 침대·장롱 수거 실제 사례.",
    "local/incheon.html": "인천 부평구 양문형 냉장고 분해 수거 사례. 가정집 매트리스·가구 등 구·군 방문 상담.",
    "local/gyeonggi.html": "경기 부천 가족 유품정리와 고양 가구·가전 수거 실제 사례. 가구·생활짐 정리 안내.",
    "services/household.html": "대형폐기물·가구를 집 안에서 꺼내 필요하면 분해해 방문수거. 스티커 직접 배출과 견적 범위 비교.",
    "services/moving.html": "이삿짐센터가 떠난 뒤 남은 가구·가전·책·생활짐과 이사 전 폐기물 수거. 실제 전후 사진.",
    "services/small.html": "매트리스·장롱·소파 한 개도 방문수거 상담. 기본 배차비와 품목별 조건을 확인합니다.",
    "services/estate.html": "고인·부모님 집에서 남길 물건을 구분한 뒤 가구·가전·생활짐 정리. 노원·부천 실제 기록.",
    "services/business.html": "공사 후 마대·폐목재·잔재만 수거하는 견적과 시설 철거 견적은 별도. 실제 현장 사진.",
    "items/mattress.html": "매트리스 수거 기본 배차비 10만원부터. 싱글·퀸·킹·라지킹 한 장, 크기·층수·반출 조건별 견적.",
    "items/wardrobe.html": "장롱 분해 수거 비용은 통수·문짝·고정 상태·층수 조건으로 결정. 삼성동·당산2동 실제 사례.",
    "items/sofa.html": "소파 방문수거 기본 배차비 10만원부터, 안마의자 별도 시작가 20만원부터. 실제 분해 사례.",
    "items/bed-mattress.html": "모션베드·전동침대와 무거운 일반 침대 프레임 해체 수거. 모터·승강기 조건별 견적과 실제 기록.",
    "items/fridge.html": "양문형 냉장고 문짝·부품 분리 필요성, 엘리베이터 반출 조건, 부평구 실제 수거 사례.",
    "items/books.html": "책 1,500권 실제 정리, 헌책·전집·책장 함께 방문수거. 수량·무게·계단 조건별 견적.",
    "price.html": "기본 배차비 10만원부터, 1톤 트럭 한 대 분량 30~40만원 정도. 해체·운반·폐기 포함 총견적, 안마의자 별도 시작가와 사례.",
    "estimate.html": "당일·주말·공휴일·비대면 수거 예약, 24시간 상담과 사진 무료견적. 해체·운반·폐기 포함 총비용, 세금계산서 발행 안내.",
    "column/cost-company.html": "서울 대형폐기물 방문수거 업체 비교 시 실내 분해·반출, 확정 견적 포함 범위, 후기와 사례 확인.",
    "reviews.html": "네이버·당근 고객 후기 원본 채널과 구글 지도, 공개 작업사례로 업체의 실제 작업 범위를 확인하세요.",
}


def detail(slug, label):
    return "cases/detail/" + slug + ".html", label


def insta(slug, label):
    return "cases/instagram/" + slug + ".html", label


# Each entry has a distinct question/answer and links to actual evidence or the specific
# service section. No implied job history in regions where evidence has not been published.
BLOCKS = {
    "local/seoul.html": (
        "서울에서 대형폐기물 방문수거 업체를 찾는다면",
        "구청 신고는 직접 지정 장소로 물건을 내놓을 수 있을 때 비교할 방법입니다. 소파·침대·장롱을 집 안에서 꺼내기 어렵거나 가구와 생활짐이 함께 남았다면 방문수거를 상담할 수 있습니다. 강산자원은 서울 25개 구에서 필요한 분해·반출을 포함해 견적을 안내하며, 기본 배차비는 10만원부터입니다. 의뢰 전에 비용 포함 범위와 실제 작업 기록을 확인하세요.",
        (("column/cost-company.html", "업체 선택·비용 비교 기준"),
         ("price.html", "기본 배차비·1톤 수거 비용"),
         detail("mangwon-villa-2nd-3rd-floor-whole-house-clear", "마포 망원동 빌라 2·3층 실제 수거"),
         detail("gangdong-amsa-fridge-washer-wardrobe-clear", "강동 암사동 가구·가전 수거")),
    ),
    "local/eunpyeong.html": (
        "은평구 갈현동 매트리스·신사동 안마의자 수거 사례",
        "갈현동에서는 매트리스에 책상·의자와 유아용품을 함께 수거한 기록과 수납형 침대를 분해한 기록이 있습니다. 신사동에서는 대형 안마의자 한 대를 집 안에서 분해해 반출했습니다. 각 사례의 실제 수거 범위를 보고 같은 품목이라도 층수와 출입 동선을 사진으로 알려 주세요. 은평구 내 방문 일정은 예약 상담으로 확인합니다.",
        (detail("eunpyeong-galhyeon-household-mattress-furniture", "갈현동 매트리스·가구 전후"),
         detail("bed-mattress-storage-frame", "갈현동 수납침대 전후"),
         detail("eunpyeong-sinsa-massage-chair-disassembly-pickup", "신사동 안마의자 전후"),
         ("items/mattress.html", "매트리스 한 장 수거 비용")),
    ),
    "local/goyang.html": (
        "고양시 덕양구 화정동에서 방문수거한 실제 기록",
        "화정1동 아파트에서 대형 안마의자를 정리했고, 화정동 주택 옥상에서는 가구·봉투 짐·실내 자전거를 정리한 현장이 있습니다. 덕양구와 일산의 방문수거를 상담할 때 동네, 층수, 승강기 규격이나 옥상에서 내려오는 길을 확인합니다. 아래 사진으로 실제 현장별 작업 범위를 확인해 보세요.",
        (detail("goyang-hwajeong-massage-chair", "화정1동 안마의자 전후"),
         detail("rooftop-furniture-bags-exercise-bike", "화정동 옥상 정리 전후"),
         ("items/sofa.html#massage-chair", "안마의자 수거 비용 기준")),
    ),
    "local/gyeonggi.html": (
        "경기도 부모님 집정리·유품정리와 가구 수거",
        "부천의 가족이 정리하던 집에서 장롱·화장대·베란다 짐 수거를 요청한 현장이 공개돼 있습니다. 고양시에서도 가구 정리 기록이 있습니다. 유품정리는 먼저 가족이 가져갈 물건과 수거할 물건을 구분한 뒤 사진을 보내 주세요. 집 전체 정리와 몇 점만 수거하는 경우를 나눠 견적을 안내합니다.",
        (detail("bucheon-estate-family-help", "부천 가족이 맡긴 실제 유품정리"),
         ("services/estate.html", "유품정리·부모님 집정리 안내"),
         ("local/goyang.html", "고양시 실제 방문수거 사례")),
    ),
    "local/incheon.html": (
        "인천 가정집 가구·매트리스 한 장도 방문수거할 수 있나요?",
        "인천의 구·군에서도 매트리스 한 장, 침대 프레임, 소파, 여러 가구와 가전의 방문수거를 상담할 수 있습니다. 공개된 부평구 양문형 냉장고 사례에서는 통째로 승강기에 들어가지 않아 문짝과 부품을 분리했습니다. 실제 예약은 지역과 반출 조건을 확인해 안내합니다.",
        (("items/mattress.html", "매트리스 방문수거 비용"),
         ("services/small.html", "가구 한 점 소량 방문수거"),
         detail("building-corridor-side-by-side-fridge-disassembly", "부평구 대형 냉장고 분해 수거")),
    ),
    "services/small.html": (
        "폐기물 소량 방문수거 비용: 한 개와 여러 개",
        "가구·가전 한 개 또는 매트리스 한 장만 맡기는 경우도 기본 배차비는 10만원부터입니다. 이는 모든 품목의 고정가격이 아니며 안마의자는 별도 시작가 20만원부터입니다. 여러 점을 한 번에 버릴 경우 각각의 사진과 수량을 함께 보내면 전체 반출 조건을 확인해 견적을 안내합니다.",
        (("items/mattress.html", "매트리스 한 장"),
         ("items/wardrobe.html", "장롱 한 통"),
         ("items/sofa.html#massage-chair", "안마의자 별도 비용"),
         ("price.html", "소량·1톤 비용 기준")),
    ),
    "services/estate.html": (
        "고인·부모님 집에 남은 가구와 가전을 정리하려면",
        "가족이 보관할 사진·서류·귀중품과 수거할 장롱·침대·가전·생활짐을 구분합니다. 노원구 중계동은 가족이 다시 살 집을 정리한 공개 사례이고, 부천은 가족이 일부 정리한 뒤 남은 장롱·화장대·베란다 짐을 맡긴 사례입니다. 필요 범위를 먼저 합의하며, 특수 청소·소독 또는 별도 복구가 필요하면 수거 견적과 구분합니다.",
        (detail("nowon-estate-cleanup", "서울 노원구 중계동 유품정리"),
         detail("bucheon-estate-family-help", "경기 부천 유품정리"),
         ("items/books.html", "책·서류·책장 정리")),
    ),
    "services/business.html": (
        "인테리어 후 폐기물 수거: 공사는 끝났고 잔재만 남은 경우",
        "철거가 끝난 현장의 마대·폐목재·판재·석고보드 등은 이미 분리된 상태인지, 마대 내용물과 개수·무게, 엘리베이터 사용 및 차량 접근 가능 여부를 먼저 확인합니다. 고정 시설 해체 비용과 잔재 수거 비용은 구분하며, 별도 배출 기준이 필요한 자재는 가능 여부를 먼저 상담합니다. 강남구 사무실의 마대·자재 수거 기록과 논현2동의 이사 후 석고보드 정리 기록을 확인할 수 있습니다.",
        (detail("gangnam-office-interior-waste", "강남 사무실 인테리어 잔재 기록"),
         detail("gangnam-nonhyeon-after-move-leftovers", "논현2동 석고보드·짐 정리"),
         ("services/demolition.html", "철거와 잔재 수거 범위 구분")),
    ),
    "items/bed-mattress.html": (
        "모션베드·전동침대 폐기 수거와 일반 침대의 차이",
        "전동침대는 매트리스 외에 전동 구동부와 프레임이 있어 반출 조건을 별도로 확인합니다. 고장 난 경우도 억지로 작동하거나 분해하지 말고 전체 사진과 제품명, 출입문·층수·엘리베이터 정보를 보내세요. 실제 모션베드 정리 기록은 인스타그램에서 확인했고 촬영 지역은 공개되지 않았습니다.",
        (insta("ig-motion-bed-electric", "실제 모션베드·전동침대 정리 기록"),
         ("items/bed-mattress.html#motion-bed", "전동침대 견적 조건"),
         ("items/mattress.html", "프레임은 남기고 매트리스만")),
    ),
    "items/wardrobe.html": (
        "장롱 분해 수거 비용은 무엇을 기준으로 하나요?",
        "이동식 장롱 한 통과 벽에 고정된 붙박이장은 해체 범위가 다릅니다. 기본 배차비 10만원부터는 장롱 한 통의 확정 가격이 아니며, 문짝 수·판재·고정 상태·분해 후 반출 거리와 층수를 확인합니다. 강남 삼성동 10짝 대형 장롱과 영등포 당산2동 수납장 작업의 실제 사진을 비교해 보세요.",
        (detail("wardrobe-blue-door-10-panel", "삼성동 대형 장롱 분해 전후"),
         detail("yeongdeungpo-dangsan-wardrobe-shelf", "당산2동 장롱·수납장 분해 전후"),
         ("items/wardrobe.html#wardrobe-built-in", "상세 견적 기준")),
    ),
    "items/sofa.html": (
        "소파 방문수거 비용과 안마의자 폐기 비용",
        "일반 소파의 방문수거 기본 배차비는 10만원부터이고, 안마의자 방문수거·처리는 20만원부터입니다. 어느 금액도 개별 제품의 확정 견적이 아닙니다. 소파는 좌석 수와 연결부, 전동 리클라이너 등 구조를 확인하고, 안마의자는 분해 범위와 무게·반출 동선을 별도로 확인합니다.",
        (("items/sofa.html#sofa-pickup", "소파 분리·수거 견적"),
         ("items/sofa.html#massage-chair", "안마의자 별도 시작가"),
         detail("apartment-white-leather-corner-sofa", "목동 대형 코너 소파 사례"),
         detail("eunpyeong-sinsa-massage-chair-disassembly-pickup", "신사동 안마의자 분해 사례")),
    ),
    "items/fridge.html": (
        "양문형 냉장고 문짝 분해가 필요할 때",
        "큰 냉장고가 엘리베이터 문에 걸리는 경우 고객이 먼저 문짝이나 배선을 떼지 마세요. 제품 모델과 냉장고·승강기 문 폭, 내부 공간과 복도를 확인한 후 분리 및 반출 가능 여부를 안내합니다. 인천 부평구의 공개 현장에서는 양문형 냉장고 문짝과 부품을 분리해 승강기로 수거했습니다.",
        (detail("building-corridor-side-by-side-fridge-disassembly", "부평구 양문형 냉장고 실제 전후"),
         ("items/fridge.html#oversized-fridge", "냉장고 분해 및 무상수거 비교")),
    ),
    "items/books.html": (
        "책 1,000권 이상과 책장까지 한 번에 정리할 경우",
        "책 약 1,500권을 정리해 책장 두 개를 비운 실제 기록이 있습니다. 수백 권에서 천 권 단위라면 책장 칸 수와 책 더미 사진, 묶음 또는 박스 수량을 보내 주세요. 책장은 남기고 책만 수거할지, 책장까지 버릴지 구분합니다. 폐기 목적의 유료 방문수거이며 중고책 매입이나 보안 문서 파쇄를 안내하는 서비스는 아닙니다.",
        (insta("ig-books-1500-bookshelves", "책 약 1,500권 실제 정리"),
         detail("books-stacks-empty-bookcase-clear", "여의동 책 수백 권과 책장 정리"),
         ("items/storage-furniture.html", "책장·수납장 방문수거")),
    ),
    "column/cost-company.html": (
        "서울 대형폐기물 방문수거 업체를 비교할 때 확인할 네 가지",
        "① 집 안에서 꺼내고 필요한 경우 분해하는 범위인지, ② 사진 가견적과 현장 확정 견적의 차이 및 포함 항목, ③ 예약·추가 비용 기준, ④ 실제 작업 전후와 원본 고객 후기가 있는지 확인하세요. 폐기물 종류별 배출·처리 경로와 필요한 허가·등록 정보는 업체에 직접 확인하는 것이 좋습니다. 직접 안전하게 내놓을 수 있다면 지자체 신고 배출과 비교하세요. 강산자원의 비용 기준과 사례는 아래에서 확인할 수 있습니다.",
        (("price.html", "수거비와 비용 포함 범위"),
         ("estimate.html#booking-options", "방문수거 예약 조건"),
         ("cases/index.html", "실제 작업사례"),
         ("reviews.html", "고객 후기 원본 채널")),
    ),
    "reviews.html": (
        "서울 폐기물 수거 업체의 실제 고객 후기는 어디서 확인하나요?",
        "강산자원 홈페이지의 일부 후기는 고객이 남긴 네이버 플레이스·당근 후기 원문입니다. 후기 수와 평점은 업체 정보에 있는 확인일 기준으로 보고 최신 정보는 원본 채널에서 확인해 주세요. 작업 전후를 함께 보면 해당 업체가 어떤 물건을 어떤 조건에서 수거했는지 파악할 수 있습니다.",
        (("cases/index.html", "작업 전후·현장 상세 기록"),
         ("about.html", "강산자원 대표와 운영 정보"),
         ("contact.html", "구글 지도·네이버·당근 원본 채널")),
    ),
}

# Second pass: transfer discovery from helpful, already-published guides to the
# specific transactional pages. Each answer adds an actual decision or quote
# variable and links to the most relevant existing canonical/section.
BLOCKS.update({
    "guide/bulky-waste-disposal.html": (
        "서울 대형폐기물 수거 업체와 구청 직접 배출을 비교할 때",
        "신고 수수료만 비교하면 집 안에서 분해하고 지정 장소까지 옮기는 작업이 빠질 수 있습니다. 직접 옮길 수 없다면 업체에 실내 분해·수거·처리까지 포함되는지, 사진 가견적과 최종 견적이 어떻게 달라지는지 확인하세요. 견적에 포함된 범위가 같아야 비교할 수 있습니다.",
        (("local/seoul.html", "서울 대형폐기물 방문수거 지역·사례"),
         ("column/cost-company.html", "폐기물 수거 업체를 고를 때 확인할 기준"),
         ("price.html#one-ton-cost", "기본 배차비와 1톤 분량 비용"),
         ("estimate.html#booking-options", "당일·주말·비대면 예약 조건")),
    ),
    "column/household-waste.html": (
        "집 안에서 가구를 꺼내는 작업까지 맡기려면",
        "혼자 옮기기 어려운 짐은 밖에 미리 내놓을 수 있는 경우와 실내 분해가 필요한 경우를 나누어 견적을 비교하세요. 장롱 문짝, 수납형 침대 프레임, 냉장고처럼 통로에 걸리는 물건은 각각의 크기와 구조, 현관·계단 사진이 중요합니다. 여러 품목은 사진을 한 장씩 보내 전체 범위를 합의하는 것이 좋습니다.",
        (("services/household.html", "가정집에서 분해·수거하는 작업 범위"),
         ("services/small.html", "가구 한 개 또는 소량 폐기물 방문수거"),
         ("column/cost-company.html", "업체 비교 시 확인할 견적 포함 항목"),
         ("estimate.html#booking-options", "방문 시간과 예약 조건")),
    ),
    "column/mattress-bed.html": (
        "킹사이즈 매트리스 한 장과 침대 전체 수거의 견적 차이",
        "킹 또는 라지킹 매트리스만 버리고 프레임은 남기는 경우, 프레임의 해체 작업이 포함되지 않습니다. 다만 제품 자체의 크기·두께와 층수, 엘리베이터 통과 여부는 따로 확인합니다. 전동침대까지 버리는 경우에는 모터와 프레임의 분리 범위도 확인해야 하므로 매트리스만 수거하는 견적과 구분해 상담하세요.",
        (("items/mattress.html", "싱글·퀸·킹 매트리스 한 장 수거 비용 기준"),
         ("items/bed-mattress.html#motion-bed", "모션베드·전동침대 폐기 수거"),
         ("services/small.html", "한두 점 소량 방문수거"),
         detail("eunpyeong-galhyeon-household-mattress-furniture", "갈현동 매트리스와 가정집 짐 수거 실제 사례")),
    ),
    "column/wardrobe.html": (
        "장롱 분해 수거 비용을 문의하기 전에 문짝과 고정 상태를 확인하세요",
        "장롱의 가로 폭만으로 견적을 정할 수는 없습니다. 이동식 장롱인지 고정된 붙박이장인지, 문짝과 내부 선반이 몇 개인지, 계단으로 내려야 하는지에 따라 작업 범위가 달라집니다. 장롱 한 통과 여러 통을 함께 맡기는 경우도 구분해 전체 사진과 내부 사진을 보내 주세요.",
        (("items/wardrobe.html#wardrobe-built-in", "장롱 분해·붙박이장 해체 견적 기준"),
         ("price.html", "기본 배차비와 수거 비용 포함 범위"),
         detail("wardrobe-blue-door-10-panel", "삼성동 대형 장롱 실제 분해 수거")),
    ),
    "column/sofa.html": (
        "소파와 안마의자 폐기 비용은 같은 기준인가요?",
        "두 품목은 구조와 무게가 다릅니다. 소파는 좌석 수와 모듈 연결부, 안마의자는 구동부와 분해 필요성을 각각 확인합니다. 강산자원 수거 기본 배차비는 10만원부터이며 안마의자 수거·처리는 별도 20만원부터입니다. 제품마다 확정 가격은 다르므로 같은 금액으로 계산하지 않고 사진을 보고 견적을 안내합니다.",
        (("items/sofa.html#sofa-pickup", "소파 방문수거 비용 조건"),
         ("items/sofa.html#massage-chair", "안마의자 폐기 비용·분해 수거"),
         detail("eunpyeong-sinsa-massage-chair-disassembly-pickup", "신사동 안마의자 실제 분해 사례")),
    ),
    "column/fridge.html": (
        "양문형 냉장고가 엘리베이터보다 클 때 문짝 분리도 가능한가요?",
        "냉장고 본체를 통째로 내보낼 수 있는지 확인하는 것이 먼저입니다. 문짝 분리가 필요한 경우 제품 구조와 통로 폭에 따라 작업 방법을 결정합니다. 부평구 건물에서 양문형 냉장고의 문짝과 부품을 분리한 실제 기록처럼, 냉장고 전체와 현관·승강기 사진을 보내 주세요. 스스로 전선이나 배관을 분리할 필요는 없습니다.",
        (("items/fridge.html#oversized-fridge", "대형 냉장고 문짝 분해·반출 상담"),
         detail("building-corridor-side-by-side-fridge-disassembly", "부평구 양문형 냉장고 실제 작업 전후"),
         ("local/incheon.html", "인천 가정집 가구·가전 방문수거")),
    ),
    "column/moving.html": (
        "이사업체가 떠난 다음에도 남은 짐을 수거할 수 있나요?",
        "이삿짐을 옮기고 나서 처분할 가구가 남거나 새집에서 가져가지 않을 물건이 생길 수 있습니다. 실내에서 꺼내야 할 짐인지 1층에 이미 모아둔 짐인지 구분하면 견적을 비교하기 좋습니다. 열쇠 인도나 다음 입주 일자가 정해져 있다면 이사 종료 예정 시간과 함께 상담해 주세요.",
        (("services/moving.html#moving-after", "이사 후 남은 짐·이사 폐기물 방문수거"),
         ("estimate.html#booking-options", "이사 날짜에 맞춘 방문 예약"),
         detail("gangnam-nonhyeon-after-move-leftovers", "논현2동 이사 후 석고보드와 봉투 짐 수거")),
    ),
    "column/estate.html": (
        "부모님 집이나 고인의 집을 정리할 때 한 번에 맡길 범위",
        "가족이 가져갈 사진·서류·가구를 먼저 구분한 뒤 나머지 가구·가전·책과 생활짐을 수거할 범위에 넣습니다. 집을 완전히 비울지 일부 방만 정리할지, 보관할 물건을 어느 공간에 남길지 사진으로 합의해 주세요. 짐 수거와 청소·소독·복구는 작업 범위를 구분합니다.",
        (("services/estate.html", "유품정리·부모님 집정리 방문수거"),
         ("local/gyeonggi.html", "경기도 집정리·유품정리 사례"),
         detail("nowon-estate-cleanup", "노원 중계동 실제 정리"),
         detail("bucheon-estate-family-help", "부천 가족이 일부 정리 후 맡긴 유품정리")),
    ),
    "column/construction-waste.html": (
        "인테리어 공사가 끝난 뒤 철거 없이 잔재만 수거하려면",
        "공사를 더 진행하는 것인지, 이미 철거된 판재·폐목재·마대만 수거하는 것인지 구분해 주세요. 마대는 겉모습만으로 내용물이나 무게를 알기 어려우므로 자재 종류와 묶음 수량을 함께 알려 주시면 됩니다. 폐기물 종류에 따른 별도 배출 기준과 수거 가능 여부는 상담 전에 확인합니다.",
        (("services/business.html#interior-leftovers", "인테리어 후 폐기물·공사 잔재 방문수거"),
         ("services/demolition.html", "실내철거와 잔재 수거의 범위"),
         detail("gangnam-office-interior-waste", "강남 사무실 마대·자재 실제 수거")),
    ),
    "services/stair-carry.html": (
        "사다리차도 설치할 수 없는 빌라의 견적은 어떻게 확인하나요?",
        "차량 진입과 사다리차 설치가 어려운 현장은 계단을 통한 반출이 가능한지 확인합니다. 층수 외에 계단 폭, 중간 계단참의 회전 공간, 층마다 놓인 물건과 분해 가능 범위를 함께 알려 주세요. 인원과 소요 시간, 비용은 현장 물량과 조건에 따라 달라집니다.",
        (("price.html#one-ton-cost", "폐기물 수거 1톤 분량과 작업 조건별 비용"),
         ("column/cost-company.html", "실내 분해와 수거 범위 비교"),
         ("estimate.html#booking-options", "계단 수거 방문 예약"),
         detail("mangwon-villa-2nd-3rd-floor-whole-house-clear", "망원동 빌라 계단 수거 실제 기록")),
    ),
    "items/storage-furniture.html": (
        "책이 가득 찬 책장과 책만 버리는 경우를 구분해 주세요",
        "책장은 그대로 사용하고 책만 대량으로 정리할지, 내부 책과 선반을 모두 비우고 책장까지 수거할지 먼저 결정합니다. 책이 많을수록 책장 칸 수뿐 아니라 박스 수량과 이동 동선에 따라 필요한 작업이 달라집니다.",
        (("items/books.html", "책 1,000권 이상·책장 대량 방문수거 비용"),
         insta("ig-books-1500-bookshelves", "실제 책 약 1,500권 정리"),
         detail("books-stacks-empty-bookcase-clear", "여의동 원목 책장과 책 수거")),
    ),
    "areas/seoul.html": (
        "서울 폐기물 방문수거 업체를 알아보고 있다면",
        "서울 아파트·빌라·오피스텔·사무실 등에서 실내 분해가 필요한지, 차량 접근이 가능한지에 따라 수거 방식이 달라집니다. 구별 실제 작업 기록과 견적 범위를 확인한 뒤 필요한 품목과 일정으로 상담해 주세요.",
        (("local/seoul.html", "서울 25개 구 대형폐기물·가구 방문수거"),
         ("local/eunpyeong.html", "은평구 갈현동 매트리스·신사동 안마의자 기록"),
         ("column/cost-company.html", "업체 선택과 비용 비교"),
         ("estimate.html#booking-options", "당일·주말·공휴일·비대면 예약")),
    ),
    "areas/gyeonggi.html": (
        "경기도에서 부모님 집정리와 가구 수거를 맡길 때",
        "지역과 물건 양, 건물 진입 및 반출 조건을 알면 같은 가구를 맡기더라도 필요한 작업을 구분할 수 있습니다. 고양시와 부천시의 공개 작업 기록을 확인하고, 방문할 시·동과 희망 날짜를 알려 주세요.",
        (("local/gyeonggi.html", "경기도 가정집 폐기물·유품정리 방문수거"),
         ("local/goyang.html", "고양시 덕양구·일산 방문수거"),
         ("local/bucheon.html", "부천시 방문수거 및 실제 현장"),
         ("services/estate.html", "부모님 집 가구와 생활짐 정리")),
    ),
    "areas/incheon.html": (
        "인천에서 매트리스나 대형 가전을 집 안에서 수거하려면",
        "인천에서 매트리스 한 장만 버리는 경우와 양문형 냉장고처럼 제품 분해가 필요한 경우를 구분해 문의할 수 있습니다. 부평구 냉장고의 실제 반출 사진을 참고하고 제품·층수·엘리베이터 유무를 보내 주세요.",
        (("local/incheon.html", "인천 가정집 대형폐기물 방문수거 지역"),
         ("items/mattress.html", "매트리스 한 장 수거 비용 기준"),
         detail("building-corridor-side-by-side-fridge-disassembly", "인천 부평구 대형 냉장고 분해 수거")),
    ),
})

# Use the new verified Bucheon field record only when it is present in the
# checked-out field-case source; local/offline snapshots may predate the record.
from field_cases import DETAILS as FIELD_DETAILS
_BUCHEON_5F = "bucheon-villa-5f-no-elevator-whole-house-clear"
if any(d["slug"] == _BUCHEON_5F for d in FIELD_DETAILS):
    _link = detail(_BUCHEON_5F, "부천 5층 빌라: 엘리베이터·사다리차 없이 4명·2시간 30분 수거")
    _p = "services/stair-carry.html"
    _h, _a, _links = BLOCKS[_p]
    BLOCKS[_p] = (_h, _a + " 12월 20일 부천 5층 빌라에서는 엘리베이터와 사다리차 없이 큰 가구를 분해하고 4명이 2시간 30분 동안 수거했습니다. 다른 현장의 예상 시간이나 가격을 의미하지는 않습니다.", (_link,) + _links)
    BLOCKS["local/bucheon.html"] = (
        "부천 5층 빌라 폐기물 수거: 엘리베이터·사다리차 없이 실내에서 분해",
        "2026년 12월 20일 경기도 부천시의 엘리베이터 없는 5층 빌라에서 큰 장롱을 분해하고 가구와 생활짐을 계단으로 수거한 사례입니다. 사다리차 설치가 어려워 작업자 4명이 2시간 30분 동안 작업했습니다. 동네명·실제 결제액은 공개하지 않습니다. 층수, 좁은 계단, 차량 접근 조건을 사진으로 알려 주시면 개별 견적을 안내합니다.",
        (_link, ("services/stair-carry.html", "엘리베이터 없는 빌라·계단 가구 수거"), ("price.html", "물량·층수별 기본 배차비와 견적 기준")),
    )
    for _p in ("local/gyeonggi.html", "areas/gyeonggi.html", "items/wardrobe.html", "services/household.html"):
        if _p in BLOCKS:
            _h, _a, _links = BLOCKS[_p]
            BLOCKS[_p] = (_h, _a, _links + (_link,))


# 고객이 희망하는 방문 시간과 예약 조건을 구체적으로 안내한다.
TITLES.update({
    "estimate.html": "24시간 폐기물 수거 상담·당일·주말·야간 예약·사진 무료견적 | 강산자원",
    "services/office.html": "사무실 폐업·이전 책상·의자 집기 수거·야간 예약 | 강산자원",
    "services/store.html": "식당·카페 폐업 집기 수거·원상복구·영업 종료 후 예약 | 강산자원",
    "services/appliances.html": "서울·경기·인천 폐가전 방문수거·퇴근 후 야간 예약 | 강산자원",
})
DESCRIPTIONS.update({
    "estimate.html": "24시간 상담·수거 100% 예약제, 당일·주말·공휴일·야간·심야·비대면은 일정과 반출 조건에 맞춰 조율.",
    "services/office.html": "사무실 폐업·이전 책상·의자·캐비닛·박스 수거, 업무 종료 후 야간 예약. 건물 출입과 반출 시간 확인.",
    "services/store.html": "식당·카페 폐업 집기 수거와 원상복구. 영업 종료 후 야간·주말 예약, 건물 작업 가능 시간에 맞춰 조율.",
    "services/appliances.html": "냉장고·세탁기·에어컨 등 폐가전 방문수거. 퇴근 후 야간·주말 예약과 제품별 반출 조건 안내.",
})

BLOCKS.update({
    "estimate.html": (
        "24시간 폐기물 수거 상담, 밤 12시 이후에도 예약할 수 있나요?",
        "강산자원은 연중무휴 24시간 상담을 받으며 실제 작업은 100% 예약제로 운영합니다. 퇴근 후 저녁 7시 이후 밤 8시, 9시, 10시, 11시와 밤 12시(자정) 이후 심야·새벽, 오전 7시·8시에도 방문수거를 예약할 수 있습니다. 토요일·일요일·대체공휴일, 크리스마스(성탄절), 설날·추석 연휴에도 가능합니다. 희망 시간과 배차 일정, 건물 출입·반출 조건을 확인해 조율하며 급한 당일 수거도 같은 기준으로 안내합니다.",
        (("estimate.html#booking-options", "예약 가능한 날짜와 작업 시간 안내"), ("cases/detail/paju-unjeong-warehouse-closure-bulk-waste-clear.html", "파주 운정 창고 정리 오전 7시 출동 사례"), ("cases/detail/night-event-wreath-same-day-pickup.html", "성북구 장위동 저녁 9시 화환 수거 사례"), ("faq.html", "야간·주말 수거 자주 묻는 질문")),
    ),
    "faq.html": (
        "주말·공휴일, 늦은 밤이나 새벽에도 폐기물을 버릴 수 있나요?",
        "네. 24시간 상담과 실제 방문수거 예약은 구분됩니다. 연중무휴로 상담할 수 있고, 토요일·일요일·대체공휴일과 크리스마스·설날·추석 연휴, 늦은 밤이나 자정 이후에도 작업 예약을 받습니다. 퇴근 후 집 안의 가구·가전, 이사 전후 남은 짐, 업무 종료 후 사무실 또는 영업 종료 후 식당·카페 집기 정리 일정을 함께 조율합니다. 방문은 배차와 현장 출입·반출 가능 시간에 맞춰 확정합니다.",
        (("estimate.html#booking-options", "24시간 상담·시간대별 방문 예약"), ("services/household.html", "퇴근 후 가구 방문수거"), ("services/office.html", "사무실 업무 종료 후 집기 수거"), ("services/store.html", "식당·카페 영업 종료 후 폐업 정리")),
    ),
    "services/household.html": (
        "퇴근 후 늦은 저녁에 가구를 버려야 한다면",
        "낮에 시간을 내기 어렵다면 집 안의 소파·침대·매트리스·장롱 등 큰 가구를 저녁이나 주말에 방문수거하도록 예약할 수 있습니다. 공동주택의 출입·엘리베이터 사용 가능 시간과 분해·반출 조건을 확인한 뒤 일정을 정합니다.",
        (("estimate.html#booking-options", "야간·주말 방문 예약"), ("services/appliances.html", "폐가전 함께 수거"), ("services/moving.html", "이사 전후 남은 짐 정리")),
    ),
})

# 공통 고객 안내: 기존 예약 FAQ의 질문·개수와 연결을 그대로 두고 답변을 구체화한다.
# 이 확장 데이터는 홈·예약·FAQ의 표시 문답, FAQPage JSON-LD 및 llms 상세 안내에 함께 쓰인다.
# 업체 운영 정보의 예약제 문구는 소개 페이지, LocalBusiness 속성 및 llms.txt의 작업 안내에 공통 적용된다.
import content as _booking_content

_BOOKING_ANSWER_UPDATES = {
    "예약제인가요?": "네. 연중무휴 24시간 상담을 받으며 실제 폐기물 방문수거 작업은 100% 예약제입니다. 물건 사진으로 가견적을 받은 뒤 희망 날짜와 시간을 말씀해 주시면 배차와 현장 반출 조건을 확인해 방문 일정을 정합니다.",
    "토요일·일요일·공휴일, 크리스마스·설날·추석에도 폐기물 수거가 가능한가요?": "네. 토요일·일요일인 주말과 대체공휴일을 포함한 공휴일, 설날·추석·크리스마스(성탄절) 연휴에도 폐기물 방문수거를 예약할 수 있습니다. 날짜와 희망 시간, 수거 물품 사진을 알려주시면 배차 및 건물 출입·반출 가능 시간에 맞춰 조율합니다.",
    "새벽 출동이나 오전 7시·8시, 저녁 7시 이후 야간 수거도 가능한가요?": "네. 오전 7시·8시 이른 아침뿐 아니라 저녁 7시 이후 밤 8시, 9시, 10시, 11시, 밤 12시(자정) 이후 늦은 밤·심야·새벽에도 예약할 수 있습니다. 퇴근 후 집 안의 가구·가전 수거, 이사 전후 남은 짐, 사무실 업무 종료 후와 식당·카페 영업 종료 후 폐업 집기 정리도 상담해 주세요. 실제 방문 시간은 배차와 건물 출입·소음·반출 조건을 확인해 확정합니다.",
    "당일 수거도 가능한가요?": "오늘 급히 버릴 가구·가전이나 폐기물이 있다면 24시간 상담으로 문의해 주세요. 해당 지역의 차량 배차와 건물 출입·반출 가능 시간에 따라 당일 방문을 조율합니다. 기존 예약 일정을 먼저 확인한 뒤 가능한 시간을 안내하고 예약된 시간에 방문합니다.",
    "이삿날 일정에 맞춰 예약할 수 있나요?": "네. 이사 전날이나 이삿날 새벽·오전, 이삿짐센터 작업이 끝난 저녁이나 늦은 밤에도 남은 가구·가전·생활짐 수거를 예약할 수 있습니다. 이사 시작·종료 예정 시간, 입주·퇴거 일정과 엘리베이터 사용 가능 시간을 알려주시면 배차·반출 조건에 맞춰 조율합니다.",
}
_booking_content.BOOKING_FAQS[:] = [
    (question, _BOOKING_ANSWER_UPDATES.get(question, answer))
    for question, answer in _booking_content.BOOKING_FAQS
]
_booking_content.BIZ["work_policy"] = "100% 예약제. 주말과 공휴일(대체공휴일 포함), 설날·추석·크리스마스 연휴에도 방문 예약을 받습니다. 오전 7시·8시나 밤 8시·9시·10시·11시, 밤 12시(자정) 이후 심야·새벽에도 예약할 수 있습니다. 퇴근 후 가구·가전 수거, 이사 전후, 사무실 업무 종료 후나 식당·카페 영업 종료 후 정리와 급한 당일 수거는 배차·출입·반출 조건에 맞춰 조율합니다."

TITLES.update({
    "index.html": "서울·경기·인천 대형폐기물·가구 방문수거, 주말·야간 예약 | 강산자원",
    "faq.html": "폐기물 수거 비용·예약·주말·공휴일·야간 FAQ | 강산자원",
})
DESCRIPTIONS.update({
    "index.html": "서울·경기·인천 대형폐기물·가구 방문수거, 실내철거 30년. 24시간 상담, 실제 작업은 100% 예약제. 주말·공휴일·명절, 새벽·야간·심야도 예약 가능. 집 안에서 분해·수거, 사진 무료견적.",
    "faq.html": "24시간 상담과 100% 예약제, 당일·비대면·주말·공휴일·명절·자정 이후 심야 수거 및 비용 안내.",
})

# 2026-12-27 GA4: 방문이 확인된 품목과 서비스 지역의 무료견적 동선을 보강.
# 이미 있는 검색 답변과 사례 링크는 유지하며, 없는 품목에만 새 답변을 추가한다.
# 통계 수치는 홈페이지에 노출하지 않는다.
_QUOTE_ROUTE = ("estimate.html#step1", "사진 무료견적·준비할 정보")
_QUOTE_BLOCKS = {
    "column/fitness.html": (
        "런닝머신·운동기구, 혼자 옮기기 어렵다면",
        "직접 안전하게 밖으로 옮길 수 있다면 지자체 대형폐기물 배출 절차도 비교해 보세요. 무거운 런닝머신이나 실내자전거를 집 안에서 수거해야 한다면 전체 사진, 접히는 구조인지, 계단·엘리베이터 유무와 동네를 보내 주세요. 분해 필요 여부와 방문 비용을 사진으로 무료 안내합니다.",
        (("items/fitness.html#treadmill", "런닝머신·운동기구 방문수거 비용"), ("price.html", "기본 배차비와 비용 기준")),
    ),
    "items/fitness.html": (
        "런닝머신 한 대부터 운동기구 여러 점까지 견적 받기",
        "가정용 런닝머신, 실내자전거, 벤치 등 수거가 필요한 운동기구의 전체 사진과 수량을 보내 주세요. 접이식·일체형인지, 이동 동선과 층수, 엘리베이터 유무에 따라 분해 및 작업 조건을 확인합니다. 기본 배차비는 10만원부터이며 개별 확정 가격은 아닙니다.",
        (("items/fitness.html#treadmill", "런닝머신 세부 견적 기준"), ("column/fitness.html", "직접 배출과 방문수거 비교"), ("services/stair-carry.html", "계단 수거 안내")),
    ),
    "items/mattress.html": (
        "매트리스 한 장만 수거할 때 사진 견적 받기",
        "싱글·퀸·킹·라지킹 등 크기, 매트리스만인지 프레임까지인지, 수거할 층수와 엘리베이터 유무를 알려 주세요. 집 안에서 꺼내기 어려운 경우에도 상담할 수 있습니다. 기본 배차비는 10만원부터이며 최종 금액은 물건과 현장 조건을 확인해 안내합니다.",
        (("items/mattress.html#mattress-cost", "매트리스 수거 비용 상세"), ("items/bed-mattress.html", "침대 프레임까지 정리"), ("services/small.html", "한 점부터 소량 수거")),
    ),
    "items/office-furniture.html": (
        "책상·의자·캐비닛, 폐업·이전 견적에 필요한 사진",
        "수거할 집기의 전체 모습과 수량, 벽에 고정된 물건인지, 서랍·박스 등 남은 짐의 범위를 알려 주세요. 건물의 층수와 엘리베이터 사용 가능 시간, 업무 종료 뒤 희망 작업 시간을 함께 확인하면 견적 상담이 수월합니다. 집기만 수거할지 별도 철거도 필요한지 나누어 상담합니다.",
        (("items/office-furniture.html#office-clearout", "사무용 가구 견적 기준"), ("services/office.html", "사무실 폐업·이전 수거"), ("guide/business-invoice.html", "세금계산서 발행 상담")),
    ),
    "column/office.html": (
        "사무실 폐업·이전 시 수거할 물건의 범위부터 정하세요",
        "책상·의자·캐비닛과 박스, 가전 등을 남길 물건과 구분하고 전체 사진과 수량을 알려 주세요. 퇴거 또는 업무 종료 일정과 건물 출입·승강기 제한에 따라 방문 예약을 조율합니다. 집기 수거와 시설 철거는 별도 범위로 상담합니다.",
        (("items/office-furniture.html", "사무용 집기 방문수거"), ("services/office.html", "사무실 폐업·이전 예약"), ("price.html", "분량별 비용 기준")),
    ),
    "local/paju.html": (
        "파주 운정·금촌 등 방문수거 견적 문의",
        "동네와 수거할 물건 사진, 수량, 계단·엘리베이터 유무, 희망 날짜를 알려 주세요. 가정집 가구부터 창고·사업장 집기까지 작업 범위와 일정을 상담합니다. 파주 운정 창고 폐업 정리 실제 사례도 확인할 수 있습니다.",
        (detail("paju-unjeong-warehouse-closure-bulk-waste-clear", "파주 운정 창고 폐업 실제 사례"), ("price.html", "분량별 비용 기준")),
    ),
    "local/gimpo.html": (
        "김포에서 큰 가구와 생활짐 방문수거를 예약하려면",
        "수거할 동네와 가구·생활짐 전체 사진, 층수와 엘리베이터 유무를 알려 주세요. 한 점만 맡기거나 이사 전후 여러 품목을 함께 수거할 때도 범위와 상황에 맞춰 무료 견적을 안내합니다.",
        (("items/index.html", "품목별 방문수거 안내"), ("services/moving.html", "이사 전후 정리"), ("price.html", "비용 기준")),
    ),
    "local/seongnam.html": (
        "성남·분당·판교 방문수거 사진 견적",
        "가정집의 큰 가구나 사무실 집기를 수거할 때 동네, 전체 사진, 수량, 층수와 승강기 조건을 알려 주세요. 건물 출입 가능 시간과 희망 날짜를 확인해 방문 일정을 조율합니다.",
        (("services/household.html", "가정집 가구 방문수거"), ("services/office.html", "사무실 집기 수거"), ("price.html", "비용 기준")),
    ),
}
for _path, _block in _QUOTE_BLOCKS.items():
    BLOCKS.setdefault(_path, _block)

# 기존 상단 답변이 있는 페이지에도 무료견적 안내 링크를 제공한다.
# 전화·카카오톡 버튼은 기존 공식 연락처 버튼을 재사용하며 브라우저에서 상단에 표시한다.
_QUOTE_PATHS = (
    "column/fitness.html", "items/fitness.html", "column/mattress-bed.html",
    "items/bed-mattress.html", "items/mattress.html", "column/wardrobe.html",
    "items/wardrobe.html", "column/sofa.html", "items/sofa.html",
    "items/office-furniture.html", "column/office.html", "services/household.html",
    "estimate.html", "local/seoul.html", "local/incheon.html", "local/goyang.html",
    "local/paju.html", "local/gimpo.html", "local/seongnam.html",
)
for _path in _QUOTE_PATHS:
    if _path in BLOCKS:
        _h, _a, _links = BLOCKS[_path]
        if not any(_link == _QUOTE_ROUTE[0] for _link, _label in _links):
            BLOCKS[_path] = (_h, _a, _links + (_QUOTE_ROUTE,))
