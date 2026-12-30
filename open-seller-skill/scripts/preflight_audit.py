#!/usr/bin/env python3
"""极流跨境（JLCPro）Ozon / Wildberries 上架前 7 维静态避雷体检脚本（纯 Python 标准库离线运行）。

零第三方依赖、零网络请求、零云端数据库访问，仅做公开合规规则与定价红线静态排查。
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from jlc_calc import EUR_200_REF_CNY, OGL_CLIFF_PRICE_CNY, VAT_CHECK_URL, WORKBENCH_URL, compute_ogl  # noqa: E402

_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")
_CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_WEIGHT_IN_TEXT_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(кг|kg|гр|г|g|千克|公斤|克)(?![A-Za-zА-Яа-яЁё])", re.IGNORECASE)
_QTY_IN_TEXT_RE = re.compile(r"(\d+)\s*(шт|рулон|пар|упак|pcs|pack|个|件|卷|支|盒|双)(?![A-Za-zА-Яа-яЁё])", re.IGNORECASE)

_PROHIBITED_TERMS: tuple[str, ...] = (
    "электрошокер",
    "оружие",
    "боевой нож",
    "взрывчат",
    "патрон",
    "наркотик",
    "вейп",
    "электронная сигарета",
    "рецептурн",
    "алкоголь",
    "табак",
    "replica",
    "counterfeit",
    "仿牌",
    "高仿",
    "违禁品",
    "电子烟",
    "处方药",
    "电击器",
    "管制刀具",
)

_MARKETING_SPAM_TERMS: tuple[str, ...] = (
    "лучший",
    "самый лучший",
    "хит продаж",
    "топ продаж",
    "акция",
    "скидка",
    "распродажа",
    "бесплатно",
    "подарок",
    "гарантия лучшей цены",
    "№1",
    "hot sale",
    "best seller",
    "free shipping",
    "discount",
    "100% original",
    "爆款",
    "全网最低",
    "买一送一",
    "包邮",
    "特价",
    "清仓",
)

_TRADEMARK_RISK_TERMS: tuple[str, ...] = (
    "apple",
    "iphone",
    "airpods",
    "samsung",
    "nike",
    "adidas",
    "gucci",
    "louis vuitton",
    "chanel",
    "disney",
    "marvel",
    "lego",
    "dyson",
    "sony",
    "xiaomi",
)

_GEMSTONE_RISK_TERMS: tuple[str, ...] = (
    "бриллиант",
    "алмаз",
    "золото 585",
    "платина",
    "изумруд",
    "рубин",
    "сапфир",
    "diamond",
    "24k gold",
    "钻石",
    "足金",
    "翡翠",
    "宝石",
)

_CHESTNY_ZNAK_TERMS: tuple[str, ...] = (
    "одежда",
    "футболка",
    "куртка",
    "платье",
    "брюки",
    "джинсы",
    "обувь",
    "кроссовки",
    "ботинки",
    "постельное белье",
    "полотенце",
    "духи",
    "парфюм",
    "服装",
    "衣服",
    "外套",
    "连衣裙",
    "鞋",
    "球鞋",
    "床品",
    "四件套",
    "毛巾",
    "浴巾",
    "香水",
)

_EAC_RISK_TERMS: tuple[str, ...] = (
    "зарядк",
    "аккумулятор",
    "батаре",
    "лампа",
    "фен",
    "чайник",
    "электро",
    "usb",
    "игрушк",
    "детск",
    "посуда",
    "кружка",
    "термос",
    "сумка",
    "рюкзак",
    "чемодан",
    "带电",
    "充电",
    "电池",
    "电器",
    "台灯",
    "玩具",
    "儿童",
    "母婴",
    "食品接触",
    "水杯",
    "餐具",
    "保温杯",
    "箱包",
    "背包",
    "行李箱",
)

_WB_HIGH_RETURN_TERMS: tuple[str, ...] = (
    "одежда",
    "обувь",
    "платье",
    "куртка",
    "джинсы",
    "кроссовки",
    "белье",
    "купальник",
    "костюм",
    "футболка",
    "ботинки",
    "服装",
    "鞋",
    "靴",
    "连衣裙",
    "内衣",
    "泳衣",
    "服饰",
)

_WB_FRAGILE_BULKY_TERMS: tuple[str, ...] = (
    "стекло",
    "стеклян",
    "керамик",
    "фарфор",
    "зеркал",
    "ваза",
    "крупногабарит",
    "玻璃",
    "陶瓷",
    "镜子",
    "易碎",
    "大件",
    "家具",
)


def _match_terms(text_lower: str, terms: tuple[str, ...]) -> list[str]:
    hits: list[str] = []
    for term in terms:
        if term.isascii():
            if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", text_lower):
                hits.append(term)
        elif term in text_lower:
            hits.append(term)
    return hits


def preflight_listing_check(
    *,
    title: str,
    description: str = "",
    platform: str = "both",
    sale_price_cny: float | None = None,
    weight_g: float | None = None,
    length_cm: float | None = None,
    width_cm: float | None = None,
    height_cm: float | None = None,
    category_hint: str = "",
    rich_content_json: str = "",
) -> dict[str, Any]:
    title_str = str(title or "").strip()
    if not title_str:
        raise ValueError("title 不能为空")
    desc_str = str(description or "").strip()
    cat_str = str(category_hint or "").strip()
    plat = str(platform or "both").strip().lower()
    if plat not in ("ozon", "wildberries", "both"):
        raise ValueError("platform 仅支持 ozon / wildberries / both")

    findings: list[dict[str, Any]] = []
    suggestions: list[str] = []

    def add_finding(dimension: str, code: str, severity: str, message: str, evidence: str = "", fix: str = "") -> None:
        findings.append(
            {
                "dimension": dimension,
                "code": code,
                "severity": severity,
                "message": message,
                "evidence": evidence,
            }
        )
        if fix and fix not in suggestions:
            suggestions.append(fix)

    # 维度 1：中文/日韩字符残留 & 俄语可读性检查
    title_cjk = _CJK_RE.findall(title_str)
    desc_cjk = _CJK_RE.findall(desc_str)
    if title_cjk:
        add_finding(
            "language_readability",
            "CJK_IN_TITLE",
            "block",
            "标题含中文或日韩字符残留，俄区平台上架极易直接拒审。",
            "".join(title_cjk[:12]),
            "将标题完整改写为自然俄语西里尔描述，彻底清除中文与日韩字符。",
        )
    if desc_cjk:
        add_finding(
            "language_readability",
            "CJK_IN_DESCRIPTION",
            "block",
            "详情描述含中文或日韩字符残留，易触发平台审驳或买家差评。",
            "".join(desc_cjk[:12]),
            "清除详情描述中的所有中文/日韩字符，统一改为自然俄语。",
        )
    cyr_count = len(_CYRILLIC_RE.findall(title_str))
    lat_count = len(_LATIN_RE.findall(title_str))
    total_alpha = cyr_count + lat_count
    cyr_ratio = (cyr_count / total_alpha) if total_alpha > 0 else 0.0
    if cyr_count == 0 and not title_cjk:
        add_finding(
            "language_readability",
            "NO_CYRILLIC_IN_TITLE",
            "block" if plat in ("ozon", "both") else "warn",
            "标题未检测到任何俄语西里尔字母，Ozon 高概率触发 4180 报错且俄区搜索零曝光。",
            title_str[:60],
            "使用地道俄语西里尔关键词重写标题，去掉纯英文/拉丁堆砌。",
        )
    elif total_alpha > 0 and cyr_ratio < 0.5:
        add_finding(
            "language_readability",
            "LOW_CYRILLIC_RATIO",
            "warn",
            f"标题俄语西里尔占比偏低（{cyr_ratio * 100:.1f}%），拉丁字母过多易触发 Ozon 4180 审驳。",
            title_str[:60],
            "减少无授权英文词与型号拉丁字母，将俄语词占比提升至 70% 以上。",
        )
    if len(title_str) > 200:
        add_finding(
            "language_readability",
            "TITLE_TOO_LONG",
            "warn",
            f"标题长度为 {len(title_str)} 字符（超过 200 字符上限），可能被截断或拒审。",
            f"len={len(title_str)}",
            "精简标题至 80–150 字符，突出核心品类词 + 关键参数。",
        )

    # 维度 2：禁售品 / 营销禁词 / 商标与宝石风险词（4180 高危）
    title_lower = title_str.lower()
    full_lower = f"{title_str}\n{desc_str}\n{cat_str}".lower()

    prohibited_hits = _match_terms(full_lower, _PROHIBITED_TERMS)
    if prohibited_hits:
        add_finding(
            "compliance_4180",
            "PROHIBITED_ITEM_TERM",
            "block",
            f"检出平台禁售/高危违禁词：{', '.join(prohibited_hits[:5])}，强行上架面临下架或封店风险。",
            ", ".join(prohibited_hits[:5]),
            "核实商品是否属于跨境禁售类目；若为误用描述词请立即删除替换。",
        )

    title_spam_hits = _match_terms(title_lower, _MARKETING_SPAM_TERMS)
    desc_spam_hits = _match_terms(desc_str.lower(), _MARKETING_SPAM_TERMS)
    if title_spam_hits:
        add_finding(
            "compliance_4180",
            "MARKETING_SPAM_IN_TITLE",
            "block" if plat in ("ozon", "both") else "warn",
            f"标题包含营销夸大/促销禁词（{', '.join(title_spam_hits[:5])}），极易触发 Ozon 4180 审驳。",
            ", ".join(title_spam_hits[:5]),
            "从标题中移除“热卖/最佳/折扣/包邮/赠品”等营销词，只保留客观商品属性。",
        )
    elif desc_spam_hits:
        add_finding(
            "compliance_4180",
            "MARKETING_SPAM_IN_DESC",
            "warn",
            f"详情描述包含营销促销词（{', '.join(desc_spam_hits[:5])}），建议精简以降低审驳概率。",
            ", ".join(desc_spam_hits[:5]),
            "改用客观材质、尺寸与使用场景描述替代促销口号。",
        )

    tm_hits = _match_terms(full_lower, _TRADEMARK_RISK_TERMS)
    if tm_hits:
        add_finding(
            "compliance_4180",
            "TRADEMARK_IP_RISK",
            "warn",
            f"疑似包含知名品牌/IP 词汇（{', '.join(tm_hits[:5])}），无官方品牌授权易触发侵权下架或 4180 审驳。",
            ", ".join(tm_hits[:5]),
            "如无正式授权书，请删除品牌/IP 词（配件兼容表述也需谨慎遵守平台规范）。",
        )

    gem_hits = _match_terms(full_lower, _GEMSTONE_RISK_TERMS)
    if gem_hits:
        add_finding(
            "compliance_4180",
            "GEMSTONE_PRECIOUS_METAL_RISK",
            "warn",
            f"含贵金属/宝石类敏感词（{', '.join(gem_hits[:5])}），跨境无俄区专项质检资质极易触发禁售/4180 拒审。",
            ", ".join(gem_hits[:5]),
            "如为装饰合金/仿水晶/水钻，请改用 бижутерия / стразы / сплав 等合规词。",
        )

    # 维度 3：包装尺重与虚标异常
    if weight_g is not None:
        if weight_g <= 0:
            add_finding(
                "package_weight_dims",
                "INVALID_WEIGHT",
                "block",
                "包装重量必须大于 0 克。",
                f"weight_g={weight_g}",
                "填写含包装后的真实发货总克重。",
            )
        elif weight_g > 35000:
            add_finding(
                "package_weight_dims",
                "WEIGHT_OVER_OGL_LIMIT",
                "block",
                f"单件重量 {weight_g:.0f}g 超出 OGL 35kg（35000g）上限，将被渠道拒收。",
                f"weight_g={weight_g}",
                "确认是否误把克填大或需改走大件专线渠道。",
            )

    dims_present = all(v is not None for v in (length_cm, width_cm, height_cm))
    if dims_present:
        l_cm, w_cm, h_cm = float(length_cm or 0), float(width_cm or 0), float(height_cm or 0)
        if l_cm <= 0 or w_cm <= 0 or h_cm <= 0:
            add_finding(
                "package_weight_dims",
                "INVALID_DIMS",
                "block",
                "包装长、宽、高必须均大于 0 cm。",
                f"{l_cm}x{w_cm}x{h_cm}",
                "请补充真实外箱长宽高（单位 cm）。",
            )
        else:
            sum_sides = l_cm + w_cm + h_cm
            max_side = max(l_cm, w_cm, h_cm)
            vol_g = (l_cm * w_cm * h_cm) / 12.0
            if max_side > 200.0 or sum_sides > 200.0:
                add_finding(
                    "package_weight_dims",
                    "DIMS_OVER_200CM",
                    "block",
                    f"三边之和 {sum_sides:.1f}cm（最大边 {max_side:.1f}cm）超出 OGL 200cm 红线，将被直接拒收。",
                    f"{l_cm}x{w_cm}x{h_cm} (sum={sum_sides:.1f}cm)",
                    "压缩包装或改为折叠/拆装发货，将三边之和压至 200cm 以内。",
                )
            elif weight_g is not None and weight_g > 0 and vol_g > weight_g * 1.25:
                add_finding(
                    "package_weight_dims",
                    "VOLUMETRIC_OVERWEIGHT",
                    "warn",
                    f"抛货预警：体积重 {vol_g:.0f}g（长×宽×高/12）明显高于实重 {weight_g:.0f}g，跨入 Big / Premium Big 档位将按体积重暴涨运费。",
                    f"vol_g={vol_g:.0f} vs weight_g={weight_g:.0f}",
                    "尽量压缩外箱空隙或真空压缩包装，并用 jlc_calc_ogl_profit 按抛重复核运费。",
                )

    if weight_g is not None and weight_g > 0:
        w_matches = _WEIGHT_IN_TEXT_RE.findall(title_str)
        for num_raw, unit_raw in w_matches:
            val = float(num_raw.replace(",", "."))
            unit_l = unit_raw.lower()
            declared_g = val * 1000.0 if unit_l in ("кг", "kg", "千克", "公斤") else val
            if declared_g >= 50 and (weight_g < declared_g * 0.5 or weight_g > declared_g * 3.0):
                add_finding(
                    "package_weight_dims",
                    "WEIGHT_TITLE_MISMATCH",
                    "warn",
                    f"尺重虚标/矛盾预警：标题标注重量约 {declared_g:.0f}g，与实填包装重 {weight_g:.0f}g 差异悬殊。",
                    f"title={num_raw}{unit_raw} vs weight_g={weight_g:.0f}",
                    "核实是否误填单件净重或单位写错（g vs kg），避免入仓复称补差价。",
                )
                break
        qty_matches = _QTY_IN_TEXT_RE.findall(title_str)
        for q_raw, q_unit in qty_matches:
            qty_n = int(q_raw)
            if qty_n >= 2 and weight_g < qty_n * 15:
                add_finding(
                    "package_weight_dims",
                    "MULTIPACK_WEIGHT_TOO_LOW",
                    "warn",
                    f"多件/多卷套装克重偏轻：标题含 {qty_n} {q_unit}，但实填仅 {weight_g:.0f}g，请确认已按整套含包装总重填写。",
                    f"title={qty_n}{q_unit}, weight_g={weight_g:.0f}",
                    "多件装务必填写整套总重量，防止运费少算导致出单即亏。",
                )
                break

    # 维度 4：俄区诚信标签（Честный ЗНАК）与 EAC 强制认证提醒
    cz_hits = _match_terms(full_lower, _CHESTNY_ZNAK_TERMS)
    if cz_hits:
        add_finding(
            "certification_cz_eac",
            "CHESTNY_ZNAK_CATEGORY",
            "warn",
            f"命中俄区诚信标签（Честный ЗНАК）敏感类目词（{', '.join(cz_hits[:4])}）：服装/鞋靴/床品/毛巾等涉及强制溯源打码，且严禁随意混拼多品类组合装。",
            ", ".join(cz_hits[:4]),
            "上架前核实该细分类目是否需要诚信标签与单件合规包装，避免清关扣货。",
        )
    eac_hits = _match_terms(full_lower, _EAC_RISK_TERMS)
    if eac_hits:
        add_finding(
            "certification_cz_eac",
            "EAC_CERTIFICATION_REMINDER",
            "warn",
            f"命中 EAC 强制认证敏感类目词（{', '.join(eac_hits[:4])}）：带电/儿童玩具/食品接触/箱包类目在俄区抽查严格。",
            ", ".join(eac_hits[:4]),
            "确认产品符合 EAC 声明/认证要求及带电航空运输限制后再大批量铺货。",
        )

    # 维度 5：野莓（WB）高拒收毒瘤类目与 429 限流提醒
    if plat in ("wildberries", "both"):
        wb_ret_hits = _match_terms(full_lower, _WB_HIGH_RETURN_TERMS)
        if wb_ret_hits:
            add_finding(
                "wildberries_risks",
                "WB_HIGH_REJECTION_CATEGORY",
                "warn",
                f"Wildberries 高拒收毒瘤类目预警（{', '.join(wb_ret_hits[:4])}）：服饰/鞋帽试穿拒收率极高，逆向运费叠加 2027 清关后不退 22% 税极易血亏。",
                ", ".join(wb_ret_hits[:4]),
                "WB 测款优先选非尺码敏感的标品；若做服饰鞋帽务必把 15%–30% 清关后退货损耗计入售价。",
            )
        wb_fragile_hits = _match_terms(full_lower, _WB_FRAGILE_BULKY_TERMS)
        if wb_fragile_hits:
            add_finding(
                "wildberries_risks",
                "WB_FRAGILE_OR_BULKY_RISK",
                "warn",
                f"Wildberries 大件/易碎高破损预警（{', '.join(wb_fragile_hits[:4])}）：跨境多程转运破损率与拒收赔付风险高。",
                ", ".join(wb_fragile_hits[:4]),
                "升级防摔泡沫/瓦楞箱包装并提高货损预留，或优先避开高破损 SKU。",
            )

    # 维度 6：定价红线联动（¥135 OGL 断崖 + 超 200 欧清关日/35%-40% 叠加关税）
    pricing_snapshot: dict[str, Any] | None = None
    if sale_price_cny is not None:
        if sale_price_cny <= 0:
            add_finding(
                "pricing_redlines",
                "INVALID_SALE_PRICE",
                "block",
                "sale_price_cny 必须大于 0。",
                f"sale_price_cny={sale_price_cny}",
                "填写大于 0 的人民币售价。",
            )
        else:
            w_eff = float(weight_g) if (weight_g is not None and weight_g > 0) else 300.0
            l_eff = float(length_cm) if (length_cm is not None and length_cm > 0) else 20.0
            wd_eff = float(width_cm) if (width_cm is not None and width_cm > 0) else 20.0
            h_eff = float(height_cm) if (height_cm is not None and height_cm > 0) else 10.0
            ogl_cur = compute_ogl(sale_price_cny, w_eff, l_eff, wd_eff, h_eff)
            ogl_135 = compute_ogl(OGL_CLIFF_PRICE_CNY, w_eff, l_eff, wd_eff, h_eff)
            ogl_135_up = compute_ogl(135.01, w_eff, l_eff, wd_eff, h_eff)
            if ogl_135.get("freight_cny") is None or ogl_135_up.get("freight_cny") is None:
                # 若因外箱三边超 200cm 暂未匹配档位，仍按实重核查 ¥135 运费断崖，防修完外箱后二连撞坑
                ogl_135 = compute_ogl(OGL_CLIFF_PRICE_CNY, w_eff)
                ogl_135_up = compute_ogl(135.01, w_eff)
            f135 = ogl_135.get("freight_cny") or 0.0
            f135_up = ogl_135_up.get("freight_cny") or 0.0
            jump = round(f135_up - f135, 2)
            pricing_snapshot = {
                "sale_price_cny": round(sale_price_cny, 2),
                "ogl_tier": ogl_cur.get("tier_label"),
                "ogl_freight_cny": ogl_cur.get("freight_cny"),
                "freight_jump_at_135_cny": jump,
                "exceeds_200_eur_ref_1550_cny": sale_price_cny > EUR_200_REF_CNY,
            }
            if jump > 0.01 and OGL_CLIFF_PRICE_CNY < sale_price_cny <= 165.0:
                add_finding(
                    "pricing_redlines",
                    "PRICE_IN_135_CLIFF_ZONE",
                    "warn",
                    f"定价 ¥{sale_price_cny:.2f} 疑似落入 ¥135 OGL 运费断崖死区（{int(round(w_eff))}g 跨档运费 ¥{f135:.2f} -> ¥{f135_up:.2f}，骤增 +¥{jump:.2f}）。",
                    f"sale_price_cny={sale_price_cny:.2f}, jump=+¥{jump:.2f}",
                    "立即调用 jlc_calc_ogl_profit 核实是否比卖 ¥135.00 赚得更少，并决定守住 ¥135.00 或越过逃离价。",
                )
            if sale_price_cny > EUR_200_REF_CNY:
                add_finding(
                    "pricing_redlines",
                    "PRICE_OVER_200_EUR_DUTY_STACK",
                    "warn",
                    f"定价 ¥{sale_price_cny:.2f} 超过 200 欧元（约 ¥1,550）红线：按清关日计税，且叠加进口关税后买家结账综合税费实测达 35%–40%。",
                    f"sale_price_cny={sale_price_cny:.2f} > ¥{int(EUR_200_REF_CNY)}",
                    "按 2027 清关日 22% 税与高客单关税压制转化后的真实毛利重核定价。",
                )

    # 维度 7：富内容 JSON 结构基本自检（防 11254 报错）
    rich_raw = str(rich_content_json or "").strip()
    if rich_raw:
        try:
            rich_obj = json.loads(rich_raw)
        except json.JSONDecodeError as exc:
            add_finding(
                "rich_content_11254",
                "RICH_CONTENT_INVALID_JSON",
                "block",
                f"富内容 JSON 语法非法（{exc.msg}），提交 Ozon 必触发 11254 报错。",
                rich_raw[:80],
                "修正为合法 JSON 对象，使用 Ozon 标准 v0.3 content + widgetName 结构。",
            )
        else:
            if not isinstance(rich_obj, dict) or not isinstance(rich_obj.get("content"), list) or not rich_obj["content"]:
                add_finding(
                    "rich_content_11254",
                    "RICH_CONTENT_MISSING_CONTENT_LIST",
                    "block",
                    "富内容 JSON 缺少非空 content 数组，易触发 Ozon 11254 格式报错。",
                    str(list(rich_obj.keys())[:6]) if isinstance(rich_obj, dict) else type(rich_obj).__name__,
                    "确保根对象包含 version 与非空 content 列表（如 raShowcase / raTextBlock）。",
                )
            else:
                if "version" not in rich_obj:
                    add_finding(
                        "rich_content_11254",
                        "RICH_CONTENT_MISSING_VERSION",
                        "warn",
                        "富内容 JSON 建议显式声明 version（推荐 0.3）。",
                        "missing version",
                        "在富内容根对象补充 \"version\": 0.3。",
                    )
                bad_widgets = [
                    idx
                    for idx, item in enumerate(rich_obj["content"])
                    if not isinstance(item, dict) or not str(item.get("widgetName") or "").strip()
                ]
                if bad_widgets:
                    add_finding(
                        "rich_content_11254",
                        "RICH_CONTENT_MISSING_WIDGET_NAME",
                        "block",
                        f"富内容 content 第 {bad_widgets[:5]} 项缺少 widgetName，提交 Ozon 必报 11254。",
                        f"indices={bad_widgets[:5]}",
                        "为每个富内容模块补齐标准 widgetName（如 raShowcase / raTextBlock）。",
                    )
            if _CJK_RE.search(rich_raw):
                add_finding(
                    "rich_content_11254",
                    "RICH_CONTENT_CJK_RESIDUE",
                    "block",
                    "富内容 JSON 中存在中文/日韩字符残留，易触发审核驳回。",
                    "CJK found in rich_content_json",
                    "将富内容文案全部改为自然俄语。",
                )
            if "http://" in rich_raw.lower():
                add_finding(
                    "rich_content_11254",
                    "RICH_CONTENT_INSECURE_HTTP",
                    "warn",
                    "富内容中存在非 HTTPS（http://）图片或外链，可能导致 11254 校验失败或图裂。",
                    "http:// link detected",
                    "将所有富内容图片地址替换为永久可访问的 HTTPS 链接。",
                )

    block_count = sum(1 for f in findings if f["severity"] == "block")
    warn_count = sum(1 for f in findings if f["severity"] == "warn")
    risk_level = "block" if block_count > 0 else ("warn" if warn_count > 0 else "pass")
    if risk_level == "pass" and not suggestions:
        suggestions.append("静态 7 维避雷检查全部通过；建议上架前再用 jlc_calc_ogl_profit 复核 2027 22% 税后净利。")

    out: dict[str, Any] = {
        "platform": plat,
        "risk_level": risk_level,
        "summary": {
            "total_findings": len(findings),
            "block_count": block_count,
            "warn_count": warn_count,
            "dimensions_checked": 7,
        },
        "findings": findings,
        "fix_suggestions": suggestions,
        "next_step": {
            "free_trial_workbench": WORKBENCH_URL,
            "free_trial_note": "免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架",
            "web_calculator": VAT_CHECK_URL,
            "web_calculator_note": "免登录 22% 税改 + ¥135 运费断崖算账器",
        },
    }
    if pricing_snapshot is not None:
        out["pricing_snapshot"] = pricing_snapshot
    return out
