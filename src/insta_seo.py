# -*- coding: utf-8 -*-
"""인스타그램 현장 기록 페이지의 검색 키워드 (2026-12-18 네이버 자동완성에서 실제로 나오는 검색어로 고름).

- 첫 번째 키워드는 검색 결과 제목 맨 앞에 들어간다. 나머지는 설명·첫 문단·구조화 데이터에 쓴다.
- '무료', '매입', 가격처럼 강산자원이 확인하지 않은 조건이 붙은 검색어는 쓰지 않는다.
"""

KW = {
    "ig-estate-apartment-appliances": ["유품정리업체", "냉장고 수거", "에어컨 철거"],
    "ig-aircon-wardrobe-removal": ["벽걸이 에어컨 철거", "장롱 버리기", "에어컨 철거 업체"],
    "ig-after-move-running-machine": ["런닝머신 버리기", "이사 폐기물 수거", "집정리업체"],
    "ig-estate-mother-house-wardrobe-sofa": ["유품정리업체", "장롱 버리기", "소파 버리기"],
    "ig-massage-chair-living-room": ["안마의자 버리기", "안마의자 폐기 업체", "안마의자 버리기 아파트"],
    "ig-books-1500-bookshelves": ["책 버리기", "책 버리기 아파트", "집정리업체"],
    "ig-student-desk-bookcase-drawer": ["책상 버리기", "가구 버리기", "큰 가구 버리기"],
    "ig-two-beds-frame-mattress": ["침대 버리기", "매트리스 버리기", "침대 수거 업체"],
    "ig-no-elevator-stairs-recliner": ["소파 버리기", "대형가구 수거", "이사 폐기물 수거"],
    "ig-move-household-junk": ["이사 폐기물 수거", "이사 쓰레기 버리기", "가구 수거 업체"],
    "ig-wardrobe-builtin-closet": ["장롱 수거", "붙박이장 철거", "장롱수거업체"],
    "ig-kitchen-remodel-sink-cabinets": ["싱크대 철거", "싱크대 철거 업체", "인테리어철거"],
    "ig-kindergarten-rooftop-playground": ["철거업체", "옥상 놀이기구 철거", "폐기물 수거"],
    "ig-office-desks-chairs-evening": ["사무실 책상 버리기", "책상 버리기", "사무실 의자 버리기"],
    "ig-estate-father-30-year-wardrobe": ["유품정리업체", "장롱 버리기", "고인 집정리"],
    "ig-furniture-bed-wardrobe-sofa-booking": ["가구 버리기", "대형가구 수거", "침대 버리기"],
    "ig-heavy-bed-disassembly": ["침대 버리기", "침대 수거 업체", "가구 방문수거"],
    "ig-old-wardrobe-before-new": ["장롱 버리기", "장롱수거업체", "가구 방문수거"],
    "ig-large-bed-while-at-work": ["침대 버리기 업체", "침대 수거", "가구 방문수거"],
    "ig-furniture-appliances-one-hour": ["가구 수거 업체", "대형가전 수거", "가구 버리기"],
    "ig-estate-parents-furniture": ["유품정리업체", "고인 집정리", "폐가구 방문수거"],
    "ig-nursing-hospital-corridor-apartment": ["집정리업체", "장롱 버리기", "폐가구 방문수거"],
    "ig-after-move-sofa-tv-stand-l-desk": ["이사 폐기물 수거", "소파 버리기", "책상 버리기"],
    "ig-metal-bunk-bed-storage-veranda": ["벙커침대 버리기", "철제벙커침대", "침대 버리기"],
    "ig-officetel-move-out-bed-wardrobe-fridge": ["이사 폐기물 수거", "냉장고 버리기", "장롱 버리기"],
    "ig-oneroom-storage-bed-desk": ["침대 버리기", "매트리스 버리기", "책상 버리기"],
    "ig-parents-30-year-wardrobe-sofa": ["장롱 버리기", "소파 버리기", "집정리업체"],
    "ig-motion-bed-electric": ["모션베드 버리기", "침대 버리기", "침대 수거 업체"],
    "ig-moving-cabinet-table-bed-washer-fitness": ["이사 폐기물 수거", "런닝머신 버리기", "가구 버리기"],
    "ig-builtin-closet-demolition": ["붙박이장 철거", "붙박이장 철거 업체", "붙박이장 철거 방법"],
    "ig-yearend-toy-cabinet-microwave-chairs": ["가구 버리기", "폐가구 방문수거", "의자 버리기"],
    "ig-fridge-not-fit-elevator": ["냉장고 버리기", "냉장고 수거 업체", "냉장고 버리기 방법"],
    "ig-remodeling-wardrobe-aircon-outdoor-unit": ["에어컨 실외기 철거", "장롱 버리기", "에어컨 철거 업체"],
    "ig-side-by-side-fridge-bookshelf-hallway": ["양문형냉장고 버리기", "냉장고 수거", "생활폐기물 수거"],
    "ig-stair-landing-boxes": ["박스버리기", "이사 폐기물 수거", "생활폐기물 수거"],
}

# 검색 결과 제목이 길어 잘릴 때 쓸 짧은 이름 (게시물 내용 그대로 줄인 것)
SHORT = {
    "ig-side-by-side-fridge-bookshelf-hallway": "양문형 냉장고·책장·잡동사니 수거",
    "ig-remodeling-wardrobe-aircon-outdoor-unit": "리모델링 전 장롱·에어컨 정리",
}
