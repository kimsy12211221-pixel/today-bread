"""문제 3 재현 테스트 — 고치기 전에는 실패, 고친 뒤 통과."""

from reservations.tests.test_3_features import DONE, MSG_CLOSED, MSG_OVER, PickupCase


class PickupProblemTests(PickupCase):
    # 기능: 휴무 요일에는 거절, 휴무가 아닌 요일에는 받는다 (C1) · F-PICKUP-008 · T-PICKUP-008-REG-001
    def test_c1_closed_weekday(self):
        self.table([
            ("2026-12-07", "11:00", 2, MSG_CLOSED),
            ("2026-12-07", "07:59", 2, MSG_CLOSED),
            ("2026-12-06", "11:00", 2, DONE),
        ])

    # 기능: 하루 한도는 시각이 달라도 그날 합계 (C2) · F-PICKUP-009 · T-PICKUP-009-REG-001
    def test_c2_limit_counts_whole_day(self):
        self.table([
            ("2026-12-02", "12:00", 3, MSG_OVER, [("2026-12-02 11:00", 10)]),
            ("2026-12-02", "12:00", 2, DONE, [("2026-12-02 11:00", 10)]),
            ("2026-12-02", "12:00", 10, DONE, [("2026-12-03 11:00", 10)]),
        ])
