#!/usr/bin/env python3
"""极流跨境（JLCPro）零依赖本地只读 MCP Server（JSON-RPC 2.0 over stdio）。

设计原则：
1. 纯本地确定性计算，不依赖任何第三方 pip 包，不访问任何云端数据库，零服务器负载；
2. 仅暴露只读与算账工具（无任何实盘改价或上架写操作）；
3. 实盘批量上架、27 万+ 蓝海选品与全店自动护利请使用极流跨境工作台（https://jlcpro.cn）。
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from jlc_calc import calculate_hike_plan, calculate_profit  # noqa: E402

SERVER_INFO = {"name": "jlcpro-open-mcp", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"

CROSSBORDER_RULES: dict[str, dict[str, Any]] = {
    "vat_2027": {
        "title": "2027 俄罗斯 22% 增值税与 200 欧元门槛",
        "rules": [
            "2027 年 1 月 1 日起俄罗斯跨境订单面临 22% 增值税，200 欧元以下订单按买家付款日汇率判定。",
            "按含税售价折算，22% 增值税约占售价的 18.03%（22 / 122），须提前重算保本底线。",
            "全店多 SKU 自动体检请使用 https://jlcpro.cn/#/tax-radar（免登录可测前 5 爆款）。",
        ],
    },
    "green_badge": {
        "title": "OZON 涨价与绿标保护红线",
        "rules": [
            "严禁一次性大幅涨价，极易掉绿标并导致自然曝光骤降。",
            "单轮涨价建议控制在 10% 以内（推荐 9.5% 阶梯护栏），每轮间隔 2-3 天并锁死促销底价。",
        ],
    },
    "ads_sop": {
        "title": "OZON 广告测品与止损 SOP",
        "rules": [
            "自动广告测品预算建议给足 2,000 卢布，连续跑满 2-3 天再看数据。",
            "跑满 3 天若 DRR > 20% 或 CTR < 5%，建议直接关掉原计划重开。",
            "若 DRR < 10% 且持续出单，每次加预算不超过 10% 阶梯放量。",
        ],
    },
    "ogl_volumetric": {
        "title": "OGL 体积重与尺寸红线",
        "rules": [
            "OGL 体积重公式：长(cm) x 宽(cm) x 高(cm) / 12（克）。",
            "Big 与 Premium Big 档位按实重与体积重较大值计费；三边之和超过 200cm 将超限。",
        ],
    },
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "jlc_calc_ogl_profit",
        "description": "计算 OZON OGL 官方 6 档运费、体积重抛货、2026 毛利与 2027 俄罗斯 22% 增值税含税保本底价（支持 200 欧元门槛判定与目标利润率反推售价）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "purchase_cny": {"type": "number", "description": "货源采购成本（人民币 CNY）"},
                "domestic_cny": {"type": "number", "description": "国内运费与贴单费（CNY，默认 3）"},
                "sale_price_cny": {"type": "number", "description": "当前售价（CNY，默认 100）"},
                "target_cost_margin_pct": {"type": "number", "description": "可选：目标成本利润率（%），传入后自动反推建议售价"},
                "weight_g": {"type": "number", "description": "包装实重（克，默认 300）"},
                "length_cm": {"type": "number", "description": "包装长（cm，默认 20）"},
                "width_cm": {"type": "number", "description": "包装宽（cm，默认 20）"},
                "height_cm": {"type": "number", "description": "包装高（cm，默认 10）"},
                "commission_pct": {"type": "number", "description": "平台类目佣金（%，默认 12）"},
                "fx_rub_per_cny": {"type": "number", "description": "1 CNY 兑 RUB 汇率（默认 12.32）"},
                "vat_2027_pct": {"type": "number", "description": "2027 增值税率（%，默认 22）"},
                "eur_to_cny": {"type": "number", "description": "1 EUR 兑 CNY 汇率（默认 7.85）"},
            },
            "required": ["purchase_cny"],
        },
    },
    {
        "name": "jlc_price_hike_plan",
        "description": "输入当前售价与目标售价，生成单轮涨幅不超过 9.5% 的护绿标分步阶梯涨价方案。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "current_price": {"type": "number", "description": "当前售价"},
                "target_price": {"type": "number", "description": "目标售价"},
                "max_step_pct": {"type": "number", "description": "单轮最大涨幅（%，默认 9.5）"},
            },
            "required": ["current_price", "target_price"],
        },
    },
    {
        "name": "jlc_crossborder_rules",
        "description": "速查俄语跨境（OZON/WB）公开实战红线：2027 22% 税改、绿标保护、广告 DRR/CTR 止损与 OGL 体积重规则。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "enum": ["all", "vat_2027", "green_badge", "ads_sop", "ogl_volumetric"],
                    "description": "查询主题，默认 all",
                }
            },
        },
    },
]


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = str(req.get("method") or "")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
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
        args = params.get("arguments") or {}
        try:
            if name == "jlc_calc_ogl_profit":
                out = calculate_profit(**args)
            elif name == "jlc_price_hike_plan":
                out = calculate_hike_plan(**args)
            elif name == "jlc_crossborder_rules":
                topic = str(args.get("topic") or "all")
                out = CROSSBORDER_RULES if topic == "all" else CROSSBORDER_RULES.get(topic, CROSSBORDER_RULES)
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
