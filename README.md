# crossborder-ai-factory · 极流跨境（JLCPro）俄区跨境开源上架、核价与本地 MCP（v2.0）工具集

> **面向 Ozon / Wildberries / Yandex Market 俄区跨境卖家的开源自动化上架流水线、离线核价 CLI 与 2027 零依赖本地 MCP（5 大工具一键接入）。**
>
> - **2027 最新版零依赖本地 MCP（v2.0 · 5 大工具）**：[open-seller-skill/README.md](open-seller-skill/README.md)（纯 Python 3 标准库离线运行，零 pip 依赖、零密钥，即拷即用接入 Claude Desktop / Cursor / Codex / Antigravity）
> - **免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架**：[jlcpro.cn/?s=gh_mcp](https://jlcpro.cn/?s=gh_mcp)（极流跨境云端工作台，开箱即用多平台 AI 自动化上架与利润护航）
> - **免登录 22% 新税 + ¥135 运费断崖算账器**：[jlcglobal.me/vat-check/?s=gh_mcp](https://jlcglobal.me/vat-check/?s=gh_mcp)（纯前端实时算账，零登录即查含税倒挂、退货不退税与跳档死区）
> - **俄区跨境实战专栏与百科矩阵**：[实操文章专栏](https://jlcglobal.me/articles/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_guide) ｜ [高频报错急救词典](https://jlcglobal.me/errors/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_errors) ｜ [官方全类目佣金大全](https://jlcglobal.me/commissions/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_commissions) ｜ [俄语蓝海热搜词公开榜](https://jlcglobal.me/trends/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_trends)

---

## 2027 最新版零依赖本地 MCP（5 大工具一键接入）

无需注册账号、无需安装任何第三方 pip 包、零网络请求、零 API 密钥，只要本机有 Python 3.9+，即可把极流跨境 2027 俄区核价与避雷工具一键接入 **Claude Desktop / Cursor / Codex / Antigravity** 等兼容 MCP 的 AI 客户端：

```json
{
  "mcpServers": {
    "jlcpro-open-mcp": {
      "command": "python3",
      "args": ["/path/to/jlc-global-ozon-auto-listing/open-seller-skill/mcp_server.py"]
    }
  }
}
```

> Windows 用户可将 `"command"` 改为 `"python"` 并将 `"args"` 替换为本地实际路径。完整参数与 CLI 用法见 [open-seller-skill/README.md](open-seller-skill/README.md)。

| MCP 工具名 | 核心功能（纯本地只读，零服务器负载） | 适用场景 |
| :--- | :--- | :--- |
| **`jlc_calc_ogl_profit`** | OGL 官方 6 档精确运费 + 跨 ¥135/¥635 逐档联动求解、22% 增值税、清关后退货不退税损耗、自然单/广告单（DRR）双视角保本、¥135 断崖逃离价与超 200 欧（35%–40% 叠加关税）告警 | 精准核价、测算逃离死区价与退货税损 |
| **`jlc_price_hike_plan`** | 单轮涨幅 ≤9.5% 护绿标阶梯涨价方案，自动标注停留在 ¥135 OGL 运费断崖死区的轮次 | 补税提价防掉绿标、防踩越涨越亏死区 |
| **`jlc_crossborder_rules`** | 2027 最新公开实战红线速查（`vat_2027` / `green_badge` / `ads_sop` / `ogl_volumetric` / `wb_risks`） | 秒查 200 欧分界、退货税损、广告止损与野莓高拒收类目 |
| **`jlc_preflight_listing_check`** | Ozon / Wildberries 上架前 7 维静态避雷体检（中/日韩残留、4180 禁售与营销词、尺重抛货、诚信标签/EAC、WB 高拒收、¥135 断崖与超 200 欧联动、富内容 11254 JSON 校验） | 上架前离线扫雷，提前拦住 4180 / 11254 与超限拒收 |
| **`jlc_lookup_error_code`** | Ozon / WB 8 大高频报错急救字典（`9048` / `8229` / `10096` / `4180` / `11254` / `21841` / `429` / `RED`），支持精确查码与关键词检索 | 报错秒定位根因与标准修复方案 |

> **从单品离线算账升级到全店自动出图上架**：
> - 免费体验：**[jlcpro.cn/?s=gh_mcp](https://jlcpro.cn/?s=gh_mcp)**（免绑店 30 秒体验出 8 张俄语精修图 & 全店自动护绿标上架）
> - 网页免登录算账：**[jlcglobal.me/vat-check/?s=gh_mcp](https://jlcglobal.me/vat-check/?s=gh_mcp)**（免登录 22% 税改算账器）

---

## 2027 俄区跨境 22% 增值税含税护利：4 个必须先算清的实战陷阱

随着 2027 年俄区跨境 22% 增值税（VAT）正式落地，沿用旧的未税定价表或粗暴统一涨价，很容易出现“出单即亏损”或“一次调价丢绿标掉流量”。日常核价与调价必须重点核对以下四条硬边界：

1. **200 欧元（约 ¥1,550）跨年计税分界**：货值 **200 欧元以内按下单日计税**，**超过 200 欧元按清关日计税**。高客单跨年发运订单需提前按 22% 含税口径（价内税占比 `22/122 ≈ 18.03%`）核价，避免发货在途撞上新税窗口导致毛利倒挂。
2. **清关后退货不退 22% 进口增值税**：仅计清关后发生的退货（不含未发货取消单），退货时已缴纳的 22% 进口增值税无法退回。按实操测算，**5%–10% 的清关后退货率会额外侵蚀约 1%–2% 的净利率**，核价时必须把退货税损计入成本项。
3. **跨境轻小件 ¥135 OGL 运费断崖（越涨越亏陷阱）**：轻小件从 `≤ ¥135.00` 提价跨档进入更高 OGL 运费档位时，若新售价落在断崖死区，运费跳涨会直接吃掉全部涨价收益，出现“售价涨了、每单反而赚得更少”的倒挂。调价前务必对比 **“守住 ¥135.00 安全带”** 与 **“直接跨过逃离死区的最低安全价”** 两条路径。
4. **单次涨价 ≤ 10% 护绿标分步切价**：一次性大幅提价极易触发价格指数标红（RED）并导致搜索流量下滑。需要大幅补税提价的 SKU，应拆分为 **单次涨幅不超过 10%** 的多轮阶梯调价，先演练再执行，稳住价格指数绿标。

> **免登录快速自查**：打开 [22% 新税 + ¥135 运费断崖算账器](https://jlcglobal.me/vat-check/?utm_source=github_oss&utm_medium=readme&utm_campaign=vat22)，输入采购成本、当前售价与克重，即可一键查看含税保本价、清关后退货税损、¥135 跨档断崖死区及单次 ≤ 10% 的分步切价表（纯只读测算，不修改任何线上商品价格）。

---

## 免费免登录工具与百科矩阵

所有工具与查阅页均面向俄区跨境卖家免费开放、免登录直达：

| 入口 | 核心用途 | 直达链接 |
| :--- | :--- | :--- |
| **22% 新税 + ¥135 运费断崖算账器** | 含税保本价测算、200 欧元计税分界提示、清关后退货税损、¥135 断崖预警与 ≤10% 分步切价 | [立即测算 →](https://jlcglobal.me/vat-check/?utm_source=github_oss&utm_medium=readme&utm_campaign=vat22) |
| **俄区跨境实战专栏** | 22% 税改应对、Ozon / WB / Yandex 上架运营、定价与风控深度实操文章 | [阅读专栏 →](https://jlcglobal.me/articles/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_guide) |
| **高频上架报错急救词典** | Ozon / WB / Yandex 高频报错码与拒审排错指南（9048 / 8229 / 10096 / 4180 / 11254 / 429 / RED） | [速查报错 →](https://jlcglobal.me/errors/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_errors) |
| **官方全类目佣金大全** | Ozon & Wildberries 跨境全类目官方佣金比例检索，核价随时查表 | [查询佣金 →](https://jlcglobal.me/commissions/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_commissions) |
| **俄语蓝海热搜词公开榜** | Ozon 俄语热搜飙升词周期性公开榜单，辅助选品与俄语埋词 | [查看热词 →](https://jlcglobal.me/trends/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_trends) |
| **极流跨境（JLCPro）云端工作台** | 多平台多店 AI 自动化上架、全店税改只读演练与利润护航工作台 | [进入工作台 →](https://jlcpro.cn/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_main) |

---

## GitHub 社区版 vs 极流跨境云端工作台（JLCPro）

如果你希望快速跑通本地自定义流水线或二次开发脚本，可以直接使用本仓库的开源代码与 `open-seller-skill/` 离线工具；如果需要在多店铺日常运营中省去环境维护、稳定执行全链路自动化与利润风控，可使用已实盘上线的 [极流跨境工作台（jlcpro.cn）](https://jlcpro.cn/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_main)：

- **俄语主图与文案生成 / 多店 0 元复用**：面向俄语买家习惯生成本地化标题、核心卖点、俄语主图与富内容详情页（11254），同平台多店可直接 0 元复用已生成的成品图文素材，降低重复制图成本。
- **类目与属性护栏**：自动匹配 Ozon / Wildberries / Yandex 官方类目与必填字典属性，提交前校验常见拒审项（如 9048 / 8229 / 10096 / 4180 / 11254），减少反复打回。
- **22% 税改只读演练与护绿标调价**：一键拉取在线商品批量筛查含税倒挂款与 ¥135 OGL 运费断崖陷阱款，先做只读演练不直接改价，并输出单次 ≤ 10% 的分步护绿标调价清单。
- **自动退亏损大促**：持续核对大促活动价与真实成本底线，自动识别并退出跌穿毛利红线的亏损大促，防止促销倒贴。
- **随身掌柜**：移动端随时查看店铺经营数据、异常提醒、税改与利润预警，随时随地掌握店铺状态并轻量批复。

| 能力项 | GitHub 社区版（本仓库本地运行） | 极流跨境云端工作台（[jlcpro.cn](https://jlcpro.cn/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_main)） |
| :--- | :--- | :--- |
| **部署与维护** | 需自行配置 Python / Node.js / 代理 / 模型 API | 浏览器打开即用，免运维，配合 [jlcglobal.me](https://jlcglobal.me/?utm_source=github_oss&utm_medium=readme&utm_campaign=oss_portal) 免费工具矩阵 |
| **支持平台与店铺** | Ozon 本地流水线与多店隔离脚本 | Ozon / Wildberries / Yandex 多平台多店协同管理 |
| **图文与本地化** | 本地调度生图与属性编译脚本 | 俄语主图与文案生成、富内容详情页排版、同平台多店 0 元复用成品素材 |
| **类目与合规护栏** | 本地规则与属性编译器 | 实时类目字典护栏 + 高频报错前置拦截（9048 / 8229 / 10096 / 11254 等） |
| **22% 税改与利润护航** | `open-seller-skill` 单品 CLI / MCP 离线测算 | 全店 22% 税改只读演练、¥135 断崖排查、≤10% 护绿标调价、自动退亏损大促 |
| **移动协同** | 本地命令行 / Web 界面 | 随身掌柜移动端巡检、经营预警与轻量批复 |

---

## 本地开源流水线说明（crossborder-ai-factory）

本仓库包含一套本地运行的货源采集 → Ozon 自动上架生产线。它的核心定位不是传统 ERP，而是将采集到的结构化商品数据稳定编译为可提交 Ozon 的标准资料包、俄语图文与属性配置。

## Windows 10/11：直接通过 Codex 安装

Windows 用户可以把仓库地址交给 Codex，让 Codex 克隆仓库后运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1
```

脚本会使用 `winget` 自动检查 Git、Python、Node.js 和 Codex CLI，安装项目依赖，构建当前工作台界面与 Edge 采集插件，然后启动工作台。完整说明见 [WINDOWS.md](WINDOWS.md)。不要直接跳过构建运行 GitHub 源码，否则被 `.gitignore` 排除的前端 `dist` 不存在，服务会显示旧版备用采集界面。

## 当前唯一主流程

真实执行顺序来自 `scripts/pipeline_runtime.py` 的 `PIPELINE_STEPS`（阶段 A 7 步 + 阶段 B 8 步，共 15 步）。除标注外，每步都是本地子进程或进程内函数，由 `scripts/run_batch.py` 编排；只有 `ecommerce_design` 和 `image_generation` 两步会把子任务委托给 Codex（对应 `.agents/skills/` 下的 skill）。

阶段 A（采集与可行性）：

1. `validate_source` — 校验 input/source.json 等采集输入。
2. `product_analysis` — `scripts/product_analysis_fast.py` 写 `output/product-analysis.json`。
3. `category_match` — `scripts/ozon_metadata_matcher.py --write` 写 `ozon-category.json` / `ozon-attributes.json`（阶段A预览）；`ozon-adapter/cli.py --fetch` 拉取实时类目元数据写 `ozon-category-attributes.json` / `ozon-category-tree.json`。
4. `variant_rules` — `variant-compatibility-checker/cli.py` 写 `output/platform-grouping-result.json`。
5. `measurements` — `pricing-engine/cli.py --write` 写 `cost-analysis.json` / `pricing-result.json`。
6. `offer_exists_check` — 进程内，写 `output/offer-id-precheck.json`。
7. `upload_feasibility` — 进程内，写 `output/upload-feasibility.json`（读 `ozon-attributes-final.json`，早期预检回退读 `ozon-attributes.json`）。

阶段 B（内容与提交）：

8. `product_positioning` — `scripts/product_positioning_agent.py --write` 写 `output/product-positioning.json`。
9. `ecommerce_design` — 先跑 `product_fact_merger` + `attribute_fill_input` + `image_source_preflight`（本地），再委托 Codex `$ozon-ecommerce-designer` 写 `ozon-ecommerce-design.json`。
10. `russian_copy` — `ozon_ecommerce_designer_contract.py --materialize` 投影出 `copy-ru.json` / `title-ru.json` / `ozon-tags.json` 等。
11. `field_completion` — `ozon-field-completion/cli.py` 生成最终 `ozon-tags.json` / `ozon-attributes-final.json` / `attribute-coverage-report.json`。
12. `image_plan` — materialize + `scripts/image_planner.py --write` 写 `image-plan.json`。
13. `image_generation` — 逐图位委托 Codex `$image-generator`，产出 `generated-images/` 与 `image-slot-results/`。
14. `image_qc` — `scripts/image_qc.py --hard-gate` 写 `image-qc-report.json`；通过后 field-completion 收尾 `rich-content.json` / `ozon-upload-config.json`。
15. `ozon_upload` — `scripts/multi_store_upload.py --execute` 按店铺隔离构建并提交，写 `store-publications.json`（SQLite 权威层）与 `output/store-runs/<店铺>/`。

用户点击“运行任务”后按上述 15 步自动流转；除 `ecommerce_design`/`image_generation` 的 Codex 委托外不增加人工确认。

## 当前正式产物

每个正式商品只读取自己的 `products/<product_id>/` 目录：

```text
products/<product_id>/
├── input/
│   ├── source.json
│   ├── sku-images/
│   ├── main-images/
│   └── detail-images/
├── output/
│   ├── product-analysis.json
│   ├── attribute-fill-input.json / attribute-fill-input.compact.json
│   ├── ozon-ecommerce-design.json
│   ├── copy-ru.json
│   ├── image-plan.json
│   ├── generated-images/
│   │   ├── variant-main/
│   │   └── detail/
│   ├── rejected-generation/
│   ├── image-qc-report.json
│   ├── ozon-attributes-final.json
│   ├── ozon-upload-config.json
│   └── ozon-draft.json
└── status.json
```

（实际产物不止这些；完整清单见 `scripts/pipeline_observability.py` 的 STEP_INPUTS / STEP_OUTPUTS。）

三个属性文件的职责，不要混淆：

- `output/ozon-attributes.json` — 阶段 A matcher 的匹配预览（旧格式）。
- `output/ozon-category-attributes.json` — `ozon-adapter` 拉取的实时类目元数据（raw）。
- `output/ozon-attributes-final.json` — 字段编译器输出的最终属性，**上传与校验一律读它**。

正式商品输入只允许来自工作台本次采集。对话附件、测试图片、旧审计目录、其他商品目录和生成输出都不能自动补入当前商品。

## 关键业务边界

- 不提交库存字段。
- 不调用库存、仓库、激活接口。
- 已收到 Ozon `task_id` 的店铺不重复创建。
- 每家店铺独立保存 offer、任务号、请求哈希、状态和错误。
- 单店失败不阻塞其他店。
- 单商品最多 10 个已选 SKU。
- 标题、描述、标签、颜色和属性远端字段必须使用自然俄文，不混中文取证说明。
- 商品尺寸和重量优先使用本次采集结构化数据；采集不到才估算。
- 重量和包装尺寸进入 Ozon payload 前必须编译成正确数字类型，整数要求向上取整。

## 当前代码职责

- `scripts/product_fact_merger.py`：商品事实合并。
- `scripts/attribute_fill_input.py`：生成属性填值输入。
- `scripts/ozon_ecommerce_designer_contract.py`：电商设计方案合同与校验。
- `scripts/ozon_attribute_compiler.py`：Ozon 属性确定性编译。
- `scripts/image_planner.py`：把电商设计方案编译成图片执行计划。
- `scripts/image_slot_scheduler.py` / `scripts/image_wave_executor.py`：图片槽位调度与并发执行。
- `scripts/run_batch.py`：批次流水线。
- `ozon-field-completion/`：资料包投影和字段补全。
- `ozon-uploader/`：上传前安全构建和多店提交。
- `collector/local-ingest/`：本地工作台和采集入口。
- `collector/edge-extension/`：货源商品采集浏览器插件。

## 测试原则

开发和测试不得调用 Ozon 创建、更新、只读回查或库存接口。真实提交只能由用户点击上传或明确开启自动上传触发。

推荐验证：

```bash
python3 -m py_compile scripts/run_batch.py scripts/image_planner.py scripts/ozon_attribute_compiler.py
./.venv/bin/python -m unittest discover -s tests -p 'test*.py'
```
