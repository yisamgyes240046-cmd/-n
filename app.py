import streamlit as st
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional

try:
    import requests
except Exception:
    requests = None


# =========================
# 기본 설정
# =========================
TITLE = "오르락 내리락"
INITIAL_KRW = 1_000_000
GOAL_KRW = 1_000_000_000
MAX_DAYS = 252

TRADE_FEE = 0.01
FX_FEE = 0.01

KRW_UNIT = 1
USD_UNIT = 0.01

STOCK_MIN_PCT = 0.001
STOCK_MAX_PCT = 0.90

# 코인: +10,000%(100배)까지 가능, 하락은 -99%까지(가격 음수 방지)
COIN_UP_MAX = 100.0
COIN_DOWN_MAX = 0.99
COIN_MIN_PCT = 0.001
COIN_DELIST_PRICE = 100.0


# =========================
# 스토리
# =========================
STORY_TITLE = "독붕 사건: 10억을 모아 해독제를 사라!"
STORY = (
    "나는 평범한 고등학생이다.\n"
    "어느 날 밤 11시 42분, 집에 가는 길에 붕어빵 냄새에 이끌려 붕어빵을 샀다.\n"
    "팥붕 2개, 슈붕 3개, 그리고 이상하게 생긴 독붕 1개.\n\n"
    "팥붕과 슈붕을 먹고, 독붕을 먹는 순간…!\n"
    "갑자기 박사가 튀어나와 말했다.\n"
    "“그 독붕에는 치명적인 약물이 들어있다! 해독제를 먹지 않으면 1년 후 죽는다!”\n\n"
    "다행히 박사는 해독제를 팔겠다고 했다.\n"
    "가격은 무려 10억 원.\n"
    "하지만 내 돈은 100만 원뿐…\n\n"
    "그래! 투자로 불려서 10억을 모으자.\n"
    "1년에 주식 시장이 열리는 기간인 252일 안에 10억을 모으면 해독제를 살 수 있다!\n"
)

ENDING_TEXT = (
    "해독제를 구매하자 박사는 편지를 한 장 주고는 어디론가 가버렸다.\n"
    "편지에는 이렇게 적혀 있었다.\n\n"
    "“사실 독 같은건 없다네.\n"
    "자네에게 삶의 소중함을 알려주고 싶었네 허허”\n\n"
    "....... 아."
)


# =========================
# 멘트(다양하게)
# =========================
HELLO_LINES = [
    "안녕! {name}님, 오늘도 오르락내리락 시장에 오신 걸 환영해요.",
    "{name}님 등장! 오늘도 성공적인 거래 기원합니다.",
    "반가워요 {name}님! 오늘은 어떤 종목이 날아오를까요?",
    "{name}님, 시장이 기다리고 있었어요. 오늘도 파이팅!",
    "어서 와요 {name}님. 오늘은 ‘독붕값’ 10억에 한 발 더 다가가봅시다!",
]
STATUS_LINES = [
    "{name}님의 현재 자산 현황이에요.",
    "{name}님! 지금 보유 현금과 자산을 정리해드릴게요.",
    "{name}님 포트폴리오 점검 시간!",
]
TRADE_LINES = [
    "주문 접수! 과연 승리의 한 수일까요?",
    "좋아요! 거래가 들어갔습니다.",
    "거래 완료! 시장이 반응할 시간이에요.",
    "오케이! 손이 빨랐는데요?",
]
BLOCK_UPDATE_LINES = [
    "하루를 넘기려면 최소 1번은 매수/매도를 해야 해요!",
    "오늘은 아직 거래가 없네요. 한 번은 거래하고 갱신해봐요!",
    "갱신하려면 거래가 필요해요. 시장은 공짜로 움직이지 않습니다!",
]
TIMEOUT_LINES = [
    "252일이 지났습니다… 해독제를 못 샀어요. (시간 초과)",
    "기한 만료… 더 기회는 없었습니다. (시간 초과)",
]
BANKRUPT_LINES = [
    "파산! 이제 더는 굴릴 돈이 없어요…",
    "게임오버! 자산이 0원 이하가 되었습니다.",
]


# =========================
# 데이터 구조
# =========================
@dataclass
class Stock:
    name: str
    country: str   # "KR" or "US"
    sector: str
    currency: str  # "KRW" or "USD"
    price: float
    base_price: float


@dataclass
class Coin:
    name: str
    price: float
    base_price: float
    pending_reset: bool = False


# =========================
# 유틸
# =========================
def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def round_to_unit(v: float, unit: float) -> float:
    return round(v / unit) * unit


def rand_line(lines: List[str], **kwargs) -> str:
    return random.choice(lines).format(**kwargs)


def make_stocks() -> List[Stock]:
    kr = [
        Stock("찐빵테크", "KR", "테크", "KRW", 52000, 52000),
        Stock("타코야끼중공업", "KR", "건설", "KRW", 28000, 28000),
        Stock("김치바이오", "KR", "바이오", "KRW", 41000, 41000),
        Stock("불닭푸드", "KR", "식품", "KRW", 19000, 19000),
        Stock("한강화학", "KR", "화학", "KRW", 33000, 33000),
        Stock("청룡방산", "KR", "방산", "KRW", 61000, 61000),
        Stock("별빛엔터", "KR", "엔터", "KRW", 24000, 24000),
        Stock("정직미디어", "KR", "언론", "KRW", 12000, 12000),
        Stock("코리아에너지", "KR", "에너지", "KRW", 45000, 45000),
        Stock("국채플러스", "KR", "채권", "KRW", 50000, 50000),
    ]
    us = [
        Stock("베이글시스템즈", "US", "테크", "USD", 125.00, 125.00),
        Stock("이글디펜스", "US", "방산", "USD", 86.50, 86.50),
        Stock("브라이트스튜디오", "US", "엔터", "USD", 42.20, 42.20),
        Stock("하베스트푸드", "US", "식품", "USD", 31.80, 31.80),
        Stock("아틀라스건설", "US", "건설", "USD", 55.40, 55.40),
        Stock("노바케미칼", "US", "화학", "USD", 63.10, 63.10),
        Stock("펄스미디어", "US", "언론", "USD", 18.60, 18.60),
        Stock("스카이바이오랩스", "US", "바이오", "USD", 74.30, 74.30),
        Stock("선그리드에너지", "US", "에너지", "USD", 48.90, 48.90),
        Stock("미국국채플러스", "US", "채권", "USD", 100.00, 100.00),
    ]
    return kr + us


def make_coins() -> List[Coin]:
    return [
        Coin("치즈코인", 1500.0, 1500.0),
        Coin("클로버코인", 2200.0, 2200.0),
        Coin("연어코인", 3300.0, 3300.0),
        Coin("찜닭코인", 4000.0, 4000.0),
    ]


def total_asset_krw(krw_cash: float, usd_cash: float, usdkrw: float,
                    stocks: List[Stock], stock_holdings: List[int],
                    coins: List[Coin], coin_holdings: List[int]) -> float:
    total = float(krw_cash) + float(usd_cash) * float(usdkrw)
    for i, s in enumerate(stocks):
        q = int(stock_holdings[i])
        if q <= 0:
            continue
        total += q * s.price if s.currency == "KRW" else q * s.price * usdkrw
    for i, c in enumerate(coins):
        q = int(coin_holdings[i])
        if q <= 0:
            continue
        total += q * c.price
    return float(total)


# =========================
# 세션(꼬임 방지 포함)
# =========================
def ensure_session():
    if "started" not in st.session_state:
        st.session_state.started = False
    if "nickname" not in st.session_state:
        st.session_state.nickname = ""
    if "hello" not in st.session_state:
        st.session_state.hello = ""
    if "day" not in st.session_state:
        st.session_state.day = 0
    if "usdkrw" not in st.session_state:
        st.session_state.usdkrw = 1350.00
    if "krw_cash" not in st.session_state:
        st.session_state.krw_cash = float(INITIAL_KRW)
    if "usd_cash" not in st.session_state:
        st.session_state.usd_cash = 0.0
    if "stocks" not in st.session_state:
        st.session_state.stocks = make_stocks()
    if "coins" not in st.session_state:
        st.session_state.coins = make_coins()
    if "stock_holdings" not in st.session_state:
        st.session_state.stock_holdings = [0 for _ in st.session_state.stocks]
    if "coin_holdings" not in st.session_state:
        st.session_state.coin_holdings = [0 for _ in st.session_state.coins]
    if "log" not in st.session_state:
        st.session_state.log = []
    if "traded_today" not in st.session_state:
        st.session_state.traded_today = False

    # 엔딩(해독제 구매) 상태
    if "game_cleared" not in st.session_state:
        st.session_state.game_cleared = False
    if "cleared_asset" not in st.session_state:
        st.session_state.cleared_asset = 0.0
    if "cleared_days" not in st.session_state:
        st.session_state.cleared_days = 0

    # 위젯 키 충돌/꼬임 방지: 숫자가 아니면 삭제
    for k in ["stock_qty_input", "coin_qty_input", "fx_krw_input", "fx_usd_input"]:
        if k in st.session_state and not isinstance(st.session_state[k], (int, float)):
            del st.session_state[k]

    # holdings 타입/길이 복구
    if not isinstance(st.session_state.stock_holdings, list) or len(st.session_state.stock_holdings) != len(st.session_state.stocks):
        st.session_state.stock_holdings = [0 for _ in st.session_state.stocks]
    if not isinstance(st.session_state.coin_holdings, list) or len(st.session_state.coin_holdings) != len(st.session_state.coins):
        st.session_state.coin_holdings = [0 for _ in st.session_state.coins]


def hard_reset():
    st.session_state.started = False
    st.session_state.nickname = ""
    st.session_state.hello = ""
    st.session_state.day = 0
    st.session_state.usdkrw = 1350.00
    st.session_state.krw_cash = float(INITIAL_KRW)
    st.session_state.usd_cash = 0.0
    st.session_state.stocks = make_stocks()
    st.session_state.coins = make_coins()
    st.session_state.stock_holdings = [0 for _ in st.session_state.stocks]
    st.session_state.coin_holdings = [0 for _ in st.session_state.coins]
    st.session_state.log = []
    st.session_state.traded_today = False

    st.session_state.game_cleared = False
    st.session_state.cleared_asset = 0.0
    st.session_state.cleared_days = 0


# =========================
# 시장 로직(간단 + 개연성)
# =========================
SECTORS = ["테크", "건설", "바이오", "식품", "화학", "방산", "엔터", "언론", "에너지", "채권"]
SECTOR_LINKS: Dict[str, List[Tuple[str, float]]] = {
    "테크": [("언론", +0.10), ("채권", -0.10)],
    "건설": [("화학", +0.20), ("채권", -0.10)],
    "바이오": [("테크", +0.10)],
    "식품": [("언론", +0.05)],
    "화학": [("건설", +0.15), ("식품", -0.05)],
    "방산": [("테크", -0.05)],
    "엔터": [("언론", +0.20), ("식품", +0.05)],
    "언론": [("엔터", +0.10)],
    "에너지": [("화학", -0.10)],
    "채권": [("건설", +0.10), ("테크", +0.05)],
}


def build_events() -> List[Tuple[str, str, Dict[str, float], float]]:
    good = [
        ("호재", "외국인 매수세가 강하게 유입되었습니다", {"테크": +0.35, "채권": +0.10}, -0.55),
        ("호재", "수출 지표가 예상보다 좋게 나왔습니다", {"테크": +0.25, "화학": +0.20}, -0.30),
        ("호재", "금리 인하 기대감이 커졌습니다", {"채권": +0.45, "건설": +0.35}, -0.20),
        ("호재", "인프라 투자 확대 발표가 나왔습니다", {"건설": +0.55, "화학": +0.20}, -0.10),
        ("호재", "콘텐츠 흥행 소식으로 엔터 업종이 주목받습니다", {"엔터": +0.60, "언론": +0.25}, -0.05),
        ("호재", "국방 수주 확대 기대가 반영됩니다", {"방산": +0.65}, +0.10),
        ("호재", "유가 안정으로 물가 부담이 완화됩니다", {"식품": +0.20, "화학": +0.10}, -0.10),
        ("호재", "바이오 임상 결과가 긍정적으로 발표되었습니다", {"바이오": +0.70, "언론": +0.10}, -0.05),
        ("호재", "플랫폼 규제 완화 전망이 나왔습니다", {"테크": +0.40, "언론": +0.05}, -0.10),
        ("호재", "광고 시장 회복 조짐이 보입니다", {"언론": +0.55, "엔터": +0.20}, -0.05),
    ]
    bad = [
        ("악재", "인플레이션 우려로 긴축 발언이 나왔습니다", {"채권": -0.55, "건설": -0.35, "테크": -0.25}, +0.45),
        ("악재", "지정학적 긴장이 고조되었습니다", {"방산": +0.25, "테크": -0.20, "엔터": -0.25}, +0.65),
        ("악재", "유가 급등으로 비용 부담이 커졌습니다", {"에너지": +0.25, "화학": -0.25, "식품": -0.20}, +0.30),
        ("악재", "소비심리 둔화 전망이 확산됩니다", {"식품": -0.20, "엔터": -0.35, "언론": -0.20}, +0.10),
        ("악재", "부동산 거래 둔화로 건설주가 흔들립니다", {"건설": -0.60, "채권": +0.10}, +0.20),
        ("악재", "원자재 가격 급등으로 제조업 부담이 증가했습니다", {"화학": -0.30, "식품": -0.15, "건설": -0.15}, +0.25),
        ("악재", "바이오 임상 지연 소식이 전해졌습니다", {"바이오": -0.70, "언론": -0.10}, +0.05),
        ("악재", "광고 시장 위축으로 미디어 업황이 둔화됩니다", {"언론": -0.55, "엔터": -0.20}, +0.05),
        ("악재", "글로벌 증시 조정으로 위험회피 심리가 커졌습니다", {"테크": -0.40, "엔터": -0.25, "채권": +0.20}, +0.30),
        ("악재", "기업 실적 전망이 하향 조정되었습니다", {"테크": -0.25, "화학": -0.20, "건설": -0.15}, +0.15),
    ]

    good_suffix = [
        "투심이 살아나는 분위기입니다", "관련주에 매수세가 몰립니다", "시장이 긍정적으로 반응합니다",
        "기대감이 빠르게 번집니다", "호재로 평가됩니다", "상승 재료로 작용했습니다"
    ]
    bad_suffix = [
        "경계심이 커지고 있습니다", "매도 압력이 강해졌습니다", "불확실성이 확대됩니다",
        "시장이 부정적으로 반응합니다", "악재로 평가됩니다", "하락 재료로 작용했습니다"
    ]

    out = []
    seen = set()

    def jitter_imp(imp: Dict[str, float]) -> Dict[str, float]:
        return {k: float(v + random.uniform(-0.06, 0.06)) for k, v in imp.items()}

    def jitter_fx(x: float) -> float:
        return float(clamp(x + random.uniform(-0.12, 0.12), -1.0, 1.0))

    while len([x for x in out if x[0] == "호재"]) < 40:
        label, text, imp, fx = random.choice(good)
        t = f"{text}. {random.choice(good_suffix)}."
        if t in seen:
            continue
        seen.add(t)
        out.append((label, t, jitter_imp(imp), jitter_fx(fx)))

    while len([x for x in out if x[0] == "악재"]) < 40:
        label, text, imp, fx = random.choice(bad)
        t = f"{text}. {random.choice(bad_suffix)}."
        if t in seen:
            continue
        seen.add(t)
        out.append((label, t, jitter_imp(imp), jitter_fx(fx)))

    random.shuffle(out)
    return out


EVENTS = build_events()


def build_sector_shock(sector_impacts: Dict[str, float]) -> Dict[str, float]:
    shock = {s: 0.0 for s in SECTORS}
    for sec, v in sector_impacts.items():
        if sec in shock:
            shock[sec] += float(v)

    for sec in shock:
        shock[sec] += random.uniform(-0.08, 0.08)

    merged = dict(shock)
    for sec, links in SECTOR_LINKS.items():
        base = shock.get(sec, 0.0)
        if abs(base) < 1e-9:
            continue
        for other, w in links:
            merged[other] = merged.get(other, 0.0) + base * w

    for sec in merged:
        merged[sec] = float(clamp(merged[sec], -1.2, 1.2))
    return merged


def update_fx_rate(current: float, fx_bias: float) -> Tuple[float, float]:
    base_pct = random.uniform(0.0, 0.03)
    up_prob = clamp(0.5 + 0.35 * fx_bias, 0.05, 0.95)
    direction = 1 if random.random() < up_prob else -1
    amp = 1.0 + 0.6 * abs(fx_bias)
    pct = clamp(base_pct * amp, 0.0, 0.03)
    pct_change = direction * pct
    new_rate = clamp(current * (1 + pct_change), 800.0, 3000.0)
    return round(new_rate, 2), pct_change


def update_stock_prices(stocks: List[Stock], shock: Dict[str, float]) -> None:
    for s in stocks:
        old = float(s.price)
        s_shock = shock.get(s.sector, 0.0)

        magnitude = clamp(abs(s_shock), 0.0, 1.2)
        pct_mag = random.uniform(STOCK_MIN_PCT, STOCK_MAX_PCT) * (0.12 + 0.88 * magnitude)
        direction = 1 if s_shock >= 0 else -1
        if random.random() < 0.10:
            direction *= -1

        pct_change = direction * pct_mag
        new = old * (1 + pct_change)

        if s.currency == "KRW":
            new = round_to_unit(max(new, 1.0), KRW_UNIT)
        else:
            new = round_to_unit(max(new, 0.01), USD_UNIT)

        s.price = float(new)


def update_coins(coins: List[Coin], coin_holdings: List[int]) -> List[str]:
    logs = []
    for i, c in enumerate(coins):
        if c.pending_reset:
            c.price = float(c.base_price)
            c.pending_reset = False
            logs.append(f"{c.name} 재상장! 기본가로 복구되었습니다.")
            continue

        old = float(c.price)
        if random.random() < 0.5:
            pct = random.uniform(COIN_MIN_PCT, COIN_UP_MAX)
            factor = 1 + pct
        else:
            pct = random.uniform(COIN_MIN_PCT, COIN_DOWN_MAX)
            factor = 1 - pct

        new = round_to_unit(max(old * factor, 0.01), KRW_UNIT)
        c.price = float(new)

        if c.price <= COIN_DELIST_PRICE:
            coin_holdings[i] = 0
            c.pending_reset = True
            logs.append(f"{c.name}코인이 디리스팅 되었습니다. {c.name}코인의 소유권이 초기화 되었습니다.")
    return logs


# =========================
# 거래 / 갱신 / 엔딩
# =========================
def trade_stock(idx: int, qty: int, side: str) -> str:
    stocks = st.session_state.stocks
    holdings = st.session_state.stock_holdings
    krw_cash = float(st.session_state.krw_cash)
    usd_cash = float(st.session_state.usd_cash)

    s = stocks[idx]
    if qty <= 0:
        return "수량은 1 이상이어야 해요."

    if side == "BUY":
        cost = s.price * qty * (1.0 + TRADE_FEE)
        if s.currency == "KRW":
            cost = round_to_unit(cost, KRW_UNIT)
            if cost > krw_cash:
                return "원화가 부족해요."
            krw_cash -= cost
        else:
            cost = round_to_unit(cost, USD_UNIT)
            if cost > usd_cash:
                return "달러가 부족해요. 환전해보세요."
            usd_cash -= cost
        holdings[idx] += qty
    else:
        if holdings[idx] < qty:
            return "보유 수량이 부족해요."
        proceeds = s.price * qty * (1.0 - TRADE_FEE)
        if s.currency == "KRW":
            proceeds = round_to_unit(proceeds, KRW_UNIT)
            krw_cash += proceeds
        else:
            proceeds = round_to_unit(proceeds, USD_UNIT)
            usd_cash += proceeds
        holdings[idx] -= qty

    st.session_state.krw_cash = float(krw_cash)
    st.session_state.usd_cash = float(usd_cash)
    st.session_state.traded_today = True
    return rand_line(TRADE_LINES)


def trade_coin(idx: int, qty: int, side: str) -> str:
    coins = st.session_state.coins
    holdings = st.session_state.coin_holdings
    krw_cash = float(st.session_state.krw_cash)
    c = coins[idx]

    if qty <= 0:
        return "수량은 1 이상이어야 해요."

    if side == "BUY":
        cost = c.price * qty * (1.0 + TRADE_FEE)
        cost = round_to_unit(cost, KRW_UNIT)
        if cost > krw_cash:
            return "원화가 부족해요."
        krw_cash -= cost
        holdings[idx] += qty
    else:
        if holdings[idx] < qty:
            return "보유 수량이 부족해요."
        proceeds = c.price * qty * (1.0 - TRADE_FEE)
        proceeds = round_to_unit(proceeds, KRW_UNIT)
        krw_cash += proceeds
        holdings[idx] -= qty

    st.session_state.krw_cash = float(krw_cash)
    st.session_state.traded_today = True
    return rand_line(TRADE_LINES)


def fx_exchange(direction: str, amount: float) -> str:
    krw_cash = float(st.session_state.krw_cash)
    usd_cash = float(st.session_state.usd_cash)
    usdkrw = float(st.session_state.usdkrw)

    if amount <= 0:
        return "금액은 0보다 커야 해요."

    if direction == "KRW_TO_USD":
        if amount > krw_cash:
            return "원화가 부족해요."
        krw_cash -= amount
        usd_get = (amount / usdkrw) * (1.0 - FX_FEE)
        usd_get = round_to_unit(usd_get, USD_UNIT)
        usd_cash += usd_get
        st.session_state.krw_cash = float(krw_cash)
        st.session_state.usd_cash = float(usd_cash)
        st.session_state.traded_today = True
        return f"환전 완료! ${usd_get:,.2f} 획득 (수수료 1%)"

    if direction == "USD_TO_KRW":
        if amount > usd_cash:
            return "달러가 부족해요."
        usd_cash -= amount
        krw_get = (amount * usdkrw) * (1.0 - FX_FEE)
        krw_get = round_to_unit(krw_get, KRW_UNIT)
        krw_cash += krw_get
        st.session_state.krw_cash = float(krw_cash)
        st.session_state.usd_cash = float(usd_cash)
        st.session_state.traded_today = True
        return f"환전 완료! {krw_get:,.0f}원 획득 (수수료 1%)"

    return "환전 오류"


def market_update():
    if not st.session_state.traded_today:
        st.warning(rand_line(BLOCK_UPDATE_LINES))
        return

    st.session_state.day += 1
    day = st.session_state.day

    label, text, sector_impacts, fx_bias = random.choice(EVENTS)

    old_fx = float(st.session_state.usdkrw)
    new_fx, fx_pct = update_fx_rate(old_fx, fx_bias)
    st.session_state.usdkrw = float(new_fx)

    shock = build_sector_shock(sector_impacts)
    update_stock_prices(st.session_state.stocks, shock)

    extra_logs = update_coins(st.session_state.coins, st.session_state.coin_holdings)

    st.session_state.log.append(f"[{day}일차] 오늘의 뉴스({label}): {text}")
    st.session_state.log.append(f"[{day}일차] 환율: {old_fx:,.2f} → {new_fx:,.2f}원/달러 ({fx_pct*100:+.2f}%)")
    for ln in extra_logs:
        st.session_state.log.append(f"[{day}일차] " + ln)

    st.session_state.traded_today = False


def check_ending() -> Tuple[str, float]:
    total = total_asset_krw(
        st.session_state.krw_cash, st.session_state.usd_cash, st.session_state.usdkrw,
        st.session_state.stocks, st.session_state.stock_holdings,
        st.session_state.coins, st.session_state.coin_holdings
    )
    if total <= 0:
        return "BANKRUPT", float(total)
    if st.session_state.day >= MAX_DAYS:
        return "TIMEOUT", float(total)
    return "CONTINUE", float(total)


def render_antidote_shop(total_now: float):
    st.subheader("해독제 사기")
    st.caption("해독제 가격: 10억 원 / 총자산이 10억 이상이어야 구매 가능")

    if total_now < GOAL_KRW:
        st.info(f"아직 돈이 부족해요. 현재 총자산: {total_now:,.0f}원")
        return

    st.warning("해독제를 교환하시겠습니까? (Y/N)")
    choice = st.radio("선택", ["N", "Y"], horizontal=True, key="antidote_confirm")

    if choice == "Y":
        if st.button("해독제 구매 확정", key="antidote_buy_btn"):
            st.session_state.game_cleared = True
            st.session_state.cleared_asset = float(total_now)
            st.session_state.cleared_days = int(st.session_state.day)
            st.session_state.log.append(f"[엔딩] 해독제를 구매했습니다! (총자산 {total_now:,.0f}원)")
            st.rerun()
    else:
        st.write("구매를 취소했어요. 더 고민해봐도 좋아요.")


# =========================
# 랭킹(전원 공유: Apps Script URL)
# =========================
def ranking_endpoint() -> Optional[str]:
    try:
        return st.secrets.get("RANKING_ENDPOINT", None)
    except Exception:
        return None


def fetch_rankings() -> List[Dict]:
    url = ranking_endpoint()
    if not url or not requests:
        return []
    try:
        r = requests.get(url, timeout=6)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list):
            return data
    except Exception:
        return []
    return []


def submit_ranking(nickname: str, days: int, asset: float) -> bool:
    url = ranking_endpoint()
    if not url:
        st.session_state.log.append("[랭킹] 실패: RANKING_ENDPOINT 없음(.streamlit/secrets.toml 확인)")
        return False
    if requests is None:
        st.session_state.log.append("[랭킹] 실패: requests 미설치(py -m pip install requests)")
        return False

    payload = {"nickname": str(nickname), "days": int(days), "asset": float(asset)}
    try:
        r = requests.post(url, json=payload, timeout=10)
        st.session_state.log.append(f"[랭킹] POST status={r.status_code}")
        st.session_state.log.append(f"[랭킹] response={r.text[:200]}")
        r.raise_for_status()
        return True
    except Exception as e:
        st.session_state.log.append(f"[랭킹] exception={type(e).__name__}: {e}")
        return False


# =========================
# UI
# =========================
def render_status(total: float):
    name = st.session_state.nickname
    st.subheader(rand_line(STATUS_LINES, name=name))

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("진행일", f"{st.session_state.day} / {MAX_DAYS}")
    with col2:
        st.metric("환율(USD/KRW)", f"{st.session_state.usdkrw:,.2f}")
    with col3:
        st.metric("총자산(원화 환산)", f"{total:,.0f}원")

    st.progress(min(total / GOAL_KRW, 1.0))
    st.caption(f"목표 10억까지 남은 금액: {max(0.0, GOAL_KRW - total):,.0f}원")
    st.write(f"현금: {st.session_state.krw_cash:,.0f}원 / ${st.session_state.usd_cash:,.2f}")


def render_market_tables():
    usdkrw = float(st.session_state.usdkrw)

    st.subheader("주식(한국 10 + 미국 10)")
    rows = []
    for i, s in enumerate(st.session_state.stocks):
        approx = s.price if s.currency == "KRW" else s.price * usdkrw
        rows.append({
            "번호": i + 1,
            "이름": s.name,
            "국가": "한국" if s.country == "KR" else "미국",
            "섹터": s.sector,
            "통화": s.currency,
            "현재가": f"{s.price:,.0f}원" if s.currency == "KRW" else f"${s.price:,.2f}",
            "원화환산(참고)": f"{approx:,.0f}원",
            "보유수량": st.session_state.stock_holdings[i],
        })
    st.dataframe(rows, use_container_width=True, hide_index=True)

    st.subheader("코인(완전 랜덤 + 디리스팅)")
    crows = []
    for i, c in enumerate(st.session_state.coins):
        crows.append({
            "번호": i + 1,
            "이름": c.name,
            "현재가": f"{c.price:,.0f}원",
            "보유수량": st.session_state.coin_holdings[i],
            "상태": "리셋대기" if c.pending_reset else "정상",
        })
    st.dataframe(crows, use_container_width=True, hide_index=True)


def render_trade_panel():
    st.subheader("거래")
    st.caption("수수료 1% 적용. 하루 갱신은 '매수/매도 1회 이상' 후 가능.")

    t1, t2, t3 = st.tabs(["주식 거래", "코인 거래", "환전"])

    with t1:
        names = [f"{i+1}. {s.name} ({'한국' if s.country=='KR' else '미국'} / {s.currency})"
                 for i, s in enumerate(st.session_state.stocks)]
        pick = st.selectbox("종목 선택", names, index=0, key="stock_pick_input")
        idx = int(pick.split(".")[0]) - 1

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            side = st.radio("구분", ["매수", "매도"], horizontal=True, key="stock_side_input")
        with c2:
            qty = st.number_input("수량(정수)", min_value=1, step=1, value=1, key="stock_qty_input")
        with c3:
            if st.button("주식 거래 실행", key="stock_trade_btn"):
                msg = trade_stock(idx, int(qty), "BUY" if side == "매수" else "SELL")
                st.session_state.log.append(msg)
                st.success(msg)

    with t2:
        cnames = [f"{i+1}. {c.name}" for i, c in enumerate(st.session_state.coins)]
        pick = st.selectbox("코인 선택", cnames, index=0, key="coin_pick_input")
        idx = int(pick.split(".")[0]) - 1

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            side = st.radio("구분", ["매수", "매도"], horizontal=True, key="coin_side_input")
        with c2:
            qty = st.number_input("수량(정수)", min_value=1, step=1, value=1, key="coin_qty_input")
        with c3:
            if st.button("코인 거래 실행", key="coin_trade_btn"):
                msg = trade_coin(idx, int(qty), "BUY" if side == "매수" else "SELL")
                st.session_state.log.append(msg)
                st.success(msg)

    with t3:
        st.write(f"현재 환율: {st.session_state.usdkrw:,.2f}원/달러")
        col1, col2 = st.columns(2)
        with col1:
            krw = st.number_input("원 → 달러 환전(원)", min_value=0, step=1000, value=0, key="fx_krw_input")
            if st.button("원 → 달러", key="fx_krw_btn"):
                msg = fx_exchange("KRW_TO_USD", float(krw))
                st.session_state.log.append(msg)
                st.success(msg)
        with col2:
            usd = st.number_input("달러 → 원 환전(달러)", min_value=0.0, step=1.0, value=0.0, key="fx_usd_input")
            if st.button("달러 → 원", key="fx_usd_btn"):
                msg = fx_exchange("USD_TO_KRW", float(usd))
                st.session_state.log.append(msg)
                st.success(msg)


def render_log():
    st.subheader("진행 로그")
    if not st.session_state.log:
        st.write("아직 로그가 없어요. 거래부터 해볼까요?")
        return
    for line in reversed(st.session_state.log[-25:]):
        st.write("- " + line)


def render_ranking_panel():
    st.subheader("전체 랭킹")
    url = ranking_endpoint()
    if not url:
        st.warning("아직 '전원 공유 랭킹' 서버가 연결되지 않았어요. (Apps Script URL이 필요)")
        st.caption("그래도 게임은 정상 플레이 가능! URL 연결하면 전원 랭킹이 됩니다.")
        return

    data = fetch_rankings()
    if not data:
        st.write("랭킹 데이터가 비어있거나 불러오지 못했어요.")
        return

    data2 = sorted(data, key=lambda x: (int(x.get("days", 999999)), -float(x.get("asset", 0.0))))
    rows = []
    for i, r in enumerate(data2[:50], start=1):
        rows.append({
            "순위": i,
            "닉네임": r.get("nickname", ""),
            "달성일수": int(r.get("days", 0)),
            "클리어 자산": f"{float(r.get('asset', 0.0)):,.0f}원",
        })
    st.dataframe(rows, use_container_width=True, hide_index=True)


def main():
    st.set_page_config(page_title=TITLE, page_icon="📈", layout="wide")
    ensure_session()

    st.title(TITLE)

    if not st.session_state.started:
        st.subheader(STORY_TITLE)
        st.write(STORY)

        st.session_state.nickname = st.text_input("닉네임을 정해줘", value=st.session_state.nickname, max_chars=16).strip()

        colA, colB = st.columns(2)
        with colA:
            if st.button("게임 시작", key="start_btn"):
                if not st.session_state.nickname:
                    st.warning("닉네임을 먼저 정해줘!")
                else:
                    st.session_state.started = True
                    st.session_state.hello = rand_line(HELLO_LINES, name=st.session_state.nickname)
                    st.session_state.log.append(st.session_state.hello)
                    st.session_state.log.append("목표는 10억! (자동 엔딩X) '해독제 사기'에서 직접 구매해야 엔딩이 나와요!")
                    st.rerun()

        with colB:
            if st.button("초기화", key="reset_btn"):
                hard_reset()
                st.rerun()

        st.divider()
        render_ranking_panel()
        return

    total = total_asset_krw(
        st.session_state.krw_cash, st.session_state.usd_cash, st.session_state.usdkrw,
        st.session_state.stocks, st.session_state.stock_holdings,
        st.session_state.coins, st.session_state.coin_holdings
    )
    render_status(total)

    # 엔딩(해독제 구매 성공) 화면
    if st.session_state.game_cleared:
        st.success("해독제를 구매했습니다!")
        st.write(ENDING_TEXT)

        ok = submit_ranking(st.session_state.nickname, st.session_state.cleared_days, st.session_state.cleared_asset)
        if ok:
            st.info("전체 랭킹에 기록을 등록했어요!")
        else:
            st.warning("랭킹 등록에 실패했어요(랭킹 서버 미연결/오류).")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("다시 하기(새 게임)", key="replay_btn"):
                hard_reset()
                st.rerun()
        with c2:
            if st.button("처음으로", key="home_btn"):
                st.session_state.started = False
                st.rerun()

        st.divider()
        render_ranking_panel()
        render_log()
        return

    ending, total_now = check_ending()
    if ending != "CONTINUE":
        if ending == "TIMEOUT":
            st.error(rand_line(TIMEOUT_LINES) + f" 최종 자산: {total_now:,.0f}원")
        else:
            st.error(rand_line(BANKRUPT_LINES) + f" 최종 자산: {total_now:,.0f}원")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("다시 하기(새 게임)", key="replay_fail_btn"):
                hard_reset()
                st.rerun()
        with c2:
            if st.button("처음으로", key="home_fail_btn"):
                st.session_state.started = False
                st.rerun()

        st.divider()
        render_ranking_panel()
        render_log()
        return

    left, right = st.columns([1.2, 1.0])
    with left:
        st.success(st.session_state.hello)
        render_trade_panel()

        # 해독제 구매(엔딩 트리거)
        render_antidote_shop(total)

        st.subheader("하루 갱신(1일 진행)")
        if st.button("갱신! 오늘도 오르락내리락", key="update_btn"):
            market_update()
            st.rerun()

        render_log()

    with right:
        render_market_tables()
        st.divider()
        render_ranking_panel()
        st.divider()
        if st.button("처음부터 초기화", key="hard_reset_btn"):
            hard_reset()
            st.rerun()


if __name__ == "__main__":
    main()
