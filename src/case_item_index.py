"""Confirmed collection items for cross-links; never infer district or item from SEO text."""
# Additional or corrected items from the public case's collection scope.
ADD = {
    "books": """jongno-gwanghwamun-office-books-boxes-mixed-waste-pickup yongsan-seobinggo-apartment-emigration-whole-house-clear apartment-move-out-whole-house books-stacks-empty-bookcase-clear office-corridor-books-documents ig-books-1500-bookshelves ig-after-move-sofa-tv-stand-l-desk""",
    "wreath": "night-event-wreath-same-day-pickup eunpyeong-jingwan-flower-wreath",
    "mattress": """eunpyeong-galhyeon-household-mattress-furniture yongsan-seobinggo-apartment-emigration-whole-house-clear house-full-clear-cabinet-bed-hallway apartment-bed-mattress-room-clear bed-mattress-storage-frame house-wardrobe-bed-mattress-cabinet small-room-single-bed apartment-bed-leather-sofa-balcony-boxes apartment-bed-tall-wardrobe-rooms apartment-bed-frame-drawer-rack ig-two-beds-frame-mattress ig-heavy-bed-disassembly ig-officetel-move-out-bed-wardrobe-fridge ig-oneroom-storage-bed-desk ig-moving-cabinet-table-bed-washer-fitness""",
    "storage-furniture": """eunpyeong-galhyeon-household-mattress-furniture mangwon-villa-2nd-3rd-floor-whole-house-clear yongsan-seobinggo-apartment-emigration-whole-house-clear yeongdeungpo-dangsan-wardrobe-shelf dongjak-noryangjin-bookshelf-dining-table villa-parking-fridge-water-purifier-chair house-full-clear-cabinet-bed-hallway office-desk-chair-monitor-clear rooftop-furniture-boards-bulk-clear room-wardrobe-chairs-drawer-clear window-metal-rack-bags-clear kids-room-wardrobe-desk-chair apartment-elevator-hall-clutter house-wardrobe-bed-mattress-cabinet pine-bookshelf-desk-mesh-chair fabric-sofa-bookcase-wardrobe-rooms kids-room-bunk-bed-desks large-apartment-move-out-fridge-washer-racks academy-office-locker-shelf-clear villa-mold-room-bookcase-veranda white-dresser-wardrobe-bed-frame-rooms desk-drawer-bookcase-room oneroom-kitchen-bathroom-living-clear rooftop-furniture-bags-exercise-bike apartment-bed-frame-drawer-rack house-room-big-chair-nightstand studio-gray-sofa-shelves-closet dressroom-system-hanger-wardrobe-frames pine-wardrobe-white-drawers-leather-sofa seocho-move-out-empty-house bucheon-estate-family-help guro-basement-storage-large-items yeouido-restaurant-closure-table-chair-removal ig-aircon-wardrobe-removal ig-after-move-running-machine ig-estate-mother-house-wardrobe-sofa ig-student-desk-bookcase-drawer ig-kitchen-remodel-sink-cabinets ig-nursing-hospital-corridor-apartment ig-after-move-sofa-tv-stand-l-desk ig-officetel-move-out-bed-wardrobe-fridge ig-moving-cabinet-table-bed-washer-fitness ig-yearend-toy-cabinet-microwave-chairs ig-side-by-side-fridge-bookshelf-hallway""",
    "office-furniture": "villa-parking-fridge-water-purifier-chair villa-mold-room-bookcase-veranda desk-drawer-bookcase-room",
    "plants": "apartment-move-out-whole-house villa-mold-room-bookcase-veranda apartment-bed-leather-sofa-balcony-boxes nowon-estate-cleanup",
    "fitness": "mapo-kids-room-wardrobe-sofa",
    "washer": "ig-estate-apartment-appliances ig-moving-cabinet-table-bed-washer-fitness",
    "pallet-wood": "rooftop-furniture-boards-bulk-clear rooftop-furniture-bags-exercise-bike",
}
# Existing tags that do not match the actual collection scope.
REMOVE = {
    "crowded-house-fridge-bathroom-hallway": {"fridge"},  # Only contents of fridge cleared.
    "office-corridor-books-documents": {"office-furniture"},
    "ig-books-1500-bookshelves": {"office-furniture"},  # Books taken, bookshelf not taken.
    "ig-after-move-running-machine": {"wardrobe"},
    "ig-moving-cabinet-table-bed-washer-fitness": {"wardrobe"},
    "rooftop-furniture-boards-bulk-clear": {"office-furniture"},
    "books-stacks-empty-bookcase-clear": {"office-furniture"},
    "mangwon-villa-2nd-3rd-floor-whole-house-clear": {"wardrobe", "office-furniture"},
}
# Standalone verified original photo pairs (IDs), including the existing dedicated item cards.
PHOTO_ITEMS = {
    "wardrobe": "g000 g001 g005 g011 g014 g024 g044 g046 g047 g058 g072 g087",
    "storage-furniture": "g000 g002 g005 g007 g008 g018 g022 g023 g029 g038 g044 g062 g070 g073 g090 g106 g107 g111 g112 g132 g133 b004 b171",
    "bed-mattress": "g004 g028 g041 g071 g098 g102 b114 b197",
    "mattress": "g028 g041 g102 b114",
    "books": "g012 g022",
    "sofa": "g070 g090 b275",
    "fridge": "g020 g021",
    "washer": "g017 g056",
    "fitness": "g015",
    "office-furniture": "g010 g054 g105 g106 g109 g110 g114 g131 g132 b143 b277",
    "partition": "g109",
    "plants": "b359",
    "pallet-wood": "g037 b220",
}
# Exact source tags remain the primary input. Additions are explicitly documented above.
def detail_items(d):
    tags = set(d.get("items", ()))
    tags.update(k for k, names in ADD.items() if d["slug"] in names.split())
    return tags - REMOVE.get(d["slug"], set())

def photo_items(cid):
    return {k for k, ids in PHOTO_ITEMS.items() if cid in ids.split()}

# Reviewed blog record images; exact original filenames and original photo states.
RECORD_ITEMS = {
    '224465362520': ('office-furniture fridge', '224465362520-4.jpg', None, '작업 후'),
    '224465362091': ('fridge', '224465362091-4.jpg', None, '작업 후'),
    '224465361421': ('bed-mattress mattress', '224465361421-2.jpg', '224465361421-3.jpg', '작업 전'),
    '224465361009': ('sofa', '224465361009-3.jpg', None, '작업 후'),
    '224465360510': ('office-furniture fridge', '224465360510-2.jpg', '224465360510-3.jpg', '작업 전'),
    '224465360103': ('fridge', '224465360103-2.jpg', '224465360103-3.jpg', '작업 전'),
    '224465359314': ('washer', '224465359314-2.jpg', '224465359314-3.jpg', '작업 전'),
    '224465358274': ('bed-mattress mattress storage-furniture', '224465358274-2.jpg', '224465358274-7.jpg', '작업 전'),
    '224465357667': ('sofa storage-furniture', '224465357667-2.jpg', '224465357667-3.jpg', '작업 전'),
    '224465355037': ('pallet-wood', '224465355037-2.jpg', '224465355037-3.jpg', '작업 전'),
    '224465354327': ('pallet-wood', '224465354327-2.jpg', '224465354327-3.jpg', '작업 전'),
    '224465353898': ('pallet-wood', '224465353898-2.jpg', '224465353898-3.jpg', '작업 전'),
    '224465352583': ('pallet-wood', '224465352583-4.jpg', '224465352583-3.jpg', '작업 전'),
    '224465352123': ('pallet-wood', '224465352123-2.jpg', '224465352123-3.jpg', '작업 전'),
    '224465350998': ('pallet-wood', '224465350998-2.jpg', '224465350998-3.jpg', '작업 전'),
    '224476846182': ('sofa office-furniture', '224476846182-2.jpg', '224476846182-3.jpg', '작업 전'),
    '224465349181': ('pallet-wood', '224465349181-2.jpg', '224465349181-3.jpg', '작업 전'),
    '224465347361': ('storage-furniture', '224465347361-5.jpg', None, '작업 후'),
    '224476840548': ('storage-furniture', '224476840548-2.jpg', '224476840548-4.jpg', '작업 전'),
    '224476838675': ('storage-furniture', '224476838675-2.jpg', None, '현장 사진'),
    '224465345544': ('storage-furniture', '224465345544-2.jpg', '224465345544-5.jpg', '작업 전'),
    '224476835008': ('wardrobe', '224476835008-2.jpg', '224476835008-5.jpg', '작업 전'),
    '224476829356': ('bed-mattress', '224476829356-2.jpg', '224476829356-6.jpg', '작업 전'),
    '224465340546': ('storage-furniture', '224465340546-2.jpg', '224465340546-3.jpg', '작업 과정'),
    '224465335758': ('wardrobe', '224465335758-2.jpg', '224465335758-5.jpg', '작업 전'),
    '224465335192': ('wardrobe storage-furniture', '224465335192-4.jpg', '224465335192-6.jpg', '작업 과정'),
    '224465333840': ('wardrobe fridge', '224465333840-4.jpg', '224465333840-5.jpg', '작업 전'),
    '224465332412': ('wardrobe fridge', '224465332412-6.jpg', '224465332412-7.jpg', '작업 전'),
    '224465325346': ('wardrobe storage-furniture bed-mattress', '224465325346-3.jpg', '224465325346-5.jpg', '작업 전'),
    '224465306083': ('sofa', '224465306083-2.jpg', '224465306083-3.jpg', '작업 전'),
}
# Only independently documented real location, not region keyword in SEO title.
RECORD_REGION = {'224476829356': 'gangnam'}
