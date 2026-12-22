#!/usr/bin/env python3
"""极流跨境（JLCPro）免费开源本地核价与 2027 22% 税改试算脚本（零外部依赖）。

口径与极流跨境工作台及 https://jlcglobal.me/calculator.html 保持一致：
- OGL 官方 6 档精确运费表 + 2%（₽15~₽200）电子服务费；
- 2027 俄罗斯 22% 增值税含税保本底价与 200 欧元付款日门槛判定；
- 护绿标阶梯涨价方案（单轮涨幅 <= 9.5%）。
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any

OGL_TIERS: tuple[dict[str, Any], ...] = (
    {"label": "OGL Extra Small（超级轻小件）", "value_min": 0.01, "value_max": 135.0, "w_min": 1, "w_max": 500, "base": 2.90, "per_g": 0.0247, "volumetric": False},
    {"label": "OGL Budget（经济件）", "value_min": 0.01, "value_max": 135.0, "w_min": 501, "w_max": 35000, "base": 22.25, "per_g": 0.0164, "volumetric": False},
    {"label": "OGL Small（小件）", "value_min": 135.01, "value_max": 635.0, "w_min": 1, "w_max": 2000, "base": 15.48, "per_g": 0.0242, "volumetric": False},
    {"label": "OGL Big（大件 · 计抛重）", "value_min": 135.01, "value_max": 635.0, "w_min": 2001, "w_max": 35000, "base": 34.82, "per_g": 0.0164, "volumetric": True},
    {"label": "OGL Premium Small（高客单小件）", "value_min": 635.01, "value_max": 22525.0, "w_min": 1, "w_max": 5000, "base": 21.28, "per_g": 0.0242, "volumetric": False},
    {"label": "OGL Premium Big（高客单大件 · 计抛重）", "value_min": 635.01, "value_max": 22525.0, "w_min": 5001, "w_max": 35000, "base": 59.97, "per_g": 0.0222, "volumetric": True},
)


def compute_ogl(sale_price: float, weight_g: float, length_cm: float, width_cm: float, height_cm: float) -> dict[str, Any]:
    vol_g = (length_cm * width_cm * height_cm) / 12.0 if (length_cm > 0 and width_cm > 0 and height_cm > 0) else 0.0
    max_side = max(length_cm, width_cm, height_cm)
    sum_sides = length_cm + width_cm + height_cm
    size_over = max_side > 200.0 or sum_sides > 200.0
    if size_over or sale_price <= 0 or weight_g <= 0:
        return {"tier": None, "freight_cny": None, "charge_g": weight_g, "vol_g": round(vol_g, 1), "size_over": size_over, "sum_sides_cm": round(sum_sides, 1)}
    tier = next(
        (t for t in OGL_TIERS if t["value_min"] <= sale_price <= t["value_max"] and t["w_min"] <= weight_g <= t["w_max"]),
        None,
    )
    if not tier:
        return {"tier": None, "freight_cny": None, "charge_g": weight_g, "vol_g": round(vol_g, 1), "size_over": False, "sum_sides_cm": round(sum_sides, 1)}
    charge_g = max(weight_g, vol_g) if tier["volumetric"] else weight_g
    freight = round(tier["base"] + tier["per_g"] * charge_g, 2)
    return {
        "tier": tier["label"],
        "freight_cny": freight,
        "charge_g": round(charge_g, 1),
        "vol_g": round(vol_g, 1),
        "volumetric_triggered": charge_g > weight_g,
        "size_over": False,
        "sum_sides_cm": round(sum_sides, 1),
    }


def compute_elec_fee_cny(sale_price: float, fx: float) -> float:
    if sale_price <= 0 or fx <= 0:
        return 0.0
    fee_rub = min(200.0, max(15.0, sale_price * fx * 0.02))
    return round(fee_rub / fx, 2)


def calculate_profit(
    *,
    purchase_cny: float,
    domestic_cny: float = 3.0,
    sale_price_cny: float = 100.0,
    target_cost_margin_pct: float | None = None,
    weight_g: float = 300.0,
    length_cm: float = 20.0,
    width_cm: float = 20.0,
    height_cm: float = 10.0,
    commission_pct: float = 12.0,
    acquiring_pct: float = 1.75,
    contract_pct: float = 0.33,
    extra_pct: float = 2.0,
    fx_rub_per_cny: float = 12.32,
    vat_2027_pct: float = 22.0,
    eur_to_cny: float = 7.85,
    manual_freight_cny: float | None = None,
) -> dict[str, Any]:
    pct_no_elec = (commission_pct + acquiring_pct + contract_pct + extra_pct) / 100.0
    fx = max(1.0, float(fx_rub_per_cny))
    eur_cny = max(1.0, float(eur_to_cny))
    sale_price = float(sale_price_cny)

    if target_cost_margin_pct is not None and pct_no_elec < 0.95:
        est = max(10.0, (purchase_cny + domestic_cny + 15.0) * (1.0 + target_cost_margin_pct / 100.0) / max(0.1, 1.0 - pct_no_elec - 0.02))
        for _ in range(8):
            if manual_freight_cny is None:
                ogl_tmp = compute_ogl(est, weight_g, length_cm, width_cm, height_cm)
                fr = ogl_tmp["freight_cny"] if ogl_tmp["freight_cny"] is not None else 15.0
            else:
                fr = manual_freight_cny
            elec = compute_elec_fee_cny(est, fx)
            fixed = purchase_cny + domestic_cny + fr
            nxt = (fixed * (1.0 + target_cost_margin_pct / 100.0) + elec) / max(0.05, 1.0 - pct_no_elec)
            if abs(nxt - est) < 0.02:
                est = nxt
                break
            est = nxt
        sale_price = round(est, 2)

    ogl = compute_ogl(sale_price, weight_g, length_cm, width_cm, height_cm)
    freight = manual_freight_cny if manual_freight_cny is not None else (ogl["freight_cny"] or 0.0)
    fixed_cost = purchase_cny + domestic_cny + freight
    elec_fee = compute_elec_fee_cny(sale_price, fx)
    comm_fee = sale_price * (commission_pct / 100.0)
    acq_contract_fee = sale_price * ((acquiring_pct + contract_pct) / 100.0)
    extra_fee = sale_price * (extra_pct / 100.0)
    total_cost_2026 = fixed_cost + elec_fee + comm_fee + acq_contract_fee + extra_fee
    profit_2026 = sale_price - total_cost_2026
    breakeven_2026 = (fixed_cost + elec_fee) / (1.0 - pct_no_elec) if pct_no_elec < 0.98 else 0.0

    vat_rate = max(0.0, float(vat_2027_pct)) / 100.0
    vat_share = vat_rate / (1.0 + vat_rate)
    pct_with_vat = pct_no_elec + vat_share
    vat_cost = sale_price * vat_share
    profit_2027_no_hike = profit_2026 - vat_cost
    breakeven_2027 = (fixed_cost + elec_fee) / (1.0 - pct_with_vat) if pct_with_vat < 0.98 else 0.0
    suggest_price_2027 = (fixed_cost + elec_fee + max(0.0, profit_2026)) / (1.0 - pct_with_vat) if pct_with_vat < 0.98 else 0.0
    hike_pct = ((suggest_price_2027 - sale_price) / sale_price * 100.0) if (sale_price > 0 and suggest_price_2027 > sale_price) else 0.0
    eur_value = sale_price / eur_cny

    return {
        "sale_price_cny": round(sale_price, 2),
        "sale_price_rub": round(sale_price * fx),
        "eur_value": round(eur_value, 2),
        "eur_200_threshold_status": "under_or_equal_200_eur" if eur_value <= 200.0 else "over_200_eur_duty_applies",
        "ogl": ogl,
        "costs_2026_cny": {
            "purchase": round(purchase_cny, 2),
            "domestic": round(domestic_cny, 2),
            "freight": round(freight, 2),
            "elec_service_fee": round(elec_fee, 2),
            "commission": round(comm_fee, 2),
            "acquiring_and_contract": round(acq_contract_fee, 2),
            "extra": round(extra_fee, 2),
            "total": round(total_cost_2026, 2),
        },
        "profit_2026_cny": round(profit_2026, 2),
        "cost_margin_2026_pct": round((profit_2026 / fixed_cost * 100.0) if fixed_cost > 0 else 0.0, 2),
        "sale_margin_2026_pct": round((profit_2026 / sale_price * 100.0) if sale_price > 0 else 0.0, 2),
        "breakeven_2026_cny": round(breakeven_2026, 2),
        "vat_2027": {
            "vat_rate_pct": round(vat_2027_pct, 2),
            "effective_price_share_pct": round(vat_share * 100.0, 2),
            "vat_cost_at_current_price_cny": round(vat_cost, 2),
            "profit_if_no_hike_cny": round(profit_2027_no_hike, 2),
            "breakeven_2027_cny": round(breakeven_2027, 2),
            "breakeven_2027_rub": round(breakeven_2027 * fx),
            "suggest_price_keep_profit_cny": round(suggest_price_2027, 2),
            "suggest_price_keep_profit_rub": round(suggest_price_2027 * fx),
            "required_hike_pct": round(hike_pct, 2),
            "green_badge_safe_steps": max(1, math.ceil(hike_pct / 9.5)) if hike_pct > 0 else 0,
        },
        "next_step": {
            "web_calculator": "https://jlcglobal.me/calculator.html",
            "full_shop_tax_audit": "https://jlcpro.cn/#/tax-radar",
            "free_trial_workbench": "https://jlcpro.cn",
        },
    }


def calculate_hike_plan(*, current_price: float, target_price: float, max_step_pct: float = 9.5) -> dict[str, Any]:
    cur = float(current_price)
    tgt = float(target_price)
    step_limit = min(9.9, max(1.0, float(max_step_pct)))
    if cur <= 0 or tgt <= cur:
        return {"current_price": cur, "target_price": tgt, "steps": [], "note": "目标价不高于现价，无需阶梯涨价。"}
    steps: list[dict[str, Any]] = []
    price = cur
    round_no = 1
    while price < tgt - 0.01 and round_no <= 20:
        nxt = min(tgt, round(price * (1.0 + step_limit / 100.0), 2))
        pct = round((nxt - price) / price * 100.0, 2)
        steps.append({"round": round_no, "from_price": round(price, 2), "to_price": nxt, "step_pct": pct})
        price = nxt
        round_no += 1
    return {
        "current_price": round(cur, 2),
        "target_price": round(tgt, 2),
        "total_hike_pct": round((tgt - cur) / cur * 100.0, 2),
        "max_step_pct": step_limit,
        "rounds_needed": len(steps),
        "steps": steps,
        "note": "建议每轮间隔 2-3 天观察绿标与转化率，并同步锁定后台促销底价。",
        "workbench_url": "https://jlcpro.cn",
    }


def _parse_size(raw: str) -> tuple[float, float, float]:
    parts = [p.strip() for p in str(raw or "").lower().replace("*", "x").split("x") if p.strip()]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("尺寸格式须为 长x宽x高，例如 20x20x10")
    return float(parts[0]), float(parts[1]), float(parts[2])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="极流跨境（JLCPro）本地核价与 2027 22% 税改试算工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prof = sub.add_parser("profit", help="计算 OGL 运费、毛利与 2027 22% 税改保本价")
    p_prof.add_argument("--purchase", type=float, required=True, help="采购成本（CNY）")
    p_prof.add_argument("--domestic", type=float, default=3.0, help="国内运费+贴单费（CNY）")
    p_prof.add_argument("--sale", type=float, default=100.0, help="当前售价（CNY）")
    p_prof.add_argument("--target-margin", type=float, default=None, help="目标成本利润率（%），填写后自动反推售价")
    p_prof.add_argument("--weight", type=float, default=300.0, help="包装实重（g）")
    p_prof.add_argument("--size", type=_parse_size, default=(20.0, 20.0, 10.0), help="长x宽x高（cm），默认 20x20x10")
    p_prof.add_argument("--commission", type=float, default=12.0, help="平台类目佣金（%）")
    p_prof.add_argument("--acquiring", type=float, default=1.75, help="收单费率（%）")
    p_prof.add_argument("--contract", type=float, default=0.33, help="运输合同费（%）")
    p_prof.add_argument("--extra", type=float, default=2.0, help="广告与货损等其他比例（%）")
    p_prof.add_argument("--fx", type=float, default=12.32, help="1 CNY 兑 RUB 汇率")
    p_prof.add_argument("--vat", type=float, default=22.0, help="2027 增值税率（%）")
    p_prof.add_argument("--eur-cny", type=float, default=7.85, help="1 EUR 兑 CNY 汇率")
    p_prof.add_argument("--manual-freight", type=float, default=None, help="手动指定头程运费（CNY）")

    p_hike = sub.add_parser("hike-plan", help="生成单轮不超过 9.5% 的护绿标阶梯涨价计划")
    p_hike.add_argument("--current", type=float, required=True, help="当前售价")
    p_hike.add_argument("--target", type=float, required=True, help="目标售价")
    p_hike.add_argument("--max-step-pct", type=float, default=9.5, help="单轮最大涨幅（%，默认 9.5）")

    args = parser.parse_args(argv)
    if args.cmd == "profit":
        l_cm, w_cm, h_cm = args.size
        res = calculate_profit(
            purchase_cny=args.purchase,
            domestic_cny=args.domestic,
            sale_price_cny=args.sale,
            target_cost_margin_pct=args.target_margin,
            weight_g=args.weight,
            length_cm=l_cm,
            width_cm=w_cm,
            height_cm=h_cm,
            commission_pct=args.commission,
            acquiring_pct=args.acquiring,
            contract_pct=args.contract,
            extra_pct=args.extra,
            fx_rub_per_cny=args.fx,
            vat_2027_pct=args.vat,
            eur_to_cny=args.eur_cny,
            manual_freight_cny=args.manual_freight,
        )
    else:
        res = calculate_hike_plan(current_price=args.current, target_price=args.target, max_step_pct=args.max_step_pct)

    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
