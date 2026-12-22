# 기능–코드–테스트 매핑

파일을 고치면 코드 칸에서 찾아 그 기능의 테스트를 먼저 돌린다. 「공용」이거나 여기 없으면 전부 돌리고, 끝에는 `check.py all`을 돌린다.

| 기능 ID | 기능 | 코드(파일:함수) | 테스트 | 번호 |
|---|---|---|---|---|
| F-CATALOG-001 | 판매 중인 상품만 목록에 보인다 | catalog/views.py:product_list | test_r1_* | 문제 1 R1 |
| F-CATALOG-002 | 종류 순서, 이름 가나다순 | catalog/views.py:product_list | test_r2_* | 문제 1 R2 |
| F-CATALOG-003 | 주요 재료 3개까지 | catalog/models.py:Product.ingredient_names | test_r3_* | 문제 1 R3 |
| F-CATALOG-004 | 영업 매장 재고 합계 | catalog/models.py:Product.stock_total, ProductQuerySet | test_r4_* | 문제 1 R4 |
| F-CATALOG-005 | 별점(목록 · 상세) | catalog/models.py:Product.rating_summary, catalog/shop_views.py:product_detail | test_r5_* | 문제 1 R5 |
| F-CATALOG-006 | 상품명 링크 | templates/catalog/product_list.html | test_r6_* | 문제 1 R6 |
| F-CATALOG-007 | 바꾼 재고 · 리뷰 즉시 반영 | catalog/models.py:ProductQuerySet | test_r7_* | 문제 1 R7 |
| F-CATALOG-008 | 쿼리 수가 상품 수와 무관 | catalog/views.py:product_list | test_g1_query_count_* | 문제 1 G1 |
| F-PRICING-001 | 일반 등급은 정가 | catalog/templatetags/member.py, catalog/shop_views.py | test_p1_* | 문제 2 P1 |
| F-PRICING-002 | 골드 회원가(10원 미만 버림) | catalog/templatetags/member.py:member_price | test_p2_* | 문제 2 P2 |
| F-PRICING-003 | 줄 금액 · 합계 | catalog/shop_views.py:cart_view, order_create | test_p3_* | 문제 2 P3 |
| F-PRICING-004 | 헤더 배너 할인율 = 실제 할인율 | templates/partials/header_extra.html(공용), catalog/context_processors.py(공용) | test_p4_* | 문제 2 P4 |
| F-PRICING-005 | 장바구니 단가 = 상세 회원가 | catalog/shop_views.py:cart_view | test_c1_* | 문제 2 C1 |
| F-PRICING-006 | 설정만 바꾸면 다섯 화면이 따라간다 | catalog/templatetags/member.py, shop_views.py, header_extra.html(공용) | test_g1_all_screens_* | 문제 2 G1 |
| F-PRICING-007 | 할인율은 설정 한 곳에서만 | catalog/templatetags/member.py | test_g2_* | 문제 2 G2 |
| F-PICKUP-001 | 규칙을 지킨 예약 접수 · 저장 | reservations/views.py:reservation_new | test_ok_* | 문제 3 OK |
| F-PICKUP-002 | 영업시간, 마감 30분 전까지 | reservations/views.py:reservation_new | test_rp2_* | 문제 3 RP2 |
| F-PICKUP-003 | 2시간 뒤부터 | reservations/views.py:reservation_new | test_rp3_* | 문제 3 RP3 |
| F-PICKUP-004 | 7일 이내 | reservations/views.py:reservation_new | test_rp4_* | 문제 3 RP4 |
| F-PICKUP-005 | 한 번에 1~10개 | reservations/views.py:reservation_new | test_rp5_* | 문제 3 RP5 |
| F-PICKUP-006 | 같은 시각 예약의 하루 한도 | reservations/views.py:reservation_new | test_rp6_* | 문제 3 RP6 |
| F-PICKUP-007 | 안내 우선순위 | reservations/views.py:reservation_new | test_prio_* | 문제 3 PRIO |
| F-PICKUP-008 | 휴무 요일 판단 | reservations/views.py:reservation_new | test_c1_* | 문제 3 C1 |
| F-PICKUP-009 | 하루 한도는 그날 합계 | reservations/views.py:reservation_new | test_c2_* | 문제 3 C2 |
