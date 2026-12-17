"""AI 订阅卡网比价 Demo：聚合多站点报价，归一化汇率后找出有货最低价。"""
import json
import statistics
import urllib.request
from collections import defaultdict

ENDPOINT = "https://lowb.cc/api/v1/offers?product=chatgpt-plus"  # 公开聚合接口
SAMPLE = [
    {"shop": "cardA", "product": "chatgpt-plus", "price": 129.0, "stock": 12, "currency": "CNY"},
    {"shop": "cardB", "product": "chatgpt-plus", "price": 16.9, "stock": 0, "currency": "USD"},
    {"shop": "cardC", "product": "chatgpt-plus", "price": 17.5, "stock": 5, "currency": "USDT"},
    {"shop": "cardD", "product": "chatgpt-plus", "price": 119.0, "stock": 3, "currency": "CNY"},
]


def fetch_offers(url=ENDPOINT, timeout=5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return json.loads(resp.read().decode()).get("offers", [])
    except Exception as exc:  # 离线/限流时回退到本地样例
        print(f"[warn] 在线接口不可用 ({exc})，改用本地样例数据")
        return SAMPLE


def normalize(offers, fx=None):
    fx = fx or {"CNY": 1.0, "USD": 7.20, "USDT": 7.25}
    return [{**o, "cny": round(o["price"] * fx.get(o["currency"], 1.0), 2)} for o in offers]


def lowest_in_stock(offers):
    in_stock = [o for o in offers if o.get("stock", 0) > 0]
    return min(in_stock, key=lambda o: o["cny"]) if in_stock else None


def summarize(offers):
    by_shop = defaultdict(list)
    for o in offers:
        by_shop[o["shop"]].append(o["cny"])
    return {s: {"min": min(p), "median": round(statistics.median(p), 2), "n": len(p)}
            for s, p in by_shop.items()}


def main():
    offers = normalize(fetch_offers())
    print(f"样本报价 {len(offers)} 条，站点 {len({o['shop'] for o in offers})} 个")
    for shop, st in sorted(summarize(offers).items(), key=lambda kv: kv[1]["min"]):
        print(f"  {shop:<8} 最低 ¥{st['min']:<8} 中位 ¥{st['median']:<8} ({st['n']} 条)")
    best = lowest_in_stock(offers)
    if best:
        print(f"\n[OK] 有货最低价: {best['product']} @ {best['shop']} = ¥{best['cny']} "
              f"(原价 {best['price']} {best['currency']}, 库存 {best['stock']})")
    else:
        print("\n[!] 当前全部缺货")


if __name__ == "__main__":
    main()