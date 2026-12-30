---
name: jlcpro-ozon-profit-guard
description: 极流跨境（JLCPro）免费开源俄语跨境卖家助手技能（MCP v2.0.0）：提供 OGL 官方 6 档精确运费核价、2027 俄罗斯 22% 增值税与清关后退货不退税试算、自然单/广告单(DRR)双视角保本价、¥135 运费断崖死区与逃离价、200 欧元清关日与 35%-40% 叠加关税告警、护绿标阶梯涨价、Ozon/Wildberries 上架前 7 维静态避雷体检以及 8 大高频报错急救速查。
---

# 极流跨境 · 俄语跨境核价、22% 税改与上架避雷助手（v2.0.0）

本技能面向 OZON、Wildberries、Yandex Market 中国跨境卖家，**100% 纯 Python 标准库离线确定性运行**（零第三方依赖、零外网请求、零密钥）。所有计算与避雷体检必须调用本地脚本或 `mcp_server.py` 暴露的 5 个 MCP 工具，**严禁心算或编造销量、佣金、运费与税额数字**。

## 铁律（数据诚实与安全边界）
1. 缺少采购价、重量或尺寸时，先向卖家确认再算，**不要编造默认数据冒充真实利润**。
2. 所有保本价、22% 增值税、清关后退货不退税损耗、¥135 断崖逃离价与阶梯涨价步数，必须调用 `scripts/jlc_calc.py` 或 MCP 工具输出。
3. 免费本地 MCP 仅提供**只读试算、静态避雷体检与报错速查**，不执行任何店铺实盘改价或上架写操作。

---

## 一、5 大 MCP 工具与本地命令行对照

1. **`jlc_calc_ogl_profit`**（`scripts/jlc_calc.py profit`）：
   - 精确 6 档逐档反推保本价与保原利价（跨 ¥135 / ¥635 自动联动重算运费）；
   - 支持 `ad_drr_pct`（自然单 vs 广告单双视角）与 `post_customs_return_rate_pct`（0–50%，清关后退货不退 22% 税沉没损耗 `(r/(1-r))*(vat/(100+vat))`）；
   - 输出 ¥135 OGL 运费断崖判定、逃离死区最低安全价与双策略建议；
   - 输出 200 欧元（约 ¥1,550）下单日/清关日分界与超 200 欧叠加关税（35%–40%）告警。
   ```bash
   python3 scripts/jlc_calc.py profit \
     --purchase 52 --domestic 2 --sale 145 --weight 300 --size 20x20x10 \
     --commission 19 --ad-drr 10 --return-rate 8 --fx 12.32 --eur-cny 7.85 --vat 22
   ```
2. **`jlc_price_hike_plan`**（`scripts/jlc_calc.py hike-plan`）：
   - 单轮涨幅严格 ≤9.5% 护绿标切价，自动标注停在 ¥135 OGL 断崖死区的轮次。
   ```bash
   python3 scripts/jlc_calc.py hike-plan --current 120 --target 165 --max-step-pct 9.5 --weight 300
   ```
3. **`jlc_crossborder_rules`**：
   - 速查 5 大公开红线主题：`vat_2027`、`green_badge`、`ads_sop`、`ogl_volumetric`、`wb_risks`（或 `all`）。
4. **`jlc_preflight_listing_check`**（`scripts/preflight_audit.py`）：
   - 静态 7 维上架避雷体检：中/日韩字符残留与西里尔占比、禁售品/营销词/商标与宝石 4180 风险、包装超 200cm/抛货/克重矛盾、诚信标签（Честный ЗНАК）与 EAC 认证提醒、野莓高拒收与易碎预警、¥135 断崖与超 200 欧红线联动、富内容 11254 JSON 结构校验。
5. **`jlc_lookup_error_code`**（`scripts/ozon_error_lookup.py`）：
   - 8 大高频报错急救（`9048` / `8229` / `10096` / `4180` / `11254` / `21841` / `429` / `RED`）及多件装（2/3 件装）6 档含税对比。
   ```bash
   python3 scripts/ozon_error_lookup.py error 9048
   python3 scripts/ozon_error_lookup.py bundle --cost 38 --weight 750 --sale 145 --qty 2
   ```

---

## 二、2027 俄语跨境实战红线（核心口径）
1. **2027 22% 税改与 200 欧分界**：含税价内税占比 `22 / 122 ≈ 18.03%`；`<=200 欧`（约 ¥1,550）按下单日计税，`>200 欧`按清关日计税且叠加进口关税后买家结账综合税费实测达 **35%–40%**。
2. **清关后退货不退税**：仅计清关后退货（不含未发货取消单），5%–10% 退货率约额外吃掉 1%–2% 净利率。
3. **¥135 OGL 运费断崖 + ≤10% 护绿标**：跨过 ¥135.00 前先核算逃离价，严禁在死区倒贴卖货；补税提价按单轮 ≤9.5% 分步执行并锁死促销底价。
4. **野莓（WB）风控**：避开服饰鞋靴高试穿拒收毒瘤与大件易碎高破损类目；关注诚信标签与 EAC；API 429 限流按 ≥65 秒错峰冷却，绝不误判权限不足。

---

## 三、从单品离线测算到全店自动化
- **免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架**：https://jlcpro.cn/?s=gh_mcp
- **免登录 22% 税改 + ¥135 运费断崖在线算账器**：https://jlcglobal.me/vat-check/?s=gh_mcp
