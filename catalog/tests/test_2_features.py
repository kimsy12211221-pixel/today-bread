"""문제 2 회귀 테스트: 회원가에서 고친 뒤에도 그대로여야 하는 기능. 기대값은 docs/rules-2.md로 계산한다."""

import re

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices, set_tier

AMOUNT_KEYS = ["list", "detail", "cart_unit", "order_unit"]


class MemberPriceFeatureTest(TestCase):
    def setUp(self):
        bread = make_category("식빵", "bread")
        make_product("호두 깜빠뉴", bread, price=4350, slug="walnut")
        make_product("버터 식빵", bread, price=5000, slug="butter")
        make_product("우유 식빵", bread, price=2995, slug="milk")

    def order(self, tier, items):
        set_tier(self.client, tier)
        for slug, quantity in items:
            self.client.post(f"/cart/add/{slug}/", {"quantity": quantity})
        page = self.client.post("/order/", follow=True).content.decode("utf-8")
        lines = re.findall(r'data-col="line_total" class="num">([^<]+)<', page)
        total = re.search(r'id="order-total">([^<]+)<', page).group(1)
        return lines, total

    # 일반 등급에는 모든 화면에서 정가가 보인다
    def test_p1_basic_sees_list_price(self):
        for slug, quantity, price, line in [("walnut", 2, "4,350원", "8,700원"), ("milk", 3, "2,995원", "8,985원")]:
            with self.subTest(slug=slug):
                seen = screen_prices(self.client, slug, quantity, tier="basic")
                self.assertEqual([seen[key] for key in AMOUNT_KEYS], [price] * 4)
                self.assertEqual((seen["cart_line"], seen["cart_total"], seen["order_total"]), (line,) * 3)
                self.assertEqual(seen["banner"], "")

    # 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다
    def test_p2_gold_price_floors_to_10won(self):
        seen = screen_prices(self.client, "walnut", tier="gold")
        self.assertEqual([seen[key] for key in ["list", "detail", "order_unit"]], ["3,910원"] * 3)

    # 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다
    def test_p2_gold_price_without_remainder(self):
        seen = screen_prices(self.client, "butter", tier="gold")
        self.assertEqual([seen[key] for key in AMOUNT_KEYS], ["4,500원"] * 4)

    # 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다
    def test_p3_line_and_total(self):
        lines, total = self.order("gold", [("walnut", 2), ("butter", 1)])
        self.assertEqual(lines, ["7,820원", "4,500원"])
        self.assertEqual(total, "12,320원")

    # 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다
    def test_p3_cart_line_and_total(self):
        set_tier(self.client, "gold")
        self.client.post("/cart/add/butter/", {"quantity": 3})
        self.client.post("/cart/add/butter/", {"quantity": 1})
        cart = self.client.get("/cart/").content.decode("utf-8")
        self.assertIn('data-col="line_total" class="num">18,000원', cart)
        self.assertIn('id="cart-total">18,000원', cart)

    # 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다
    def test_p4_banner_shows_applied_rate(self):
        set_tier(self.client, "gold")
        for url in ["/", "/products/", "/products/walnut/", "/cart/", "/reservations/new/"]:
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), "골드 회원 10% 할인")
