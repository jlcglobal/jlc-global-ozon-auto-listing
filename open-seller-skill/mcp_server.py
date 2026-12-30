#!/usr/bin/env python3
"""极流跨境（JLCPro）零依赖本地只读 MCP Server v2.0.0（JSON-RPC 2.0 over stdio）。

设计原则：
1. 100% 纯 Python 3 标准库离线运行，零第三方 pip 包、零网络请求、零云端数据库访问、零 API 密钥；
2. 仅暴露 5 个只读算账与静态避雷工具（无任何实盘改价或上架写操作）；
3. 免绑店 30 秒体验出 8 张俄语精修图与全店护绿标上架：https://jlcpro.cn/?s=gh_mcp
   免登录 22% 税改 + ¥135 运费断崖算账器：https://jlcglobal.me/vat-check/?s=gh_mcp
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from jlc_calc import VAT_CHECK_URL, WORKBENCH_URL, calculate_hike_plan, calculate_profit  # noqa: E402
from ozon_error_lookup import lookup_error_code  # noqa: E402
from preflight_audit import preflight_listing_check  # noqa: E402

SERVER_INFO = {"name": "jlcpro-open-mcp", "version": "2.0.0"}
PROTOCOL_VERSION = "2024-11-05"

NEXT_STEP_FOOTER: dict[str, str] = {
    "free_trial_workbench": WORKBENCH_URL,
    "free_trial_note": "免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架",
    "web_calculator": VAT_CHECK_URL,
    "web_calculator_note": "免登录 22% 税改 + ¥135 运费断崖算账器",
}

CROSSBORDER_RULES: dict[str, dict[str, Any]] = {
    "vat_2027": {
        "title": "2027 俄罗斯 22% 增值税、200 欧分界、退货不退税与 ¥135 运费断崖",
        "rules": [
            "2027 年 1 月 1 日起俄罗斯跨境订单适用 22% 增值税；按含税售价折算，价内占比约 18.03%（22 / 122），须用 6 档运费联动重算含税保本底价。",
            "200 欧元（约 ¥1,550）计税分界：<=200 欧元按下单日计税；>200 欧元按清关日计税（跨年发运此刻出单即进入 22% 增值税窗口）。",
            "超 200 欧元叠加进口关税后，买家结账综合税费实测高达 35%–40%，会显著拉低转化率并推高拒收退货。",
            "清关后退货不退 22% 进口增值税（仅算清关后退货，不含未发货取消单）：沉没损耗公式 (r/(1-r))*(22/122)，5%–10% 退货率约额外吃掉 1%–2% 净利率。",
            "¥135 OGL 运费断崖陷阱：轻小件售价跨过 ¥135.00 后运费骤增（例如 300g 从 ¥10.31 跳至 ¥22.74，+¥12.43），易落入“越涨越亏”死区；务必对比守住 ¥135.00 与越过逃离价两套策略。",
        ],
        "next_step": NEXT_STEP_FOOTER,
    },
    "green_badge": {
        "title": "OZON 涨价与绿标保护红线",
        "rules": [
            "严禁一次性大幅涨价（>10%），极易触发价格指数标红（RED）并导致自然搜索曝光骤降。",
            "单轮涨价建议严格控制在 10% 以内（推荐 9.5% 阶梯护栏），每轮间隔 2-3 天并锁死后台促销底价。",
            "跨越 ¥135 OGL 运费档位时，切勿把某轮调价刚好停在“越涨越亏”死区，优先停 ¥135.00 或核算逃离价。",
        ],
        "next_step": NEXT_STEP_FOOTER,
    },
    "ads_sop": {
        "title": "OZON 广告测品与止损 SOP",
        "rules": [
            "自动广告测品预算建议给足 2,000 卢布，连续跑满 2-3 天再看真实转化。",
            "跑满 3 天若 DRR > 20% 或 CTR < 5%，建议直接关掉原计划重开，核价时务必用 ad_drr_pct 对照自然单与广告单双保本线。",
            "若 DRR < 10% 且持续出单，每次加预算不超过 10% 阶梯放量。",
        ],
        "next_step": NEXT_STEP_FOOTER,
    },
    "ogl_volumetric": {
        "title": "OGL 6 档运费断崖、体积重与尺寸红线",
        "rules": [
            "OGL 官方 6 档以 ¥135.00 与 ¥635.00 为关键货值跳档线，跨 ¥135 轻小件（<=500g）起步运费从 ¥2.90 跳至 ¥15.48，单件运费骤增约 +¥12.4。",
            "OGL 体积重公式：长(cm) x 宽(cm) x 高(cm) / 12（克）。",
            "Big（>2000g）与 Premium Big（>5000g）档位按实重与体积重较大值计费；单边或三边之和超过 200cm、单件超 35kg 将直接拒收。",
        ],
        "next_step": NEXT_STEP_FOOTER,
    },
    "wb_risks": {
        "title": "Wildberries（野莓）高拒收毒瘤类目、诚信标签/EAC 与 429 限流生存法则",
        "rules": [
            "高拒收毒瘤类目预警：服饰、鞋靴、内衣等尺码/试穿敏感类目在 WB 拒收退货率极高，逆向物流叠加 2027 清关后不退 22% 税极易血亏；大件易碎品破损率高，新手测款优先避开。",
            "俄区诚信标签（Честный ЗНАК）与 EAC 强制认证：服装/鞋靴/床品/毛巾/香水等涉及强制打码且跨境禁随意组合装；带电/儿童玩具/食品接触/箱包须提前核验 EAC 合规。",
            "WB 429 限流生存法则：订单与退货接口按 >=65 秒错峰轮询并共享冷却窗，严格尊重 Retry-After，切勿把 429 误判为 API 权限不足或高频死撞。",
        ],
        "next_step": NEXT_STEP_FOOTER,
    },
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "jlc_calc_ogl_profit",
        "description": (
            "计算 OZON OGL 官方 6 档精确运费（含跨 ¥135/¥635 逐档联动求解）、体积重抛货、2026 vs 2027 22% 增值税、"
            "清关后退货不退税损耗、自然单/广告单(DRR)双视角保本价、¥135 运费断崖逃离价与 200 欧元清关日/35%-40% 叠加关税告警。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "purchase_cny": {"type": "number", "description": "货源采购成本（人民币 CNY）"},
                "domestic_cny": {"type": "number", "description": "国内运费与贴单费（CNY，默认 3）"},
                "sale_price_cny": {"type": "number", "description": "当前售价（CNY，默认 100）"},
                "target_cost_margin_pct": {"type": "number", "description": "可选：目标成本利润率（%），传入后自动反推售价"},
                "weight_g": {"type": "number", "description": "包装实重（克，默认 300）"},
                "length_cm": {"type": "number", "description": "包装长（cm，默认 20）"},
                "width_cm": {"type": "number", "description": "包装宽（cm，默认 20）"},
                "height_cm": {"type": "number", "description": "包装高（cm，默认 10）"},
                "commission_pct": {"type": "number", "description": "平台类目佣金（%，默认 12）"},
                "ad_drr_pct": {"type": "number", "description": "可选：广告费率 DRR（%，默认 0，输出自然单/广告单双视角对比）"},
                "post_customs_return_rate_pct": {
                    "type": "number",
                    "description": "可选：清关后退货率（%，范围 0-50，默认 0，计算退货不退 22% 税沉没损耗）",
                },
                "fx_rub_per_cny": {"type": "number", "description": "1 CNY 兑 RUB 汇率（默认 12.32）"},
                "vat_2027_pct": {"type": "number", "description": "2027 增值税率（%，默认 22）"},
                "eur_to_cny": {"type": "number", "description": "1 EUR 兑 CNY 汇率（默认 7.85）"},
                "acquiring_pct": {"type": "number", "description": "可选：收单费率（%，默认 1.75）"},
                "contract_pct": {"type": "number", "description": "可选：运输合同费率（%，默认 0.33）"},
                "extra_pct": {"type": "number", "description": "可选：其他杂费比例（%，默认 2.0）"},
                "include_elec_fee": {"type": "boolean", "description": "可选：是否计入 2%(₽15-₽200) 电子服务费（默认 true）"},
                "manual_freight_cny": {"type": "number", "description": "可选：手动指定头程运费（CNY）"},
            },
            "required": ["purchase_cny"],
        },
    },
    {
        "name": "jlc_price_hike_plan",
        "description": "输入当前售价与目标售价，生成单轮涨幅不超过 9.5% 的护绿标分步阶梯涨价方案，并自动标注跨 ¥135 OGL 运费断崖死区轮次。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "current_price": {"type": "number", "description": "当前售价（CNY）"},
                "target_price": {"type": "number", "description": "目标售价（CNY）"},
                "max_step_pct": {"type": "number", "description": "单轮最大涨幅（%，默认 9.5）"},
                "weight_g": {"type": "number", "description": "可选：包装实重（克），用于精准计算每轮 OGL 运费与 ¥135 断崖"},
                "commission_pct": {"type": "number", "description": "可选：平台类目佣金（%，默认 12）"},
                "vat_2027_pct": {"type": "number", "description": "可选：2027 增值税率（%，默认 22）"},
            },
            "required": ["current_price", "target_price"],
        },
    },
    {
        "name": "jlc_crossborder_rules",
        "description": "速查俄语跨境（OZON/WB）2027 最新公开实战红线：22% 税改与退货不退税、200 欧分界、¥135 运费断崖、绿标保护、广告止损与野莓高危避坑。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "enum": ["all", "vat_2027", "green_badge", "ads_sop", "ogl_volumetric", "wb_risks"],
                    "description": "查询主题，默认 all",
                }
            },
        },
    },
    {
        "name": "jlc_preflight_listing_check",
        "description": "Ozon / Wildberries 上架前纯离线 7 维静态避雷体检：中/日韩字符残留、4180 禁售与营销词、尺重超限与抛货、诚信标签/EAC、野莓高拒收类目、¥135 断崖与超 200 欧关税联动、富内容 11254 JSON 自检。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "商品标题（必填）"},
                "description": {"type": "string", "description": "可选：商品详情描述"},
                "platform": {
                    "type": "string",
                    "enum": ["ozon", "wildberries", "both"],
                    "description": "目标平台（ozon / wildberries / both，默认 both）",
                },
                "sale_price_cny": {"type": "number", "description": "可选：拟定售价（CNY），用于联动排查 ¥135 断崖与超 200 欧红线"},
                "weight_g": {"type": "number", "description": "可选：包装实重（克）"},
                "length_cm": {"type": "number", "description": "可选：包装长（cm）"},
                "width_cm": {"type": "number", "description": "可选：包装宽（cm）"},
                "height_cm": {"type": "number", "description": "可选：包装高（cm）"},
                "category_hint": {"type": "string", "description": "可选：类目名称或品类提示词"},
                "rich_content_json": {"type": "string", "description": "可选：Ozon 富内容 JSON 字符串，用于 11254 基础结构校验"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "jlc_lookup_error_code",
        "description": "速查 Ozon / Wildberries 8 大高频报错急救字典（9048、8229、10096、4180、11254、21841/22273、429、RED），支持报错码精确查找或中文/英文关键词模糊检索。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "报错码（如 9048、8229、10096、4180、11254、21841、429、RED）或关键词（如 合并卡、颜色、富内容、限流）",
                }
            },
            "required": ["query"],
        },
    },
]


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = str(req.get("method") or "")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = str(params.get("name") or "")
        args = params.get("arguments")
        if args is None:
            args = {}
        if not isinstance(args, dict):
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"isError": True, "content": [{"type": "text", "text": "Error: arguments must be a JSON object"}]},
            }
        try:
            if name == "jlc_calc_ogl_profit":
                out = calculate_profit(**args)
            elif name == "jlc_price_hike_plan":
                out = calculate_hike_plan(**args)
            elif name == "jlc_crossborder_rules":
                topic = str(args.get("topic") or "all")
                if topic == "all":
                    out = {"topics": CROSSBORDER_RULES, "next_step": NEXT_STEP_FOOTER}
                elif topic in CROSSBORDER_RULES:
                    out = CROSSBORDER_RULES[topic]
                else:
                    raise ValueError(f"Unknown topic: {topic}")
            elif name == "jlc_preflight_listing_check":
                out = preflight_listing_check(**args)
            elif name == "jlc_lookup_error_code":
                query = args.get("query") if "query" in args else args.get("code")
                out = lookup_error_code(query)
            else:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}]},
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"isError": True, "content": [{"type": "text", "text": f"Error: {exc}"}]},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
