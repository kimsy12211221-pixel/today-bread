# 원인 분석 1 — 상품 목록이 점점 느려진다

## 흐름: 요청 주소 → 뷰 → 템플릿 → 모델
1. `/products/` → `catalog/urls.py:9` → `catalog/views.py:27` `product_list`
2. `product_list`는 상품을 `filter(is_active=True).order_by(...)`로만 읽는다(`catalog/views.py:29`). 관련 데이터를 미리 읽지 않는다.
3. 템플릿은 행마다 `product.category.name`(20줄), `product.ingredient_names`(23줄), `product.stock_total`(24줄), `product.rating_summary`(27줄에서 2번)를 부른다(`templates/catalog/product_list.html`).
4. 세 속성은 부를 때마다 쿼리를 보낸다(`catalog/models.py:54` · `62` · `68`).

## 원인 후보를 잰 숫자로 거르기
| 후보 | 예상 쿼리 수(20 · 120 · 600줄) | 측정(103 · 603 · 3,002) | 판정 |
|---|---|---|---|
| 상품마다 종류 1 + 재료 1 + 재고 1 + 별점 2 = 5, 고정 3(전체는 2) | 103 · 603 · 3,002 | 같다 | **원인** |
| 별점을 한 번만 부른다고 본 경우(상품당 4) | 83 · 483 · 2,402 | 다르다 | 아님 |
| 종류 필터의 상품 수 세기(`category_nav`) | 쿼리 1번으로 고정 | 비례하지 않는다 | 아님 |

고정 쿼리: 종류 조회 1(종류를 골랐을 때만) · 상품 목록 1 · 종류 필터 1.

## 고칠 방법 두 가지
| | A. DB에서 한 번에 계산 | B. 관련 행을 모두 미리 읽고 Python에서 계산 |
|---|---|---|
| 방법 | `select_related("category")` + 재료 `prefetch_related` + 재고 합 · 별점 합 · 리뷰 수는 서브쿼리 | 재료 · 재고(매장 포함) · 리뷰를 모두 `prefetch_related` |
| 예상 쿼리 수 | 케이크 4 · 전체 3 | 케이크 6 · 전체 5 안팎 |
| 읽는 행 | 상품 + 재료 | 상품 + 재료 + 재고 전부 + 리뷰 전부 |
| 바꾸는 파일 | `catalog/views.py` · `catalog/models.py` | `catalog/views.py` · `catalog/models.py` |
| 주의 | 재고와 리뷰를 한 JOIN으로 묶으면 합계가 부풀려진다 → 서브쿼리로 따로 | 리뷰가 늘면 읽는 양이 같이 는다 |

**추천: A.** 파일 수는 같고, 읽는 행이 적어 리뷰가 늘어도 덜 느려진다. 별점을 두 번 불러도 쿼리가 없어 템플릿은 고치지 않는다.

## 범위
- 수정 파일: `catalog/views.py` · `catalog/models.py`
- 건드리지 않을 파일: `templates/catalog/product_list.html`, `templates/catalog/product_detail.html`, `catalog/shop_views.py`, `catalog/templatetags/`, seed, 마이그레이션
- 함께 영향받는 화면: 상품 상세 `/products/<slug>/`의 별점(`templates/catalog/product_detail.html:21`이 `rating_summary`를 쓴다)

## 영향을 받는 기능
- 목록에 나오는 상품(판매 중만)과 정렬 순서
- 목록의 종류 칸, 주요 재료 칸, 재고 칸, 평균 별점 칸, 상품명 링크
- 재고 · 리뷰를 바꾼 뒤의 즉시 반영
- 상품 상세의 별점
