# 원인 분석 3 — 받으면 안 되는 픽업 예약이 들어온다

예약을 받을지는 `reservations/views.py:reservation_new` 한 함수가 판단한다. 원인은 두 가지이고 서로 다르다.

| 원인 | 코드 | 설명되는 결과 |
|---|---|---|
| 요일 번호가 하루 어긋남 | `int(pickup_date.strftime("%w")) == setting.closed_weekday` — `%w`는 0=일요일, 설정은 0=월요일 | 월요일 접수, 일요일 거절 |
| 한도를 같은 시각만 합산 | `Reservation.objects.filter(..., pickup_at=pickup_at)` | 11:00에 10개가 있어도 12:00에 3개 접수 |

## 고칠 방법
- 요일: `pickup_date.weekday()`(0=월요일)를 쓴다.
- 한도: `pickup_at__date=pickup_date`로 그날 합계를 낸다(`TIME_ZONE = "Asia/Seoul"`이라 서울 날짜 기준).

수정 파일: `reservations/views.py` 1개.

## 영향
예약 접수와 거절 안내. 예약 완료 화면과 「예약 현황」 표(`reservations/status.py`)는 판단에 관여하지 않는다.

## 참고(이번에 고치지 않음)
동시에 들어온 두 예약은 합계를 같이 읽어 한도를 넘길 수 있다.
