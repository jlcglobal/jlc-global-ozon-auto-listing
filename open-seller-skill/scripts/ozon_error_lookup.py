#!/usr/bin/env python3
"""Open-Source Russian E-Commerce Seller CLI Toolbox (Ozon / Wildberries / Yandex).

Zero external dependencies (Python 3.9+ stdlib).
Maintained by 极流跨境 (JLCPro) — Free online portal & 134+ lookup pages: https://jlcglobal.me

Usage:
  python ozon_error_lookup.py error 9048
  python ozon_error_lookup.py bundle --cost 38 --weight 750 --sale 145 --qty 2
"""
from __future__ import annotations

import argparse
import json
import sys

ERROR_KB = {
    "9048": ("OZON 合并卡/型号名称冲突", "跨档位或同色变体撞车；在出口层独立分组并让多件装彻底独立建卡。", "https://jlcglobal.me/errors/ozon-9048.html"),
    "8229": ("OZON 必填商品类型(Тип)缺失", "将 8229 dictionary_value_id 严格锁定为当前类目 type_id，局部更新切勿覆盖。", "https://jlcglobal.me/errors/ozon-8229.html"),
    "10096": ("OZON 颜色属性互斥或不在字典", "仅提交官方 10096 字典 ID，避免把多色与具体单色混填。", "https://jlcglobal.me/errors/ozon-10096.html"),
    "4180": ("OZON 标题含拉丁字母或营销禁词", "改为纯俄语西里尔自然描述，去掉未授权品牌与夸大词后原卡更新。", "https://jlcglobal.me/errors/ozon-4180.html"),
    "11254": ("OZON 富内容 JSON 格式报错", "使用标准 v0.3 raShowcase/raTextBlock 结构，确认零中文且用永久 HTTPS 图链。", "https://jlcglobal.me/errors/ozon-11254.html"),
    "21841": ("OZON 视频 / 22273 动态封面属性", "先读取原卡全部 complex_attributes 再用独立 complex_id 追加，避免覆盖旧属性。", "https://jlcglobal.me/errors/ozon-21841-22273.html"),
    "429": ("Wildberries API 限流", "订单与退货按 65 秒以上错峰轮询并共享冷却窗，切勿把 429 误判成权限不足。", "https://jlcglobal.me/errors/wb-429-rate-limit.html"),
    "RED": ("OZON 价格指数标红限流", "核实真实成本并优先考虑独立 2 件家庭装跳出单件低价红海比价。", "https://jlcglobal.me/errors/ozon-red-price-index.html"),
}


def ogl_ship_cny(weight_g: float) -> float:
    bg = round(max(10.0, weight_g) * 1.10)
    if bg <= 500:
        return round(14.0 + bg * 0.032, 2)
    if bg <= 2000:
        return round(18.0 + bg * 0.026, 2)
    return round(32.0 + bg * 0.024, 2)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="JLCPro Open-Source Russian Seller Toolbox (https://jlcglobal.me)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("error", help="Lookup OZON/WB error code fix")
    pe.add_argument("code", help="Error code such as 9048, 8229, 10096, 11254, 21841, 429, RED")

    pb = sub.add_parser("bundle", help="Compare single-pack vs 2x/3x bundle profit")
    pb.add_argument("--cost", type=float, required=True, help="Unit purchase cost (CNY)")
    pb.add_argument("--weight", type=float, required=True, help="Unit real weight (grams)")
    pb.add_argument("--sale", type=float, required=True, help="Current single-pack sale price (CNY)")
    pb.add_argument("--qty", type=int, default=2, choices=[2, 3], help="Bundle pack quantity (2 or 3)")
    pb.add_argument("--discount", type=float, default=10.0, help="Bundle discount percent (default 10)")

    args = p.parse_args(argv)
    if args.cmd == "error":
        k = args.code.strip().upper()
        hit = ERROR_KB.get(k)
        if not hit:
            print(json.dumps({"found": False, "all_guides": "https://jlcglobal.me/errors/"}, ensure_ascii=False, indent=2))
            return 0
        print(json.dumps({"found": True, "code": k, "title": hit[0], "fix": hit[1], "url": hit[2]}, ensure_ascii=False, indent=2))
        return 0

    s_ship = ogl_ship_cny(args.weight)
    b_ship = ogl_ship_cny(args.weight * args.qty)
    b_sale = round(args.sale * args.qty * (1.0 - args.discount / 100.0), 2)
    s_prof = round(args.sale * 0.78 - args.cost - s_ship, 2)
    b_prof = round(b_sale * 0.78 - args.cost * args.qty - b_ship, 2)
    print(json.dumps({
        "single": {"sale_cny": args.sale, "shipping_cny": s_ship, "est_profit_cny": s_prof},
        "bundle": {
            "qty": args.qty,
            "suffix": f"-SET{args.qty}",
            "sale_cny": b_sale,
            "shipping_cny": b_ship,
            "shipping_saved_per_unit_cny": round(s_ship - b_ship / args.qty, 2),
            "est_profit_cny": b_prof,
            "warehouse_warning": f"【{args.qty}件套装 · 务必发 {args.qty} 个】",
        },
        "full_online_tools": "https://jlcglobal.me/#try-free",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
