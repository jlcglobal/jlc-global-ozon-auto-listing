# 极流跨境（JLCPro）· 俄语跨境免费 AI 技能包与本地 MCP

零依赖（仅需 Python 3 标准库）、纯本地运行、无需账号即可在 Claude Code / Cursor / Codex / Antigravity 中使用的俄语跨境（OZON / Wildberries / Yandex）核价与 2027 22% 税改避坑工具。

## 包含能力（全部免费、只读、纯本地计算）
1. **`jlc_calc_ogl_profit`**：OGL 官方 6 档精确运费、体积重抛货预警、2026 vs 2027 22% 增值税含税保本底价对比、200 欧元付款日门槛判定与目标利润率反推售价。
2. **`jlc_price_hike_plan`**：护绿标阶梯涨价方案（单轮不超过 9.5%，防止一次性暴涨掉流量）。
3. **`jlc_crossborder_rules`**：OZON / WB 22% 税改、绿标保护、广告 DRR/CTR 止损与 OGL 尺寸避坑红线速查。

## 用法一：作为 AI 技能包安装（推荐，最省事）
将本目录复制到你的 AI 客户端技能目录（如 `.agents/skills/jlcpro-ozon-profit-guard/` 或 `.claude/skills/jlcpro-ozon-profit-guard/`），直接对 AI 提问：
- 「帮我算下采购价 30 元、300g、20x20x10cm、佣金 12% 上 OZON 卖 100 元，2027 22% 税改后还能赚多少？保本价是多少？」
- 「我这个品要从 100 元涨到 128 元，给我排一个不掉绿标的阶梯涨价计划。」

## 用法二：作为本地 MCP Server 接入（Claude Desktop / Cursor）
在 MCP 配置中加入：
```json
{
  "mcpServers": {
    "jlcpro-open-mcp": {
      "command": "python3",
      "args": ["/path/to/open-seller-skill/mcp_server.py"]
    }
  }
}
```

## 更多极流跨境官方工具与专栏
- 免登录 22% 新税 + ¥135 运费断崖算账器：[jlcglobal.me/vat-check](https://jlcglobal.me/vat-check/?utm_source=github_oss&utm_medium=readme&utm_campaign=vat22)
- 俄区跨境实战专栏（税改 / 定价 / 运营）：[jlcglobal.me/articles](https://jlcglobal.me/articles/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_guide)
- Ozon / WB / Yandex 高频报错急救词典：[jlcglobal.me/errors](https://jlcglobal.me/errors/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_errors)
- 官方全类目佣金大全：[jlcglobal.me/commissions](https://jlcglobal.me/commissions/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_commissions)
- 俄语蓝海热搜词公开榜：[jlcglobal.me/trends](https://jlcglobal.me/trends/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_trends)
- 极流跨境（JLCPro）AI 自动化上架与利润护航工作台：[jlcpro.cn](https://jlcpro.cn/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_main)
