"""문제 1 회귀 테스트: 상품 목록에서 고친 뒤에도 그대로여야 하는 기능. 기대값은 docs/rules-1.md로 계산한다."""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows


class ProductListFeatureTest(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)
        self.main = make_store("본점")
        self.gangnam = make_store("강남점")
        self.closed = make_store("수원점", is_open=False)

    def rows(self, url="/products/"):
        return read_rows(self.client.get(url).content)

    def cell(self, column, name):
        return by_name(self.rows())[name][column]

    def detail_rating(self, product):
        html = self.client.get(f"/products/{product.slug}/").content.decode("utf-8")
        found = re.search(r"<h2>리뷰\s*<span[^>]*>(.*?)</span>", html, re.S)
        return " ".join(found.group(1).split())

    # 판매 중인 상품만 목록에 보인다
    def test_r1_only_active_products(self):
        for name in ["가 롤", "나 롤", "다 롤"]:
            make_product(name, self.cake)
        make_product("중지 롤", self.cake, is_active=False)
        for url in ["/products/", "/products/?category=cake"]:
            with self.subTest(url=url):
                self.assertEqual(names(self.rows(url)), ["가 롤", "나 롤", "다 롤"])

    # 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_category_order_then_name(self):
        bread = make_category("식빵", "bread", display_order=2)
        make_product("우유 식빵", bread)
        make_product("호두 롤", self.cake)
        make_product("녹차 롤", self.cake)
        rows = self.rows()
        self.assertEqual(names(rows), ["녹차 롤", "호두 롤", "우유 식빵"])
        self.assertEqual([row["category"] for row in rows], ["케이크", "케이크", "식빵"])

    # 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_three_ingredients_without_suffix(self):
        make_product("롤", self.cake, ingredients=["호두", "버터", "밀가루"])
        self.assertEqual(self.cell("ingredients", "롤"), "밀가루, 버터, 호두")

    # 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_four_and_five_ingredients(self):
        make_product("네 롤", self.cake, ingredients=["호두", "버터", "밀가루", "달걀"])
        make_product("다섯 롤", self.cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        self.assertEqual(self.cell("ingredients", "네 롤"), "달걀, 밀가루, 버터 외 1개")
        self.assertEqual(self.cell("ingredients", "다섯 롤"), "달걀, 밀가루, 버터 외 2개")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_open_store_stock_only(self):
        make_product("합산", self.cake, stocks=[(self.main, 3), (self.gangnam, 4), (self.closed, 10)])
        make_product("휴업만", self.cake, stocks=[(self.closed, 5)])
        self.assertEqual(self.cell("stock", "합산"), "7개")
        self.assertEqual(self.cell("stock", "휴업만"), "품절")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_zero_and_one(self):
        make_product("영", self.cake, stocks=[(self.main, 0)])
        make_product("일", self.cake, stocks=[(self.main, 1)])
        make_product("없음", self.cake)
        self.assertEqual(self.cell("stock", "영"), "품절")
        self.assertEqual(self.cell("stock", "일"), "1개")
        self.assertEqual(self.cell("stock", "없음"), "품절")

    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_stock_not_multiplied_by_reviews(self):
        make_product("호두 롤", self.cake, stocks=[(self.main, 3), (self.gangnam, 4)], reviews=[4, 4, 5, 4, (1, True)])
        self.assertEqual(self.cell("stock", "호두 롤"), "7개")
        self.assertEqual(self.cell("rating", "호두 롤"), "4.3 (4)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_average_rounds_half_up(self):
        make_product("롤", self.cake, reviews=[4, 4, 5, 4, (1, True)])
        make_product("하나", self.cake, reviews=[5])
        self.assertEqual(self.cell("rating", "롤"), "4.3 (4)")
        self.assertEqual(self.cell("rating", "하나"), "5.0 (1)")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_no_visible_review(self):
        make_product("없음", self.cake)
        make_product("숨김만", self.cake, reviews=[(3, True)])
        self.assertEqual(self.cell("rating", "없음"), "리뷰 없음")
        self.assertEqual(self.cell("rating", "숨김만"), "리뷰 없음")

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_detail_page_rating(self):
        product = make_product("롤", self.cake, reviews=[4, 4, 5, 4, (1, True)])
        empty = make_product("빈 롤", self.cake)
        self.assertEqual(self.detail_rating(product), "4.3 (4)")
        self.assertEqual(self.detail_rating(empty), "리뷰 없음")

    # 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        make_product("롤", self.cake, slug="cake-001")
        self.assertEqual(self.cell("href", "롤"), "/products/cake-001/")
        self.assertContains(self.client.get("/products/cake-001/"), "롤")

    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_changes_show_on_next_request(self):
        product = make_product("롤", self.cake, stocks=[(self.main, 3), (self.gangnam, 4)], reviews=[5])
        self.assertEqual(self.cell("stock", "롤"), "7개")
        self.assertEqual(self.cell("rating", "롤"), "5.0 (1)")
        Stock.objects.filter(product=product, store=self.main).update(quantity=8)
        Review.objects.create(product=product, rating=3)
        self.assertEqual(self.cell("stock", "롤"), "12개")
        self.assertEqual(self.cell("rating", "롤"), "4.0 (2)")
