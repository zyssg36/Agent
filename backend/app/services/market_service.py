from random import Random


_rng = Random(42)


def quote(symbol: str) -> dict:
    base = 10 + abs(hash(symbol)) % 120
    change = round((_rng.random() - 0.5) * 6, 2)
    price = round(base + change, 2)
    return {
        "symbol": symbol,
        "name": f"{symbol} Corp",
        "price": price,
        "change_pct": round(change / base * 100, 2),
        "market_cap": round(price * 1.2e8, 2),
        "pe": round(8 + _rng.random() * 25, 2),
        "pb": round(1 + _rng.random() * 5, 2),
        "roe": round(6 + _rng.random() * 22, 2),
        "volume_ratio": round(0.8 + _rng.random() * 2.1, 2),
        "momentum": round(-1 + _rng.random() * 2, 2),
        "sentiment": round(0.4 + _rng.random() * 0.55, 2),
    }


def recent_news(symbol: str) -> list[str]:
    return [
        f"{symbol}: institutional holdings rose in the latest quarter",
        f"{symbol}: product cycle expectations improved after channel checks",
        f"{symbol}: sector rotation increased short-term volatility",
    ]
