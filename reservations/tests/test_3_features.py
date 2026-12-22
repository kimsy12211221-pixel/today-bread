"""문제 3 회귀 테스트 — 고치기 전후 모두 통과해야 하는 픽업 예약 기능."""

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity
from reservations.tests.flow import at, frozen_now, make_pickup_store, reserve, saved_counts
from reservations.models import Reservation

NOW = "2026-12-01 14:00"  # 화요일
DONE = "예약 완료"
MSG_QTY = "한 번에 1~10개까지 예약할 수 있습니다."
MSG_DAYS = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_CLOSED = "선택한 날(월요일)은 본점 휴무일입니다."
MSG_HOURS = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_LEAD = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."
MSG_OVER = "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."


class PickupCase(TestCase):
    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        self.product = make_product("호두 깜빠뉴", make_category("빵", "bread"), slug="walnut-campagne")
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=12)

    def check(self, date, time, quantity, expected, prior=()):
        """빈 예약 상태에서 prior를 넣고 예약해, 화면 문구와 늘어난 저장 건수를 확인한다."""
        # Given: 먼저 있던 예약
        Reservation.objects.all().delete()
        for pickup, count in prior:
            Reservation.objects.create(store=self.store, product=self.product, quantity=count,
                                       pickup_at=at(pickup), created_at=at(NOW))
        before = saved_counts()
        # When: 화면에서 예약한다
        with frozen_now(NOW):
            result = reserve(self.client, self.store, "walnut-campagne", quantity, date, time)
        # Then: 화면 문구와 저장 건수
        added = {key: saved_counts()[key] - before[key] for key in before}
        saved = 1 if expected == DONE else 0
        if expected == DONE:
            self.assertTrue(result["ok"], result["message"])
        else:
            self.assertEqual(result["message"], expected)
        self.assertEqual(added, {"reservations": saved, "notifications": saved})

    def table(self, rows):
        for row in rows:
            with self.subTest(row=row):
                self.check(*row)


class PickupFeatureTests(PickupCase):
    # 기능: 규칙을 모두 지킨 예약은 받고 예약 1건 · 알림 1건 저장 (OK) · F-PICKUP-001 · T-PICKUP-001-FUNC-001
    def test_ok_valid_reservation_is_saved(self):
        self.table([
            ("2026-12-02", "11:00", 2, DONE),
        ])

    # 기능: 영업시간 안, 마감 30분 전까지 (RP2) · F-PICKUP-002 · T-PICKUP-002-FUNC-001
    def test_rp2_opening_hours(self):
        self.table([
            ("2026-12-02", "19:30", 2, DONE),
            ("2026-12-02", "19:31", 2, MSG_HOURS),
            ("2026-12-02", "08:00", 2, DONE),
            ("2026-12-02", "07:59", 2, MSG_HOURS),
        ])

    # 기능: 지금부터 2시간 뒤부터 (RP3) · F-PICKUP-003 · T-PICKUP-003-FUNC-001
    def test_rp3_two_hours_ahead(self):
        self.table([
            ("2026-12-01", "16:00", 2, DONE),
            ("2026-12-01", "15:59", 2, MSG_LEAD),
        ])

    # 기능: 오늘부터 7일 이내 (RP4) · F-PICKUP-004 · T-PICKUP-004-FUNC-001
    def test_rp4_within_seven_days(self):
        self.table([
            ("2026-12-08", "11:00", 2, DONE),
            ("2026-12-09", "11:00", 2, MSG_DAYS),
            ("2026-11-30", "11:00", 2, MSG_DAYS),
        ])

    # 기능: 한 번에 1~10개 (RP5) · F-PICKUP-005 · T-PICKUP-005-FUNC-001
    def test_rp5_quantity_range(self):
        self.table([
            ("2026-12-02", "11:00", 1, DONE),
            ("2026-12-02", "11:00", 10, DONE),
            ("2026-12-02", "11:00", 0, MSG_QTY),
            ("2026-12-02", "11:00", 11, MSG_QTY),
        ])

    # 기능: 같은 시각에 몰린 예약의 하루 한도 (RP6) · F-PICKUP-006 · T-PICKUP-006-FUNC-001
    def test_rp6_same_time_over_limit(self):
        self.table([
            ("2026-12-02", "11:00", 2, DONE, [("2026-12-02 11:00", 10)]),
            ("2026-12-02", "11:00", 3, MSG_OVER, [("2026-12-02 11:00", 10)]),
        ])

    # 기능: 우선순위가 가장 높은 안내 하나만 (PRIO) · F-PICKUP-007 · T-PICKUP-007-FUNC-001
    def test_prio_first_message_only(self):
        self.table([
            ("2026-12-09", "07:59", 11, MSG_QTY),
            ("2026-12-09", "07:59", 2, MSG_DAYS),
            ("2026-12-01", "07:59", 2, MSG_HOURS),
            ("2026-12-01", "15:00", 3, MSG_LEAD, [("2026-12-01 15:00", 10)]),
        ])
