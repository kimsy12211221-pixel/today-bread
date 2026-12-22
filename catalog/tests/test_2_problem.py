"""문제 2 재현 테스트: 고치기 전에는 실패가 정상이다."""

from django.test import TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import describe_follow, follow_report, source_report


class MemberPriceProblemTest(TestCase):
    def setUp(self):
        make_product("호두 깜빠뉴", make_category("식빵", "bread"), price=4350, slug="walnut")

    # 장바구니 단가도 상세 화면의 회원가와 같다
    def test_c1_cart_matches_detail(self):
        seen = screen_prices(self.client, "walnut", quantity=2, tier="gold")
        self.assertEqual(
            (seen["cart_unit"], seen["detail"], seen["cart_total"], seen["order_total"]),
            ("3,910원", "3,910원", "7,820원", "7,820원"),
        )

    # 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다
    def test_g1_all_screens_follow_setting(self):
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):
            report = follow_report(screen_prices(self.client, "walnut", quantity=2, tier="gold"))
        self.assertTrue(all(ok for ok, _ in report.values()), describe_follow(report))

    # 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다
    def test_g2_single_source(self):
        found = source_report()
        message = f"설정 참조 {len(found['setting_reads'])}곳, 하드코딩 {len(found['literals'])}곳"
        self.assertEqual((len(found["setting_reads"]), len(found["literals"])), (1, 0), message)
