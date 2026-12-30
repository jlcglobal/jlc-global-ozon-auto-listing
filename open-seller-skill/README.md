# 极流跨境（JLCPro）· 2027 俄语跨境零依赖本地 MCP（v2.0.0）与 AI 技能包

> **100% 纯 Python 3 标准库离线运行**（零第三方 pip 包、零网络请求、零账号、零 API 密钥），开箱即用接入 **Claude Desktop / Cursor / Codex / Antigravity** 及所有兼容 MCP 协议的 AI 客户端，覆盖 **Ozon / Wildberries / Yandex Market** 2027 22% 税改算账、¥135 运费断崖预警与上架前 7 维静态避雷体检。
>
> - **免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架**：[jlcpro.cn/?s=gh_mcp](https://jlcpro.cn/?s=gh_mcp)
> - **免登录 22% 税改 + ¥135 运费断崖在线算账器**：[jlcglobal.me/vat-check/?s=gh_mcp](https://jlcglobal.me/vat-check/?s=gh_mcp)

---

## 一、5 大纯离线只读 MCP 工具速查表（v2.0.0）

| 工具名 | 核心能力 | 典型场景 |
| :--- | :--- | :--- |
| **`jlc_calc_ogl_profit`** | OGL 官方 6 档精确运费 + 跨 ¥135/¥635 逐档联动求解、22% 增值税、清关后退货不退税损耗、自然单/广告单（DRR）双视角保本价、¥135 运费断崖死区与逃离价、200 欧（约 ¥1,550）清关日与 35%–40% 叠加关税告警 | 核价防亏、测算 ¥135 断崖逃离价、算清退货不退税损耗 |
| **`jlc_price_hike_plan`** | 单轮涨幅 ≤9.5% 护绿标阶梯涨价计划，自动标注跨越或停留在 ¥135 OGL 运费断崖死区的轮次 | 大幅补税涨价时防掉绿标、防踩 ¥135 越涨越亏陷阱 |
| **`jlc_crossborder_rules`** | 2027 最新公开实战红线速查（`vat_2027` / `green_badge` / `ads_sop` / `ogl_volumetric` / `wb_risks`） | 一键核对 200 欧分界、退货不退税、广告止损与野莓高拒收类目 |
| **`jlc_preflight_listing_check`** | Ozon / Wildberries 上架前 7 维静态避雷体检（中文/日韩残留、4180 禁售与营销词、尺重抛货、诚信标签/EAC、WB 高拒收、定价断崖与超 200 欧联动、富内容 11254 JSON 自检） | 上架前秒扫违禁词、抛货、认证提醒与 11254 格式错误 |
| **`jlc_lookup_error_code`** | Ozon / WB 8 大高频报错急救字典（`9048` / `8229` / `10096` / `4180` / `11254` / `21841` / `429` / `RED`），支持报错码精确查找与关键词模糊检索 | 报错秒定位根因与无损修复步骤 |

---

## 二、一键接入本地 MCP（Claude Desktop / Cursor / Codex / Antigravity）

在任意支持 MCP 的客户端配置中加入以下片段（仅需本机已安装 Python 3.9+，无需 `pip install`）：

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

> Windows 用户可将 `"command"` 改为 `"python"`，并将 `"args"` 中的路径替换为本地实际绝对路径（例如 `"D:/path/to/open-seller-skill/mcp_server.py"`）。

---

## 三、作为 AI 技能包或命令行直接调用

将本目录复制到 AI 客户端技能目录（如 `.agents/skills/jlcpro-ozon-profit-guard/` 或 `.claude/skills/jlcpro-ozon-profit-guard/`），直接对 AI 提问：
- 「采购 52 元、国内 2 元、300g、佣金 19%、退货率 8%、广告 DRR 10%，卖 145 元有没有踩中 ¥135 运费断崖？逃离价是多少？」
- 「帮我体检这个 Ozon 标题和富内容 JSON 上架前有哪些 4180 / 11254 / 诚信标签避坑点。」
- 「Ozon 报错 9048 和 WB 报错 429 怎么处理？」

命令行快速示例：
```bash
python3 scripts/jlc_calc.py profit --purchase 52 --domestic 2 --sale 145 --weight 300 --commission 19 --ad-drr 10 --return-rate 8
python3 scripts/jlc_calc.py hike-plan --current 120 --target 165 --weight 300
python3 scripts/ozon_error_lookup.py error 9048
python3 scripts/ozon_error_lookup.py bundle --cost 38 --weight 750 --sale 145 --qty 2
```

---

## 四、更多极流跨境官方免费工具与专栏
- **极流跨境云端工作台（免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架）**：[jlcpro.cn/?s=gh_mcp](https://jlcpro.cn/?s=gh_mcp)
- **免登录 22% 税改 + ¥135 运费断崖算账器**：[jlcglobal.me/vat-check/?s=gh_mcp](https://jlcglobal.me/vat-check/?s=gh_mcp)
- 俄区跨境实战专栏（税改 / 定价 / 运营）：[jlcglobal.me/articles/](https://jlcglobal.me/articles/?s=gh_mcp)
- Ozon / WB / Yandex 高频报错急救词典：[jlcglobal.me/errors/](https://jlcglobal.me/errors/?s=gh_mcp)
- 官方全类目佣金大全：[jlcglobal.me/commissions/](https://jlcglobal.me/commissions/?s=gh_mcp)
- 俄语蓝海热搜词公开榜：[jlcglobal.me/trends/](https://jlcglobal.me/trends/?s=gh_mcp)
