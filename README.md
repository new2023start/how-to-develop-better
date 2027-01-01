# 循证个人发展指南

> 用最少的钱、时间和精力，换回最多的认知、决策和长期持续性

[![License: CC BY 4.0](https://img.shields.io/badge/正文-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![License: MIT](https://img.shields.io/badge/代码-MIT-blue.svg)](LICENSE-CODE)
[![Status](https://img.shields.io/badge/状态-v1.0-blue.svg)](CHANGELOG.md)
[![Inspired by](https://img.shields.io/badge/参考-HowToLiveBetter-3451b2.svg)](https://github.com/eternity4719/HowToLiveBetter)

## 这是什么

按性价比排序的个人发展指南：每条建议写清花掉什么、换回什么、证据有多硬。

不用全做：这是一份按性价比排好的备选单，不是任务清单——**挑走一两条就算数**。

每条都标注了证据等级（[A/B/C](#证据等级)）、成本标签和可查来源。**来源尽量给到能查的出处**（作者 + 年份 + 标题 + 期刊/出版社）；确实只有共识或行业实践的，证据等级就标 B 或 C，不假装是硬证据。

## 先读这个：只读 12 条

252 条不必通读。[**只读这 12 条**](book/README.md) —— 每章性价比最高的一条，一页纸读完全书主干。读完想深挖，再进各章。

## 跟原书 HowToLiveBetter 的关系

本项目格式参考 [eternity4719/HowToLiveBetter](https://github.com/eternity4719/HowToLiveBetter)（CC BY 4.0 + MIT，已授权 fork 衍生）。

**差异化定位**：
- 原书生活向（健康 / 钱 / 法律 / 家庭）→ 本书发展向（学习 / 思维 / AI / 持续性）
- 实战来源：AI 助手规则 / 个人长期记忆 / 决策记录 / 学习提炼

## 12 节目标目录

| # | 节名 | 一句话概述 | 当前条数 | 距 v1.0 缺口 |
|---|---|---|---|---|
| 1 | 不要瞎学 | 选什么的成本-收益，避免无的放矢| 25 | 0 |
| 2 | 不要瞎忙 | 时间精力分配，防打断 / 防切换| 20 | 0 |
| 3 | 不要瞎读书 | 阅读的成本-收益，先看结构再读| 20 | 0 |
| 4 | 不要瞎思考 | 思维框架，第一性原理 / MECE| 20 | 0 |
| 5 | 不要瞎决策 | 决策系统，决策记录格式| 20 | 0 |
| 6 | 不要瞎记录 | 知识管理，markdown + 个人笔记系统| 20 | 0 |
| 7 | 不要瞎努力 | 习惯 vs 决心，微习惯| 20 | 0 |
| 8 | 不要瞎防御 | 思维陷阱，沉没成本等| 20 | 0 |
| 9 | 不要瞎求助 | 人际网络，提问边界| 20 | 0 |
| 10 | 不要瞎 AI | 个人 AI 助手搭建| 25 | 0 |
| 11 | 不要瞎健康 | 身体 vs 发展，久坐 / 睡眠| 22 | 0 |
| 12 | 不要瞎持续 | 长期持续性本身，反烂尾| 20 | 0 |

每节目标 **20-30 条**，按性价比排序（成本低、收益大的排在前面）。缺口由 `scripts/check.py` 自动核对。

## 当前进度

<!-- AUTO:PROGRESS -->
- ✅ **v1.0**：12 节各 ≥20 条（当前 12 节达标，共 **252 条**） + 只读 12 条入口 + 章内速览 + 检索页 + PDF + AI skill
<!-- /AUTO:PROGRESS -->

完整正文见 [第 1 节](book/01-不要瞎学.md) · [第 2 节](book/02-不要瞎忙.md) · [第 3 节](book/03-不要瞎读书.md) · [第 4 节](book/04-不要瞎思考.md) · [第 5 节](book/05-不要瞎决策.md) · [第 6 节](book/06-不要瞎记录.md) · [第 7 节](book/07-不要瞎努力.md) · [第 8 节](book/08-不要瞎防御.md) · [第 9 节](book/09-不要瞎求助.md) · [第 10 节](book/10-不要瞎AI.md) · [第 11 节](book/11-不要瞎健康.md) · [第 12 节](book/12-不要瞎持续.md)

> 历史：v0.1 骨架草稿见 [`book/_archive/v0.1-draft.md`](book/_archive/v0.1-draft.md)。

## 怎么读

1. 先读 [只读这 12 条](book/README.md)，挑走 1-2 条落地
2. 想知道某一类怎么用 → 进对应章节，看「本章速览」表挑
3. 想知道证据有多硬 → 看条目的**证据等级**和**来源**

## 怎么贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。三步：Issue 提需求 → PR 直接改 `book/NN-*.md` → 跑 `python scripts/check.py` 必须全绿。

## 条目格式模板

每条按以下结构写（正文里条目标题统一用 `####`，模板已对齐）：

```markdown
#### N. 动词开头的一句话标题
<!-- 成本标签: 钱=0/少/中/多 时间=少/中/多 毅力=否/中/些/是 收益=大/中/小 口径=时间/金钱/健康/死亡率 -->
- **成本**：...
- **说人话**：...
- **收益**：...
- **证据等级**：A / B / C
- **来源**：作者 (年份). 标题. 期刊/出版社.
- **备注**：争议 / 适用人群 / 例外
```

字段与枚举由 `scripts/check.py` 强制校验（10 项检查），不一致直接挂 CI。

## 证据等级

| 等级 | 含义 | 使用门槛 |
|---|---|---|
| **A** | 直接支持本条主要结论的同行评议研究、系统综述 / 元分析或正式指南 | 来源必须带**年份**，能查到；正文写清研究边界 |
| **B** | 方法专著、官方工程实践、叙述性综述、跨研究共识或间接证据 | 来源能查到，但不冒充直接的效果试验 |
| **C** | 本地经验规则、个案、机制推断或适用面很窄的建议 | 必须写适用边界，不当普遍定律 |

## 成本标签枚举

唯一口径（`scripts/check.py` 校验，模板与正文一致）：

| 维度 | 取值 |
|---|---|
| 钱 | `0` / `少` / `中` / `多` |
| 时间 | `少` / `中` / `多` |
| 毅力 | `否` / `中` / `些` / `是` |
| 收益 | `大` / `中` / `小` |
| 口径 | `时间` / `金钱` / `健康` / `死亡率` |

## 校验

```bash
python scripts/check.py          # 10 项结构与口径检查，全绿才算合格
python scripts/check.py --json   # 机器可读输出
```

CI 每次 push/PR 自动跑（见 [`.github/workflows/check.yml`](.github/workflows/check.yml)）。

## 衍生工具

- **检索页**：[`docs/index.html`](docs/index.html) —— 全书条目的离线搜索与筛选（章节 / 收益 / 成本 / 证据等级）
- **PDF**：`python scripts/build_pdf.py` → `dist/how-to-develop-better.pdf`
- **AI skill**：[`skills/how-to-develop-better/SKILL.md`](skills/how-to-develop-better/SKILL.md) —— 让 AI 按这本书的口径给你挑建议

## 常见问题

**Q：我时间不多，读什么？**
[只读这 12 条](book/README.md) —— 每章性价比最高的一条，一页纸。别的都可以先放一边。

**Q：252 条我读不完，用不上怎么办？**
这不是任务清单，是备选单。**挑走 1-2 条落地就算数**。用 [检索页](docs/index.html) 按你眼下的问题筛，比从头读快得多。

**Q：证据等级 C 是不是等于没用？**
C 是「直接证据不足的经验规则或间接推论」，可以用来做小成本试验，不适合当普遍定律或高风险决策的唯一依据。A / B / C 表示证据与本条结论的关系，不表示这条建议有没有用。

**Q：条目里的数字都可当作研究结论吗？**
不能一概而论。研究数字必须能在同条来源中核对，并连同样本、研究设计和适用范围理解；「先试十题」「十二周一个阶段」这类经验阈值只是操作示例，不是实验测出的最佳剂量。A 级来源必须带年份，但 CI 只能检查结构，不能代替逐条事实审校。

**Q：能拿去商用、二次创作吗？**
正文 CC BY 4.0（署名即可），代码与 scripts 是 MIT。见 [许可](#许可)。

**Q：我怎么贡献一条？**
看 [CONTRIBUTING.md](CONTRIBUTING.md)：Issue 提需求 → PR 改 `book/NN-*.md` → 本地跑 `python scripts/check.py` 全绿再推。条目模板、成本标签枚举、证据等级门槛都在 [CONTRIBUTING](CONTRIBUTING.md) 里写死了，照抄就行。

**Q：怎么搜 / 怎么打印？**
[docs/index.html](docs/index.html) 双击即用（离线，无需起服务）；`python scripts/build_pdf.py` 导出 PDF 到 `dist/`。

## 社区与路线图

参与：Issue 提需求与纠错，PR 直接改正文（流程见 [CONTRIBUTING.md](CONTRIBUTING.md)）；想法与讨论走 GitHub Discussions。

| 版本 | 内容 | 状态 |
|---|---|---|
| v1.0 | 252 条成书 + 只读 12 条入口 + 章内速览 + 检索页 + PDF + AI skill + CI | ✅ 当前 |
| v1.1 | 外部来源链接抽查、重点条目补反例与失败信号 | 计划中 |
| v2.0 | 每章一份 4 周落地包（把条目排成日程）、每条补「反例与失败信号」 | 计划中 |
| 长期 | 社区共建、英文版、条目间的冲突仲裁 | — |

## 许可

- 正文：[CC BY 4.0](LICENSE)
- 代码 / scripts：[MIT](LICENSE-CODE)
- 格式参考：[eternity4719/HowToLiveBetter](https://github.com/eternity4719/HowToLiveBetter)

## 联系

Issue / Discussion 即可。版本变化见 [CHANGELOG.md](CHANGELOG.md)。
