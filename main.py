"""삼성전자 일봉에서 이동평균선 교차를 확인하고 디스코드로 알린다."""

import os
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests
import yfinance as yf
from ta.trend import SMAIndicator

SYMBOL = "005930.KS"
KST = timezone(timedelta(hours=9))


def build_alert(bars: pd.DataFrame) -> str | None:
    # 전일과 당일의 60일선을 모두 계산하려면 최소 61거래일이 필요하다.
    if len(bars) < 61 or bars[["High", "Low", "Close"]].tail(61).isna().any().any():
        raise ValueError("최근 61거래일의 일봉 데이터가 부족하거나 누락되었습니다.")

    close = bars["Close"]
    ma20 = SMAIndicator(close, window=20).sma_indicator()
    ma60 = SMAIndicator(close, window=60).sma_indicator()
    kijun = (bars["High"].tail(26).max() + bars["Low"].tail(26).min()) / 2
    gap = ma20 - ma60
    price = close.iloc[-1]

    if gap.iloc[-2] <= 0 < gap.iloc[-1] and price > kijun:
        signal = "매수 신호 · 골든크로스 및 기준선 상회"
    elif gap.iloc[-2] >= 0 > gap.iloc[-1]:
        signal = "매도 신호 · 데드크로스"
    else:
        return None

    return (
        f"삼성전자 (005930) | {signal}\n"
        f"{bars.index[-1]:%Y-%m-%d} 종가 {price:,.0f}원\n"
        f"20일선 {ma20.iloc[-1]:,.2f}원 / 60일선 {ma60.iloc[-1]:,.2f}원\n"
        f"일목 기준선 {kijun:,.2f}원"
    )


def send_discord(message: str) -> None:
    url = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if not url:
        raise RuntimeError("DISCORD_WEBHOOK_URL을 설정하세요.")
    try:
        response = requests.post(
            url,
            params={"wait": "true"},
            json={"content": message, "allowed_mentions": {"parse": []}},
            timeout=20,
            allow_redirects=False,
        )
        if response.status_code != 200 or not response.json().get("id"):
            raise RuntimeError(f"디스코드 전송 확인 실패 (HTTP {response.status_code})")
    except requests.RequestException:
        # 예외에 포함된 웹훅 URL을 로그에 남기지 않는다.
        raise RuntimeError("디스코드 전송 실패. 연결과 웹훅 설정을 확인하세요.") from None


def main() -> None:
    now = datetime.now(KST)
    if now.weekday() >= 5 or (now.hour, now.minute) < (15, 30):
        print("주말 또는 정규장 마감 전입니다.")
        return

    bars = yf.Ticker(SYMBOL).history(period="1y", interval="1d", auto_adjust=False)
    if bars.empty:
        raise RuntimeError("삼성전자 일봉을 불러오지 못했습니다.")
    bars = bars.sort_index()
    if bars.index[-1].date() != now.date():
        print(f"오늘 일봉이 없습니다. 마지막 거래일 {bars.index[-1]:%Y-%m-%d}")
        return

    message = build_alert(bars)
    if message:
        send_discord(message)
        print("디스코드 전송 완료")
    else:
        print("오늘 매수·매도 신호가 없습니다.")


if __name__ == "__main__":
    main()
  
