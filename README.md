# 规则快查库（wool_scripts + ikeLee）

在线页：<https://justin0406.github.io/proxy-rule-quickref/>   源码：<https://github.com/justin0406/proxy-rule-quickref>

把两份上游清单解析成可搜索的本地库，按应用名 → 安装链接：

| 来源 | 条数 | 端 | 说明 |
|---|---:|---|---|
| [fmz200/wool_scripts](https://github.com/fmz200/wool_scripts) `README-RULE.md` | 733 | Loon / QuanX / Surge / Egern | 单应用 split 模块，按首字母分 part |
| [fkingikelee/fkikelee](https://github.com/fkingikelee/fkikelee) `README.md` | 275 | Loon | 单目录 `lpx/`，按功能分类（去广告 254、功能增强 9…） |

数据抓取于 2026-12-04。

## 怎么用

| 方式 | 入口 | 说明 |
|---|---|---|
| 网页快查 | `index.html` | 单文件零外链；来源切换（全部 / fmz200 / ikeLee）+ 客户端切换 + 搜索 + 分类筛选；「安装」调起 App，「⇄」转成其他客户端 |
| 命令行 | `./wool 抖音` | `-s f` / `-s w` 限来源；`-c surge` 限端；`-i 133`、`-i F12` 按序号；`--install` 导入链；`--raw` 原始链；`--convert` 转换链；`--pack` 整包/依赖；`--list` 统计 |
| 表格 | `rules.csv` | wool 733 条，四端链接齐全 |
| 结构化 | `rules.json` / `rules-fk.json` | 脚本读取 |

```sh
./wool 12306                # 两个来源一起出
./wool -s f 开屏             # 只搜 ikeLee（含备注匹配）
./wool -c surge --install 知乎
./wool --pack               # 28 项合集 / 依赖
./wool -i F19 --convert     # ikeLee 条目转其他客户端
```

## 上游结构与导入链

### wool_scripts

| 客户端 | 路径 |
|---|---|
| Loon | `Loon/plugin/split/<part>/<Name>.lpx` |
| QuanX | `QuantumultX/rewrite/split/<part>/<Name>.snippet` |
| Surge | `Surge/module/split/<part>/<Name>.sgmodule` |
| Egern | 同 Surge 文件，仅安装入口不同 |

分区：`part!!`（广告联盟 1 条）、`part1`–`part5`（数字开头）、`partA`–`partZ`。各端文件名 stem 一致（733 条已逐条核对）。

```
Surge  https://api.boxjs.app/surge/install-module?url=<encoded raw>   → 302 → surge:///install-module
Egern  https://api.boxjs.app/egern/install-module?url=<encoded raw>
Loon   https://www.nsloon.com/openloon/import?plugin=<encoded raw>
QuanX  https://quantumult.app/x/open-app/add-resource?remote-resource=<JSON>
       {"rewrite_remote":["<raw>, tag=<名称>@奶思, update-interval=172800, opt-parser=false, inserted-resource=false, enabled=true"]}
```

### ikeLee

- 路径：`lpx/<Name>.lpx`，Loon 插件；导入统一走 `nsloon.com/openloon/import?plugin=`。
- 两个前置依赖：`Block_HTTPDNS.lpx`（拦截 HTTPDNS，让请求进入 Loon 的 DNS 框架）、`BlockAdvertisers.lpx`（广告平台拦截，**必须排在插件列表顶部**）。
- 配套：`BoxJs.lpx`、`Sub-Store.lpx`、`Script-Hub.lpx`、`Node_detection_tool.lpx`、`Auto_Join_TF.lpx`。

### Script-Hub（多端适配）

ikeLee 只有 Loon，wool 有 7 条只有 QuanX。页面每行的「⇄」和 CLI `--convert` 会生成 [Script-Hub](https://github.com/Script-Hub-Org/Script-Hub) 转换链接：

```
https://script.hub/file/_start_/<源文件 raw>/_end_/<名称>.<后缀>?type=<源类型>&target=<目标类型>
源类型：loon-plugin / surge-module / qx-rewrite
目标：surge-module（Surge、Egern）/ loon-plugin / stash-stoverride / shadowrocket-module
```

- 转换在本地完成：目标 App 先装 Script-Hub 模块（`modules/script-hub.surge.sgmodule`、`script-hub.loon.plugin`、`script-hub.stash.stoverride`、`script-hub.rocket.module`），远程链接每次更新由模块重新转换。
- `script.hub` 是假域名（公网 NXDOMAIN），**只有装了模块才会被拦截并转换**，普通浏览器打不开。
- QuanX 只能作来源，不能作目标。
- 缺当前客户端的条目会在列表里保留并标「仅 QuanX」，便于直接转换。
- 已验证（官方 Rewrite-Parser 本地跑）：Loon→Surge 输出含 `[Body Rewrite]` jq 与 `[Script]`；Surge→Loon、Loon Script v2→Surge 正常。
- 加密私有 `.lpx`（没有可读 `#!` 头）会被 Script-Hub 直接拒绝；本库 275 条 ikeLee 插件已逐条校验，全部明文（275/275），因此都能转。

## 已核实的坑

1. **wool 有 7 条只有 QuanX 版**：Clubmed、东方航空、EMS微信小程序、锦江荟APP、Stay、网易云、兴业生活。前 6 条可用 ⇄ 转成 Surge/Loon/Stash，网易云那条上游文件已 404。
2. **wool 上游 16 条 QuanX 导入链被截断**（名称含 `(`，Markdown 链接提前结束），本库按同模板重生成修复。
3. **wool 没有 Surge 整包模块**：`Surge/module/blockAds.sgmodule` 不存在；整包只有 Loon `blockAds.plugin`（约 538 款）和 QuanX `rewrite.snippet`。微博走单独的 `weibo.plugin` / `weibo.snippet`。
4. **ikeLee 只适用于 Loon**：Surge / Egern / QuanX 无法直接使用；页面在非 Loon 客户端下会显示「Loon」按钮，点按仍走 Loon 导入。
5. **ikeLee 上游 README 标题是 R.I.P iKeLee**，仓库可能已停更，失效条目自行排查。
6. 两个来源的同名模块**不要叠加**，整包与单条也不要同时启用。
7. 上游明确「不能或不能完全去广告」：抖音、今日头条、蜂巢、滴答清单、Taio、小米运动、Fileball、万年历、豆瓣信息流、虎牙、货拉拉、番茄小说、凯叔讲故事、银行类。

## 更新流程

```sh
cd <库目录>
curl -sL https://raw.githubusercontent.com/fmz200/wool_scripts/main/README-RULE.md -o README-RULE.md
curl -sL https://raw.githubusercontent.com/fkingikelee/fkikelee/main/README.md -o README-fkikelee.md
python3 parse.py        # → rules.json / rules.csv
python3 parse_fk.py     # → rules-fk.json
python3 build.py        # → index.html / packs.json
```

`parse_fk.py` 会校验分类标题里的条数与实际解析条数一致。

## 文件清单

```
README.md              本文档
README-RULE.md         wool 原文快照（1.2 MB / 733 条）
README-fkikelee.md     ikeLee 原文快照（105 KB / 275 条）
rules.json             wool 结构化数据
rules-fk.json          ikeLee 结构化数据
rules.csv              wool 表格版
packs.json             整包 / 依赖清单
index.html             单文件快查页（113 KB）
template.html          页面模板
help.html              使用须知页内容
parse.py / parse_fk.py 两套解析
build.py               页面生成
wool / wool.py         命令行查询
```

## 免责

规则来自第三方开源项目，可能失效或误杀；wool_scripts 作者要求不要在中国大陆平台传播其内容。使用后果自负。
