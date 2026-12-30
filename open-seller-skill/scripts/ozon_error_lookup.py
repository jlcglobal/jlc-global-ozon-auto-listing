#!/usr/bin/env python3
"""Open-Source Russian E-Commerce Seller CLI & MCP Toolbox (Ozon / Wildberries / Yandex).

Zero external dependencies (Python 3.9+ stdlib).
Maintained by 极流跨境 (JLCPro) — Free online portal & 134+ lookup pages: https://jlcglobal.me

Usage:
  python ozon_error_lookup.py error 9048
  python ozon_error_lookup.py bundle --cost 38 --weight 750 --sale 145 --qty 2
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from jlc_calc import VAT_CHECK_URL, WORKBENCH_URL, calculate_profit  # noqa: E402

ERROR_KB: dict[str, tuple[str, str, str]] = {
    "9048": (
        "OZON 合并卡/型号名称冲突",
        "跨档位或同色变体撞车；在出口层独立分组并让多件装彻底独立建卡。",
        "https://jlcglobal.me/errors/ozon-9048.html?s=gh_mcp",
    ),
    "8229": (
        "OZON 必填商品类型(Тип)缺失",
        "将 8229 dictionary_value_id 严格锁定为当前类目 type_id，局部更新切勿覆盖。",
        "https://jlcglobal.me/errors/ozon-8229.html?s=gh_mcp",
    ),
    "10096": (
        "OZON 颜色属性互斥或不在字典",
        "仅提交官方 10096 字典 ID，避免把多色与具体单色混填。",
        "https://jlcglobal.me/errors/ozon-10096.html?s=gh_mcp",
    ),
    "4180": (
        "OZON 标题含拉丁字母或营销禁词",
        "改为纯俄语西里尔自然描述，去掉未授权品牌与夸大词后原卡更新。",
        "https://jlcglobal.me/errors/ozon-4180.html?s=gh_mcp",
    ),
    "11254": (
        "OZON 富内容 JSON 格式报错",
        "使用标准 v0.3 raShowcase/raTextBlock 结构，确认零中文且用永久 HTTPS 图链。",
        "https://jlcglobal.me/errors/ozon-11254.html?s=gh_mcp",
    ),
    "21841": (
        "OZON 视频 / 22273 动态封面属性",
        "先读取原卡全部 complex_attributes 再用独立 complex_id 追加，避免覆盖旧属性。",
        "https://jlcglobal.me/errors/ozon-21841-22273.html?s=gh_mcp",
    ),
    "429": (
        "Wildberries API 限流",
        "订单与退货按 65 秒以上错峰轮询并共享冷却窗，尊重 Retry-After，切勿把 429 误判成权限不足。",
        "https://jlcglobal.me/errors/wb-429-rate-limit.html?s=gh_mcp",
    ),
    "RED": (
        "OZON 价格指数标红限流",
        "核实真实成本并优先考虑独立 2 件家庭装跳出单件低价红海比价，调价单轮涨幅控制在 <= 9.5% 护绿标。",
        "https://jlcglobal.me/errors/ozon-red-price-index.html?s=gh_mcp",
    ),
}

_ERROR_KEYWORDS: dict[str, tuple[str, ...]] = {
    "9048": ("合并卡", "型号", "冲突", "变体", "多件装", "merge", "model"),
    "8229": ("商品类型", "тип", "type_id", "必填", "字典"),
    "10096": ("颜色", "color", "цвет", "互斥", "多色"),
    "4180": ("标题", "拉丁", "营销", "禁词", "西里尔", "品牌", "title", "latin"),
    "11254": ("富内容", "rich", "json", "rashowcase", "ratextblock", "详情页"),
    "21841": ("22273", "视频", "动态封面", "complex_attributes", "video"),
    "429": ("限流", "wb", "wildberries", "野莓", "rate limit", "retry-after", "冷却"),
    "RED": ("标红", "绿标", "价格指数", "红海", "比价", "price index"),
}


def _next_step_links() -> dict[str, str]:
    return {
        "free_trial_workbench": WORKBENCH_URL,
        "free_trial_note": "免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架",
        "web_calculator": VAT_CHECK_URL,
        "web_calculator_note": "免登录 22% 税改 + ¥135 运费断崖算账器",
    }


def lookup_error_code(query: str) -> dict[str, Any]:
    raw = str(query or "").strip()
    if not raw:
        raise ValueError("query 不能为空，请输入报错码（如 9048/4180/11254/429/RED）或关键词")

    norm = raw.upper()
    # 兼容 OZON-9048 / WB-429 / ERROR 11254 等带前缀输入
    stripped = norm
    for prefix in ("OZON-", "OZON_", "OZON ", "WB-", "WB_", "WB ", "ERROR-", "ERROR "):
        if stripped.startswith(prefix):
            stripped = stripped[len(prefix) :].strip()

    if stripped == "22273":
        stripped = "21841"

    if stripped in ERROR_KB:
        title, fix, url = ERROR_KB[stripped]
        entry = {"code": stripped, "title": title, "fix": fix, "url": url}
        return {
            "found": True,
            "match_type": "exact",
            "code": stripped,
            "title": title,
            "fix": fix,
            "url": url,
            "matches": [entry],
            "next_step": _next_step_links(),
        }

    q_lower = raw.lower()
    matches: list[dict[str, str]] = []
    for code, (title, fix, url) in ERROR_KB.items():
        haystack = " ".join([code.lower(), title.lower(), fix.lower(), *_ERROR_KEYWORDS.get(code, ())])
        if q_lower in haystack or any(tok in haystack for tok in q_lower.split() if len(tok) >= 2):
            matches.append({"code": code, "title": title, "fix": fix, "url": url})

    if matches:
        first = matches[0]
        return {
            "found": True,
            "match_type": "keyword",
            "query": raw,
            "code": first["code"],
            "title": first["title"],
            "fix": first["fix"],
            "url": first["url"],
            "matches": matches,
            "next_step": _next_step_links(),
        }

    return {
        "found": False,
        "match_type": "none",
        "query": raw,
        "available_codes": list(ERROR_KB.keys()),
        "matches": [],
        "all_guides": "https://jlcglobal.me/errors/?s=gh_mcp",
        "next_step": _next_step_links(),
    }


def calculate_bundle_comparison(
    *,
    cost: float,
    weight: float,
    sale: float,
    qty: int = 2,
    discount: float = 10.0,
    commission_pct: float = 12.0,
    vat_2027_pct: float = 22.0,
) -> dict[str, Any]:
    """基于 jlc_calc.calculate_profit 精确 6 档 OGL + 22% 增值税口径对比单件与多件装毛利。"""
    b_sale = round(sale * qty * (1.0 - discount / 100.0), 2)
    single_calc = calculate_profit(
        purchase_cny=cost,
        domestic_cny=3.0,
        sale_price_cny=sale,
        weight_g=weight,
        commission_pct=commission_pct,
        vat_2027_pct=vat_2027_pct,
    )
    bundle_calc = calculate_profit(
        purchase_cny=cost * qty,
        domestic_cny=3.0,
        sale_price_cny=b_sale,
        weight_g=weight * qty,
        commission_pct=commission_pct,
        vat_2027_pct=vat_2027_pct,
    )
    s_ship = float(single_calc["costs_2026_cny"]["freight"])
    b_ship = float(bundle_calc["costs_2026_cny"]["freight"])
    return {
        "single": {
            "sale_cny": round(sale, 2),
            "ogl_tier": single_calc["ogl"]["tier_label"],
            "shipping_cny": s_ship,
            "est_profit_2026_cny": single_calc["profit_2026_cny"],
            "est_profit_cny": single_calc["vat_2027"]["profit_if_no_hike_cny"],
            "in_135_cliff_trap": single_calc["ogl_cliff_135"]["in_cliff_trap"],
        },
        "bundle": {
            "qty": qty,
            "suffix": f"-SET{qty}",
            "sale_cny": b_sale,
            "ogl_tier": bundle_calc["ogl"]["tier_label"],
            "shipping_cny": b_ship,
            "shipping_saved_per_unit_cny": round(s_ship - b_ship / qty, 2),
            "est_profit_2026_cny": bundle_calc["profit_2026_cny"],
            "est_profit_cny": bundle_calc["vat_2027"]["profit_if_no_hike_cny"],
            "in_135_cliff_trap": bundle_calc["ogl_cliff_135"]["in_cliff_trap"],
            "warehouse_warning": f"【{qty}件套装 · 务必发 {qty} 个】",
        },
        "full_online_tools": VAT_CHECK_URL,
        "next_step": _next_step_links(),
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="JLCPro Open-Source Russian Seller Toolbox (https://jlcglobal.me)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("error", help="Lookup OZON/WB error code fix")
    pe.add_argument("code", help="Error code or keyword such as 9048, 8229, 10096, 4180, 11254, 21841, 429, RED")

    pb = sub.add_parser("bundle", help="Compare single-pack vs 2x/3x bundle profit (exact OGL 6-tier + 22% VAT)")
    pb.add_argument("--cost", type=float, required=True, help="Unit purchase cost (CNY)")
    pb.add_argument("--weight", type=float, required=True, help="Unit real weight (grams)")
    pb.add_argument("--sale", type=float, required=True, help="Current single-pack sale price (CNY)")
    pb.add_argument("--qty", type=int, default=2, choices=[2, 3], help="Bundle pack quantity (2 or 3)")
    pb.add_argument("--discount", type=float, default=10.0, help="Bundle discount percent (default 10)")
    pb.add_argument("--commission", type=float, default=12.0, help="Category commission percent (default 12)")
    pb.add_argument("--vat", type=float, default=22.0, help="2027 VAT percent (default 22)")

    args = p.parse_args(argv)
    if args.cmd == "error":
        print(json.dumps(lookup_error_code(args.code), ensure_ascii=False, indent=2))
        return 0

    out = calculate_bundle_comparison(
        cost=args.cost,
        weight=args.weight,
        sale=args.sale,
        qty=args.qty,
        discount=args.discount,
        commission_pct=args.commission,
        vat_2027_pct=args.vat,
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
