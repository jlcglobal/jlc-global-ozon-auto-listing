#!/usr/bin/env python3
"""极流跨境（JLCPro）免费开源本地核价与 2027 22% 税改试算脚本（零外部依赖）。

口径与极流跨境工作台及 https://jlcglobal.me/vat-check/?s=gh_mcp 保持 0.00 一致：
- OGL 官方 6 档精确运费表 + 可选 2%（₽15~₽200）电子服务费；
- 2027 俄罗斯 22% 增值税（价内占比 22/122 ≈ 18.03%）与清关后退货不退税沉没损耗；
- 自然单 / 广告单（DRR）双视角 6 档逐档反推保本价与保原利建议价；
- ¥135 OGL 运费断崖检测、逃离死区最低安全价与双策略建议；
- 200 欧元（约 ¥1,550）下单日/清关日分界与超 200 欧叠加进口关税（35%–40%）告警；
- 护绿标阶梯涨价方案（单轮涨幅 <= 9.5%，联动标注 ¥135 断崖风险）。
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Any

OGL_CLIFF_PRICE_CNY = 135.0
EUR_200_THRESHOLD_EUR = 200.0
EUR_200_REF_CNY = 1550.0
MAX_POST_CUSTOMS_RETURN_RATE_PCT = 50.0
WORKBENCH_URL = "https://jlcpro.cn/?s=gh_mcp"
VAT_CHECK_URL = "https://jlcglobal.me/vat-check/?s=gh_mcp"

OGL_TIERS: tuple[dict[str, Any], ...] = (
    {
        "tier_key": "extra_small",
        "short_label": "超小件",
        "label": "OGL Extra Small（超级轻小件）",
        "value_min": 0.01,
        "value_max": 135.0,
        "w_min": 1,
        "w_max": 500,
        "base": 2.90,
        "per_g": 0.0247,
        "volumetric": False,
    },
    {
        "tier_key": "budget",
        "short_label": "经济件",
        "label": "OGL Budget（经济件）",
        "value_min": 0.01,
        "value_max": 135.0,
        "w_min": 501,
        "w_max": 35000,
        "base": 22.25,
        "per_g": 0.0164,
        "volumetric": False,
    },
    {
        "tier_key": "small",
        "short_label": "小件",
        "label": "OGL Small（小件）",
        "value_min": 135.01,
        "value_max": 635.0,
        "w_min": 1,
        "w_max": 2000,
        "base": 15.48,
        "per_g": 0.0242,
        "volumetric": False,
    },
    {
        "tier_key": "big",
        "short_label": "大件",
        "label": "OGL Big（大件 · 计抛重）",
        "value_min": 135.01,
        "value_max": 635.0,
        "w_min": 2001,
        "w_max": 35000,
        "base": 34.82,
        "per_g": 0.0164,
        "volumetric": True,
    },
    {
        "tier_key": "premium_small",
        "short_label": "高值小件",
        "label": "OGL Premium Small（高客单小件）",
        "value_min": 635.01,
        "value_max": 22525.0,
        "w_min": 1,
        "w_max": 5000,
        "base": 21.28,
        "per_g": 0.0242,
        "volumetric": False,
    },
    {
        "tier_key": "premium_big",
        "short_label": "高值大件",
        "label": "OGL Premium Big（高客单大件 · 计抛重）",
        "value_min": 635.01,
        "value_max": 22525.0,
        "w_min": 5001,
        "w_max": 35000,
        "base": 59.97,
        "per_g": 0.0222,
        "volumetric": True,
    },
)


def _r2(val: float) -> float:
    """与前端 JS Math.round((val + EPSILON) * 100) / 100 一致的两位小数四舍五入。"""
    out = math.floor(float(val) * 100.0 + 0.5 + 1e-12) / 100.0
    return 0.0 if out == 0 else out


def _r6(val: float) -> float:
    out = math.floor(float(val) * 1_000_000.0 + 0.5 + 1e-12) / 1_000_000.0
    return 0.0 if out == 0 else out


def _ceil_cent(val: float) -> float:
    """按分向上取整，与 vat-engine.js ceilCent 严格一致。"""
    out = math.ceil(float(val) * 100.0 - 1e-9) / 100.0
    return 0.0 if out == 0 else out


def _next_step_links() -> dict[str, str]:
    return {
        "free_trial_workbench": WORKBENCH_URL,
        "free_trial_note": "免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架",
        "web_calculator": VAT_CHECK_URL,
        "web_calculator_note": "免登录 22% 税改 + ¥135 运费断崖算账器",
    }


def compute_ogl(
    sale_price: float,
    weight_g: float,
    length_cm: float = 0.0,
    width_cm: float = 0.0,
    height_cm: float = 0.0,
) -> dict[str, Any]:
    vol_g = (
        (length_cm * width_cm * height_cm) / 12.0
        if (length_cm > 0 and width_cm > 0 and height_cm > 0)
        else 0.0
    )
    max_side = max(length_cm, width_cm, height_cm)
    sum_sides = length_cm + width_cm + height_cm
    size_over = max_side > 200.0 or sum_sides > 200.0
    if size_over or sale_price <= 0 or weight_g <= 0:
        return {
            "matched": False,
            "tier": None,
            "tier_key": None,
            "tier_label": "超限或参数无效",
            "freight_cny": None,
            "charge_g": _r2(weight_g),
            "vol_g": round(vol_g, 1),
            "volumetric_triggered": False,
            "size_over": size_over,
            "sum_sides_cm": round(sum_sides, 1),
        }
    tier = next(
        (
            t
            for t in OGL_TIERS
            if t["value_min"] <= sale_price <= t["value_max"]
            and t["w_min"] <= weight_g <= t["w_max"]
        ),
        None,
    )
    if not tier:
        return {
            "matched": False,
            "tier": None,
            "tier_key": None,
            "tier_label": "超出OGL名义货值/重量区间",
            "freight_cny": None,
            "charge_g": _r2(weight_g),
            "vol_g": round(vol_g, 1),
            "volumetric_triggered": False,
            "size_over": False,
            "sum_sides_cm": round(sum_sides, 1),
        }
    charge_g = max(weight_g, vol_g) if (tier["volumetric"] and vol_g > 0) else weight_g
    freight = _r2(tier["base"] + tier["per_g"] * charge_g)
    return {
        "matched": True,
        "tier": tier["label"],
        "tier_key": tier["tier_key"],
        "tier_label": tier["short_label"],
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
    return _r2(fee_rub / fx)


def _solve_price_for_fixed_and_rate(
    *,
    base_fixed_cny: float,
    deduction_rate: float,
    target_profit_cny: float,
    vmin: float,
    vmax: float,
    fx: float,
    include_elec_fee: bool,
) -> float | None:
    """在单一 OGL 档位 [vmin, vmax] 内求满足净利 >= target_profit_cny 的最低可行售价。"""
    if deduction_rate >= 0.95:
        return None
    if not include_elec_fee:
        req = _ceil_cent((base_fixed_cny + target_profit_cny) / (1.0 - deduction_rate))
        if req <= vmax:
            return _r2(max(req, vmin))
        return None

    # 电子服务费为分段单调函数：
    # 段 A（p <= 750/fx）：固定 15/fx
    # 段 B（750/fx < p < 10000/fx）：2% * p
    # 段 C（p >= 10000/fx）：固定 200/fx
    min_elec = _r2(15.0 / fx)
    max_elec = _r2(200.0 / fx)
    low_break = 750.0 / fx
    high_break = 10000.0 / fx

    candidates: list[float] = []
    req_a = _ceil_cent((base_fixed_cny + target_profit_cny + min_elec) / (1.0 - deduction_rate))
    if req_a <= low_break + 0.01:
        candidates.append(max(req_a, vmin))
    if deduction_rate + 0.02 < 0.95:
        req_b = _ceil_cent((base_fixed_cny + target_profit_cny) / (1.0 - deduction_rate - 0.02))
        if req_b >= low_break - 0.01 and req_b <= high_break + 0.01:
            candidates.append(max(req_b, vmin))
    req_c = _ceil_cent((base_fixed_cny + target_profit_cny + max_elec) / (1.0 - deduction_rate))
    if req_c >= high_break - 0.01:
        candidates.append(max(req_c, vmin))

    # 兜底：若分段边界处恰好落入下一段，直接补入边界检查
    for cand in sorted(set(_r2(c) for c in candidates if vmin <= _r2(c) <= vmax)):
        elec = compute_elec_fee_cny(cand, fx)
        net = cand - cand * deduction_rate - base_fixed_cny - elec
        if net >= target_profit_cny - 0.01:
            return cand
        # 微调补齐分位舍入差
        adj = _r2(_ceil_cent((base_fixed_cny + target_profit_cny + elec) / (1.0 - deduction_rate)))
        if vmin <= adj <= vmax:
            return adj
    return None


def solve_tier_price(
    *,
    purchase_cny: float,
    domestic_cny: float,
    weight_g: float,
    deduction_rate: float,
    target_profit_cny: float = 0.0,
    length_cm: float = 0.0,
    width_cm: float = 0.0,
    height_cm: float = 0.0,
    fx_rub_per_cny: float = 12.32,
    include_elec_fee: bool = False,
    manual_freight_cny: float | None = None,
    min_price_cny: float = 0.01,
) -> dict[str, Any]:
    """按 OGL 官方 6 档逐档求解最低可行保本/目标价，与 vat-engine.js solveTierPrice 误差 0.00。"""
    if deduction_rate >= 0.95:
        return {"feasible": False, "price_cny": None, "freight_cny": None, "tier_label": None}

    if manual_freight_cny is not None:
        base_fixed = purchase_cny + domestic_cny + float(manual_freight_cny)
        price = _solve_price_for_fixed_and_rate(
            base_fixed_cny=base_fixed,
            deduction_rate=deduction_rate,
            target_profit_cny=target_profit_cny,
            vmin=max(0.01, min_price_cny),
            vmax=1_000_000.0,
            fx=max(1.0, fx_rub_per_cny),
            include_elec_fee=include_elec_fee,
        )
        if price is None:
            return {"feasible": False, "price_cny": None, "freight_cny": _r2(manual_freight_cny), "tier_label": "手动运费"}
        return {
            "feasible": True,
            "price_cny": price,
            "freight_cny": _r2(manual_freight_cny),
            "tier_label": "手动运费",
            "tier": "手动运费",
        }

    for row in OGL_TIERS:
        if weight_g < row["w_min"] or weight_g > row["w_max"]:
            continue
        vmin = max(float(row["value_min"]), float(min_price_cny))
        vmax = float(row["value_max"])
        if vmin > vmax:
            continue
        sample = compute_ogl(float(row["value_min"]), weight_g, length_cm, width_cm, height_cm)
        if not sample["matched"] or sample["freight_cny"] is None:
            continue
        freight = float(sample["freight_cny"])
        base_fixed = purchase_cny + domestic_cny + freight
        chosen = _solve_price_for_fixed_and_rate(
            base_fixed_cny=base_fixed,
            deduction_rate=deduction_rate,
            target_profit_cny=target_profit_cny,
            vmin=vmin,
            vmax=vmax,
            fx=max(1.0, fx_rub_per_cny),
            include_elec_fee=include_elec_fee,
        )
        if chosen is not None:
            return {
                "feasible": True,
                "price_cny": chosen,
                "freight_cny": freight,
                "tier_key": sample["tier_key"],
                "tier_label": sample["tier_label"],
                "tier": sample["tier"],
            }
    return {"feasible": False, "price_cny": None, "freight_cny": None, "tier_label": None, "tier": None}


def _evaluate_price_point(
    *,
    price_cny: float,
    purchase_cny: float,
    domestic_cny: float,
    weight_g: float,
    length_cm: float,
    width_cm: float,
    height_cm: float,
    comm_rate: float,
    other_rate: float,
    ad_drr_rate: float,
    vat_share: float,
    vat_return_drag_ratio: float,
    fx: float,
    include_elec_fee: bool,
    manual_freight_cny: float | None,
) -> dict[str, Any]:
    ogl = compute_ogl(price_cny, weight_g, length_cm, width_cm, height_cm)
    freight = (
        _r2(manual_freight_cny)
        if manual_freight_cny is not None
        else (float(ogl["freight_cny"]) if ogl["matched"] and ogl["freight_cny"] is not None else 0.0)
    )
    elec_fee = compute_elec_fee_cny(price_cny, fx) if include_elec_fee else 0.0
    comm_cny = _r2(price_cny * comm_rate)
    other_cny = _r2(price_cny * other_rate)
    vat_cny = _r2(price_cny * vat_share)
    vat_return_drag_cny = _r2(price_cny * vat_return_drag_ratio) if vat_return_drag_ratio > 0 else 0.0
    ad_cny = _r2(price_cny * ad_drr_rate)
    fixed_cost = _r2(purchase_cny + domestic_cny + freight)
    nat_profit = _r2(price_cny - comm_cny - other_cny - elec_fee - vat_cny - vat_return_drag_cny - fixed_cost)
    ad_profit = _r2(nat_profit - ad_cny)
    return {
        "price_cny": _r2(price_cny),
        "ogl": ogl,
        "freight_cny": freight if (manual_freight_cny is not None or ogl["matched"]) else None,
        "elec_fee_cny": elec_fee,
        "commission_cny": comm_cny,
        "other_fee_cny": other_cny,
        "vat_cny": vat_cny,
        "vat_return_drag_cny": vat_return_drag_cny,
        "ad_cost_cny": ad_cny,
        "fixed_cost_cny": fixed_cost,
        "natural_net_profit_cny": nat_profit,
        "natural_margin_pct": _r2((nat_profit / price_cny) * 100.0) if price_cny > 0 else 0.0,
        "ad_net_profit_cny": ad_profit,
        "ad_margin_pct": _r2((ad_profit / price_cny) * 100.0) if price_cny > 0 else 0.0,
    }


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
    ad_drr_pct: float = 0.0,
    post_customs_return_rate_pct: float = 0.0,
    include_elec_fee: bool = True,
) -> dict[str, Any]:
    if purchase_cny <= 0:
        raise ValueError("purchase_cny 必须大于 0")
    if domestic_cny < 0:
        raise ValueError("domestic_cny 不能为负数")
    if sale_price_cny <= 0 and target_cost_margin_pct is None:
        raise ValueError("sale_price_cny 必须大于 0")
    if weight_g <= 0 or weight_g > 35000:
        raise ValueError("weight_g 必须在 1 到 35000 克之间")
    if ad_drr_pct < 0 or ad_drr_pct >= 95:
        raise ValueError("ad_drr_pct 必须在 0 到 95 之间")
    if post_customs_return_rate_pct < 0 or post_customs_return_rate_pct > MAX_POST_CUSTOMS_RETURN_RATE_PCT:
        raise ValueError(f"post_customs_return_rate_pct 必须在 0 到 {int(MAX_POST_CUSTOMS_RETURN_RATE_PCT)} 之间")
    if vat_2027_pct < 0 or vat_2027_pct > 50:
        raise ValueError("vat_2027_pct 必须在 0 到 50 之间")

    comm_rate = float(commission_pct) / 100.0
    other_rate = (float(acquiring_pct) + float(contract_pct) + float(extra_pct)) / 100.0
    pct_no_elec = comm_rate + other_rate
    ad_drr_rate = float(ad_drr_pct) / 100.0
    fx = max(1.0, float(fx_rub_per_cny))
    eur_cny = max(1.0, float(eur_to_cny))
    sale_price = float(sale_price_cny)

    if target_cost_margin_pct is not None and pct_no_elec < 0.95:
        est = max(
            10.0,
            (purchase_cny + domestic_cny + 15.0)
            * (1.0 + target_cost_margin_pct / 100.0)
            / max(0.1, 1.0 - pct_no_elec - (0.02 if include_elec_fee else 0.0)),
        )
        for _ in range(8):
            if manual_freight_cny is None:
                ogl_tmp = compute_ogl(est, weight_g, length_cm, width_cm, height_cm)
                fr = ogl_tmp["freight_cny"] if ogl_tmp["freight_cny"] is not None else 15.0
            else:
                fr = manual_freight_cny
            elec = compute_elec_fee_cny(est, fx) if include_elec_fee else 0.0
            fixed = purchase_cny + domestic_cny + fr
            nxt = (fixed * (1.0 + target_cost_margin_pct / 100.0) + elec) / max(0.05, 1.0 - pct_no_elec)
            if abs(nxt - est) < 0.02:
                est = nxt
                break
            est = nxt
        sale_price = _r2(est)

    vat_rate = max(0.0, float(vat_2027_pct)) / 100.0
    vat_share = vat_rate / (1.0 + vat_rate) if vat_rate > 0 else 0.0
    ret_rate = float(post_customs_return_rate_pct) / 100.0
    vat_return_drag_ratio = (ret_rate / (1.0 - ret_rate)) * vat_share if (ret_rate > 0 and vat_share > 0) else 0.0

    # 2026（未征 22% 增值税）当前售价明细
    cur_2026 = _evaluate_price_point(
        price_cny=sale_price,
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        comm_rate=comm_rate,
        other_rate=other_rate,
        ad_drr_rate=ad_drr_rate,
        vat_share=0.0,
        vat_return_drag_ratio=0.0,
        fx=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    # 2027（含 22% 增值税 + 清关后退货不退税损耗）当前售价明细
    cur_2027 = _evaluate_price_point(
        price_cny=sale_price,
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        comm_rate=comm_rate,
        other_rate=other_rate,
        ad_drr_rate=ad_drr_rate,
        vat_share=vat_share,
        vat_return_drag_ratio=vat_return_drag_ratio,
        fx=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )

    ogl = cur_2026["ogl"]
    freight = cur_2026["freight_cny"] or 0.0
    fixed_cost = cur_2026["fixed_cost_cny"]
    elec_fee = cur_2026["elec_fee_cny"]
    comm_fee = cur_2026["commission_cny"]
    acq_contract_fee = _r2(sale_price * ((acquiring_pct + contract_pct) / 100.0))
    extra_fee = _r2(sale_price * (extra_pct / 100.0))
    total_cost_2026 = _r2(fixed_cost + elec_fee + comm_fee + cur_2026["other_fee_cny"])
    profit_2026 = cur_2026["natural_net_profit_cny"]
    profit_2026_ad = cur_2026["ad_net_profit_cny"]

    # 6 档逐档反推保本价与保原利建议价（修复跨 ¥135 / ¥635 运费档未联动重算缺陷）
    be_2026_nat = solve_tier_price(
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        deduction_rate=pct_no_elec,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        fx_rub_per_cny=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    be_2026_ad = solve_tier_price(
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        deduction_rate=pct_no_elec + ad_drr_rate,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        fx_rub_per_cny=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    deduction_2027_nat = pct_no_elec + vat_share + vat_return_drag_ratio
    deduction_2027_ad = deduction_2027_nat + ad_drr_rate

    be_2027_nat = solve_tier_price(
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        deduction_rate=deduction_2027_nat,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        fx_rub_per_cny=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    be_2027_ad = solve_tier_price(
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        deduction_rate=deduction_2027_ad,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        fx_rub_per_cny=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    keep_2027_nat = solve_tier_price(
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        deduction_rate=deduction_2027_nat,
        target_profit_cny=max(0.0, profit_2026),
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        fx_rub_per_cny=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    keep_2027_ad = solve_tier_price(
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        deduction_rate=deduction_2027_ad,
        target_profit_cny=max(0.0, profit_2026_ad),
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        fx_rub_per_cny=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )

    breakeven_2026 = be_2026_nat["price_cny"] or 0.0
    breakeven_2027 = be_2027_nat["price_cny"] or 0.0
    breakeven_2027_ad = be_2027_ad["price_cny"] or 0.0
    suggest_price_2027 = keep_2027_nat["price_cny"] or 0.0
    suggest_price_2027_ad = keep_2027_ad["price_cny"] or 0.0
    hike_pct = (
        ((suggest_price_2027 - sale_price) / sale_price * 100.0)
        if (sale_price > 0 and suggest_price_2027 > sale_price)
        else 0.0
    )

    # ¥135 OGL 运费断崖分析（按 2027 含税口径比对 ¥135.00 vs ¥135.01）
    at_135 = _evaluate_price_point(
        price_cny=OGL_CLIFF_PRICE_CNY,
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        comm_rate=comm_rate,
        other_rate=other_rate,
        ad_drr_rate=ad_drr_rate,
        vat_share=vat_share,
        vat_return_drag_ratio=vat_return_drag_ratio,
        fx=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    above_135 = _evaluate_price_point(
        price_cny=135.01,
        purchase_cny=purchase_cny,
        domestic_cny=domestic_cny,
        weight_g=weight_g,
        length_cm=length_cm,
        width_cm=width_cm,
        height_cm=height_cm,
        comm_rate=comm_rate,
        other_rate=other_rate,
        ad_drr_rate=ad_drr_rate,
        vat_share=vat_share,
        vat_return_drag_ratio=vat_return_drag_ratio,
        fx=fx,
        include_elec_fee=include_elec_fee,
        manual_freight_cny=manual_freight_cny,
    )
    f135 = at_135["freight_cny"]
    f135_up = above_135["freight_cny"]
    freight_jump = _r2(f135_up - f135) if (f135 is not None and f135_up is not None) else 0.0
    has_cliff_jump = manual_freight_cny is None and freight_jump > 0.01

    escape_price_cny: float | None = None
    if has_cliff_jump and f135_up is not None:
        if not include_elec_fee:
            active_keep = max(0.05, 1.0 - deduction_2027_nat)
            raw_escape = (at_135["natural_net_profit_cny"] + purchase_cny + domestic_cny + f135_up) / active_keep
            escape_price_cny = _r2(max(135.01, _ceil_cent(raw_escape)))
        else:
            esc_solved = solve_tier_price(
                purchase_cny=purchase_cny,
                domestic_cny=domestic_cny,
                weight_g=weight_g,
                deduction_rate=deduction_2027_nat,
                target_profit_cny=at_135["natural_net_profit_cny"],
                length_cm=length_cm,
                width_cm=width_cm,
                height_cm=height_cm,
                fx_rub_per_cny=fx,
                include_elec_fee=True,
                min_price_cny=135.01,
            )
            escape_price_cny = esc_solved["price_cny"]

    in_cliff_trap = bool(
        has_cliff_jump
        and sale_price > OGL_CLIFF_PRICE_CNY
        and cur_2027["natural_net_profit_cny"] <= at_135["natural_net_profit_cny"]
    )
    profit_delta_vs_135 = _r2(cur_2027["natural_net_profit_cny"] - at_135["natural_net_profit_cny"])
    less_profit_than_135_cny = _r2(abs(profit_delta_vs_135)) if profit_delta_vs_135 < 0 else 0.0

    if in_cliff_trap and escape_price_cny is not None:
        cliff_msg = (
            f"高危预警：售价 ¥{sale_price:.2f} 跨过 ¥135 OGL 运费断崖（{at_135['ogl']['tier_label']} ¥{f135:.2f} -> "
            f"{above_135['ogl']['tier_label']} ¥{f135_up:.2f}，运费骤增 +¥{freight_jump:.2f}），"
            f"2027 税后自然单净利反比守住 ¥135.00 少赚 ¥{less_profit_than_135_cny:.2f}（越涨越亏死区）。"
            f"双策略建议：① 守住 ¥135.00 不跨线；② 或直接越过死区定价至 ¥{escape_price_cny:.2f} 以上。"
        )
    elif has_cliff_jump and sale_price > OGL_CLIFF_PRICE_CNY and escape_price_cny is not None:
        cliff_msg = (
            f"已越过 ¥135 OGL 运费断崖死区（逃离价 ¥{escape_price_cny:.2f}），当前售价 ¥{sale_price:.2f} "
            f"税后自然单净利高于 ¥135.00（+¥{profit_delta_vs_135:.2f}/单）。"
        )
    elif has_cliff_jump and escape_price_cny is not None:
        cliff_msg = (
            f"提示：当前重量 {int(round(weight_g))}g 在 ¥135 处存在 OGL 运费断崖（¥{f135:.2f} -> ¥{f135_up:.2f}，"
            f"+¥{freight_jump:.2f}）；当前售价 ¥{sale_price:.2f} 处于安全带，如计划涨破 ¥135.00，需至少定至 ¥{escape_price_cny:.2f} 以上才不倒亏。"
        )
    else:
        cliff_msg = f"当前重量 {int(round(weight_g))}g 在 ¥135 档位切换无正向运费骤增。"

    cliff_strategies = (
        [
            f"策略 A（守安全带）：将售价稳守在 ¥135.00 以内，锁定低档运费 ¥{f135:.2f}，2027 税后自然单净利 ¥{at_135['natural_net_profit_cny']:.2f}/单。",
            f"策略 B（越过死区）：若必须跨过 ¥135 档位，直接将目标价定在 ¥{escape_price_cny:.2f} 以上（单轮涨幅 <= 9.5% 分步护绿标上调）。",
        ]
        if (has_cliff_jump and escape_price_cny is not None)
        else ["当前重量无 ¥135 正向跳档断崖，按正常毛利与护绿标步长调价即可。"]
    )

    # 200 欧元（约 ¥1,550）计税分界与叠加关税（35%–40%）告警
    eur_value = sale_price / eur_cny
    threshold_cny = _r2(EUR_200_THRESHOLD_EUR * eur_cny)
    over_200_eur = bool(eur_value > EUR_200_THRESHOLD_EUR)
    near_1550_cny = bool(not over_200_eur and sale_price > EUR_200_REF_CNY)
    if over_200_eur:
        eur200_headline = "高危提醒：超过 200 欧元（约 ¥1,550）按清关日计税，且叠加进口关税后买家结账综合税费实测达 35%–40%"
        eur200_msg = (
            f"当前售价 ¥{sale_price:.2f}（约 €{eur_value:.2f}）已超 200 欧元分界线：按清关日计税（跨年发运此刻出单即进入 22% 增值税窗口），"
            "且超 200 欧元同时叠加进口关税，买家结账综合税费实测高达 35%–40%，会严重压制转化率并抬高拒收退货风险。"
        )
    elif near_1550_cny:
        eur200_headline = "临近 200 欧元（约 ¥1,550）汇率敏感临界区"
        eur200_msg = (
            f"当前售价 ¥{sale_price:.2f} 已高于参考线 ¥1,550（按当前汇率 1 EUR = ¥{eur_cny:.2f} 折合 €{eur_value:.2f}），"
            "汇率稍有波动即触发超 200 欧按清关日计税及 35%–40% 叠加综合税费，建议压在 ¥1,550 安全线以内或提前按高税重核。"
        )
    else:
        eur200_headline = "200 欧元以内（约 ¥1,550）按下单日计税"
        eur200_msg = (
            "200 欧元以内（约 ¥1,550）按下单日计税，不触发超额进口关税；"
            "若后续涨价超过 200 欧元将切换为按清关日计税，且叠加进口关税后买家结账综合税费实测达 35%–40%。"
        )

    margin_erosion_pct = _r2(vat_return_drag_ratio * 100.0)
    return_vat_note = (
        f"清关后退货率 {post_customs_return_rate_pct:.1f}% 不退 {vat_2027_pct:.0f}% 进口增值税："
        f"每成交 1 单有效单额外吃掉约 {margin_erosion_pct:.2f}% 净利率（-¥{cur_2027['vat_return_drag_cny']:.2f}/单）；"
        "仅算清关后退货，不含未发货取消单。"
        if post_customs_return_rate_pct > 0
        else "仅算清关后退货，不含未发货取消单；5%–10% 清关后退货率约额外吃掉 1%–2% 净利率。"
    )

    return {
        "sale_price_cny": _r2(sale_price),
        "sale_price_rub": round(sale_price * fx),
        "eur_value": _r2(eur_value),
        "eur_200_threshold_status": "under_or_equal_200_eur" if not over_200_eur else "over_200_eur_duty_applies",
        "eur200_tax_timing": {
            "threshold_eur": EUR_200_THRESHOLD_EUR,
            "threshold_cny": threshold_cny,
            "reference_threshold_cny": EUR_200_REF_CNY,
            "eur_value": _r2(eur_value),
            "exceeds_200_eur": over_200_eur,
            "near_1550_cny_boundary": near_1550_cny,
            "tax_basis": "clearance_date" if over_200_eur else "order_date",
            "duty_stacking_warning": over_200_eur,
            "combined_checkout_tax_pct_range": "35%-40%" if over_200_eur else f"{int(round(vat_2027_pct))}%",
            "severity": "danger" if over_200_eur else ("warn" if near_1550_cny else "info"),
            "headline": eur200_headline,
            "message": eur200_msg,
        },
        "ogl": ogl,
        "costs_2026_cny": {
            "purchase": _r2(purchase_cny),
            "domestic": _r2(domestic_cny),
            "freight": _r2(freight),
            "elec_service_fee": _r2(elec_fee),
            "commission": _r2(comm_fee),
            "acquiring_and_contract": acq_contract_fee,
            "extra": extra_fee,
            "ad_cost": cur_2026["ad_cost_cny"],
            "total": total_cost_2026,
        },
        "profit_2026_cny": profit_2026,
        "profit_2026_ad_cny": profit_2026_ad,
        "cost_margin_2026_pct": _r2((profit_2026 / fixed_cost * 100.0) if fixed_cost > 0 else 0.0),
        "sale_margin_2026_pct": cur_2026["natural_margin_pct"],
        "breakeven_2026_cny": breakeven_2026,
        "breakeven_2026_ad_cny": be_2026_ad["price_cny"] or 0.0,
        "vat_2027": {
            "vat_rate_pct": _r2(vat_2027_pct),
            "effective_price_share_pct": _r2(vat_share * 100.0),
            "vat_cost_at_current_price_cny": cur_2027["vat_cny"],
            "post_customs_return_rate_pct": _r2(post_customs_return_rate_pct),
            "vat_return_drag_ratio": _r6(vat_return_drag_ratio),
            "vat_return_drag_cny": cur_2027["vat_return_drag_cny"],
            "return_vat_margin_erosion_pct": margin_erosion_pct,
            "return_vat_note": return_vat_note,
            "profit_if_no_hike_cny": cur_2027["natural_net_profit_cny"],
            "profit_if_no_hike_ad_cny": cur_2027["ad_net_profit_cny"],
            "margin_if_no_hike_pct": cur_2027["natural_margin_pct"],
            "margin_if_no_hike_ad_pct": cur_2027["ad_margin_pct"],
            "breakeven_2027_cny": breakeven_2027,
            "breakeven_2027_rub": round(breakeven_2027 * fx),
            "breakeven_2027_tier": be_2027_nat.get("tier_label"),
            "breakeven_2027_ad_cny": breakeven_2027_ad,
            "breakeven_2027_ad_rub": round(breakeven_2027_ad * fx),
            "suggest_price_keep_profit_cny": suggest_price_2027,
            "suggest_price_keep_profit_rub": round(suggest_price_2027 * fx),
            "suggest_price_keep_profit_tier": keep_2027_nat.get("tier_label"),
            "suggest_price_keep_profit_ad_cny": suggest_price_2027_ad,
            "required_hike_pct": _r2(hike_pct),
            "green_badge_safe_steps": max(1, math.ceil(hike_pct / 9.5)) if hike_pct > 0 else 0,
        },
        "ad_comparison": {
            "ad_drr_pct": _r2(ad_drr_pct),
            "ad_cost_at_current_price_cny": cur_2027["ad_cost_cny"],
            "natural": {
                "profit_2026_cny": profit_2026,
                "profit_2027_no_hike_cny": cur_2027["natural_net_profit_cny"],
                "breakeven_2026_cny": breakeven_2026,
                "breakeven_2027_cny": breakeven_2027,
            },
            "ad_order": {
                "profit_2026_cny": profit_2026_ad,
                "profit_2027_no_hike_cny": cur_2027["ad_net_profit_cny"],
                "breakeven_2026_cny": be_2026_ad["price_cny"] or 0.0,
                "breakeven_2027_cny": breakeven_2027_ad,
            },
        },
        "ogl_cliff_135": {
            "cliff_threshold_cny": OGL_CLIFF_PRICE_CNY,
            "has_cliff_jump": has_cliff_jump,
            "in_cliff_trap": in_cliff_trap,
            "severity": "danger" if in_cliff_trap else ("warn" if has_cliff_jump else "ok"),
            "tier_at_135": at_135["ogl"]["tier_label"],
            "freight_at_135_cny": f135,
            "tier_above_135": above_135["ogl"]["tier_label"],
            "freight_above_135_cny": f135_up,
            "freight_jump_cny": freight_jump,
            "profit_at_135_natural_cny": at_135["natural_net_profit_cny"],
            "profit_at_135_ad_cny": at_135["ad_net_profit_cny"],
            "profit_delta_vs_135_natural_cny": profit_delta_vs_135,
            "less_profit_than_135_cny": less_profit_than_135_cny,
            "escape_price_cny": escape_price_cny,
            "strategies": cliff_strategies,
            "message": cliff_msg,
        },
        "next_step": _next_step_links(),
    }


def calculate_hike_plan(
    *,
    current_price: float,
    target_price: float,
    max_step_pct: float = 9.5,
    weight_g: float | None = None,
    commission_pct: float = 12.0,
    vat_2027_pct: float = 22.0,
) -> dict[str, Any]:
    cur = float(current_price)
    tgt = float(target_price)
    if cur <= 0 or tgt <= 0:
        raise ValueError("current_price 和 target_price 必须大于 0")
    if weight_g is not None and (weight_g <= 0 or weight_g > 35000):
        raise ValueError("weight_g 必须在 1 到 35000 克之间")

    step_limit = min(9.9, max(1.0, float(max_step_pct)))
    if tgt <= cur:
        return {
            "current_price": _r2(cur),
            "target_price": _r2(tgt),
            "total_hike_pct": _r2((tgt - cur) / cur * 100.0),
            "max_step_pct": step_limit,
            "rounds_needed": 0,
            "steps": [],
            "cliff_135_warnings": [],
            "note": "目标价不高于现价，无需阶梯涨价。",
            "workbench_url": WORKBENCH_URL,
            "next_step": _next_step_links(),
        }

    # 若传入 weight_g，精确核算 ¥135 运费跳档幅度与估算逃离价；未传重量时按典型 300g 轻小件提醒跨 ¥135 风险
    check_w = float(weight_g) if weight_g is not None else 300.0
    ogl_135 = compute_ogl(OGL_CLIFF_PRICE_CNY, check_w)
    ogl_135_up = compute_ogl(135.01, check_w)
    f135 = ogl_135.get("freight_cny") or 0.0
    f135_up = ogl_135_up.get("freight_cny") or 0.0
    freight_jump = _r2(f135_up - f135)
    has_cliff_jump = freight_jump > 0.01
    vat_rate = max(0.0, float(vat_2027_pct)) / 100.0
    vat_share = vat_rate / (1.0 + vat_rate) if vat_rate > 0 else 0.0
    keep_ratio = max(0.05, 1.0 - float(commission_pct) / 100.0 - vat_share)
    est_escape = _r2(135.0 + _ceil_cent(freight_jump / keep_ratio)) if has_cliff_jump else None

    steps: list[dict[str, Any]] = []
    cliff_warnings: list[str] = []
    price = cur
    round_no = 1
    while price < tgt - 0.01 and round_no <= 20:
        nxt = min(tgt, _r2(price * (1.0 + step_limit / 100.0)))
        pct = _r2((nxt - price) / price * 100.0)
        crosses_135 = price <= OGL_CLIFF_PRICE_CNY < nxt
        in_135_zone = bool(
            has_cliff_jump
            and est_escape is not None
            and OGL_CLIFF_PRICE_CNY < nxt < est_escape
        )
        step_item: dict[str, Any] = {
            "round": round_no,
            "from_price": _r2(price),
            "to_price": nxt,
            "step_pct": pct,
            "crosses_135_cliff": crosses_135,
            "hits_135_cliff_zone": in_135_zone,
        }
        if weight_g is not None:
            ogl_step = compute_ogl(nxt, float(weight_g))
            step_item["ogl_tier"] = ogl_step.get("tier_label")
            step_item["freight_cny"] = ogl_step.get("freight_cny")
        if in_135_zone:
            w_desc = f"{int(round(weight_g))}g" if weight_g is not None else "轻小件(≤500g)"
            tip = (
                f"第 {round_no} 轮（¥{price:.2f} -> ¥{nxt:.2f}）落入 ¥135 OGL 运费断崖死区"
                f"（{w_desc} 跨档运费跳涨 +¥{freight_jump:.2f}，逃离死区参考价约 ¥{est_escape:.2f}）："
                "建议此轮先停在 ¥135.00 稳住低档运费，待评估毛利后再跨档至逃离价以上。"
            )
            step_item["cliff_warning"] = tip
            cliff_warnings.append(tip)
        elif crosses_135 and has_cliff_jump:
            tip = (
                f"第 {round_no} 轮（¥{price:.2f} -> ¥{nxt:.2f}）跨过 ¥135.00 OGL 运费档位"
                f"（运费增加 +¥{freight_jump:.2f}），已高于估算逃离价 ¥{est_escape:.2f}，仍建议用 jlc_calc_ogl_profit 复核真实毛利。"
            )
            step_item["cliff_warning"] = tip
            cliff_warnings.append(tip)
        steps.append(step_item)
        price = nxt
        round_no += 1

    return {
        "current_price": _r2(cur),
        "target_price": _r2(tgt),
        "total_hike_pct": _r2((tgt - cur) / cur * 100.0),
        "max_step_pct": step_limit,
        "rounds_needed": len(steps),
        "weight_g": weight_g,
        "cliff_135_reference": {
            "has_cliff_jump": has_cliff_jump,
            "freight_jump_cny": freight_jump,
            "estimated_escape_price_cny": est_escape,
        },
        "cliff_135_warnings": cliff_warnings,
        "steps": steps,
        "note": "建议每轮间隔 2-3 天观察绿标与转化率，并同步锁定后台促销底价；跨 ¥135 轮次请特别核对 OGL 运费断崖。",
        "workbench_url": WORKBENCH_URL,
        "next_step": _next_step_links(),
    }


def _parse_size(raw: str) -> tuple[float, float, float]:
    parts = [p.strip() for p in str(raw or "").lower().replace("*", "x").split("x") if p.strip()]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("尺寸格式须为 长x宽x高，例如 20x20x10")
    return float(parts[0]), float(parts[1]), float(parts[2])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="极流跨境（JLCPro）本地核价与 2027 22% 税改试算工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prof = sub.add_parser("profit", help="计算 OGL 运费、毛利、¥135 断崖与 2027 22% 税改保本价")
    p_prof.add_argument("--purchase", type=float, required=True, help="采购成本（CNY）")
    p_prof.add_argument("--domestic", type=float, default=3.0, help="国内运费+贴单费（CNY）")
    p_prof.add_argument("--sale", type=float, default=100.0, help="当前售价（CNY）")
    p_prof.add_argument("--target-margin", type=float, default=None, help="目标成本利润率（%），填写后自动反推售价")
    p_prof.add_argument("--weight", type=float, default=300.0, help="包装实重（g）")
    p_prof.add_argument("--size", type=_parse_size, default=(20.0, 20.0, 10.0), help="长x宽x高（cm），默认 20x20x10")
    p_prof.add_argument("--commission", type=float, default=12.0, help="平台类目佣金（%）")
    p_prof.add_argument("--acquiring", type=float, default=1.75, help="收单费率（%）")
    p_prof.add_argument("--contract", type=float, default=0.33, help="运输合同费（%）")
    p_prof.add_argument("--extra", type=float, default=2.0, help="其他杂费比例（%）")
    p_prof.add_argument("--ad-drr", type=float, default=0.0, help="广告费率 DRR（%，默认 0）")
    p_prof.add_argument("--return-rate", type=float, default=0.0, help="清关后退货率（%，0-50，默认 0）")
    p_prof.add_argument("--fx", type=float, default=12.32, help="1 CNY 兑 RUB 汇率")
    p_prof.add_argument("--vat", type=float, default=22.0, help="2027 增值税率（%）")
    p_prof.add_argument("--eur-cny", type=float, default=7.85, help="1 EUR 兑 CNY 汇率")
    p_prof.add_argument("--manual-freight", type=float, default=None, help="手动指定头程运费（CNY）")

    p_hike = sub.add_parser("hike-plan", help="生成单轮不超过 9.5% 的护绿标阶梯涨价计划")
    p_hike.add_argument("--current", type=float, required=True, help="当前售价")
    p_hike.add_argument("--target", type=float, required=True, help="目标售价")
    p_hike.add_argument("--max-step-pct", type=float, default=9.5, help="单轮最大涨幅（%，默认 9.5）")
    p_hike.add_argument("--weight", type=float, default=None, help="可选：包装实重（g），用于精准标注 ¥135 运费断崖")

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
            ad_drr_pct=args.ad_drr,
            post_customs_return_rate_pct=args.return_rate,
        )
    else:
        res = calculate_hike_plan(
            current_price=args.current,
            target_price=args.target,
            max_step_pct=args.max_step_pct,
            weight_g=args.weight,
        )

    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
