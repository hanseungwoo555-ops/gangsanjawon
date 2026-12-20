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
    "price.html": "기본 배차비 10만원부터, 1톤 트럭 한 대 분량 30~40만원 정도. 안마의자 별도 시작가와 실제 사례.",
    "estimate.html": "당일 수거는 일정 확인, 주말·공휴일 예약과 비대면 수거 사전 협의. 24시간 상담, 사진 무료견적.",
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
