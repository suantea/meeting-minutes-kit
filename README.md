# M2 · 会议纪要自动化流程：三层提炼法

![License](https://img.shields.io/badge/license-MIT-blue.svg) ![Python](https://img.shields.io/badge/python-3.8%2B-3776ab.svg) [![CI](https://github.com/suantea/meeting-minutes-kit/actions/workflows/test.yml/badge.svg)](https://github.com/suantea/meeting-minutes-kit/actions/workflows/test.yml) ![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

![demo](assets/demo.png)

> 把"开完会花 2.5 小时整理纪要"压到 20 分钟。
> 适用：所有"会后要出纪要 + 要出待办"的场景（周会、项目会、评审会、例会）。
> 作者：自用 20+ 次后整理。免费使用，可随意转发。

---

## 一、核心流程（3 步）

```
① 开会时只录音，不记笔记
        ↓
② 转写成文字（任意转写工具）→ 把转写稿 + 02-AI指令模板.md 喂给任意 AI
        ↓
③ AI 输出三层结构 → 本地跑 tools/build_minutes.py → 正式纪要 + 可勾选待办清单
        ↓
④ 人工只核一件事：待办的"责任人"逐条对一遍（8 分钟）
```

**全程 20 分钟内出稿，且待办可以直接复制进表格/工单系统。**

---

## 二、三层结构（本方法的灵魂）

| 层 | 写什么 | 关键约束 |
|---|---|---|
| 结论 | 定了什么 | ≤3 条；区分"已拍板/附条件同意/仅表态" |
| 待办 | 谁，做什么，什么时候前 | 责任人不明确写"未指名"，不许猜 |
| 悬而未决 | 讨论了但没定的 | 每条标"卡在哪一环" |

**为什么不是"总结全文"**：开放指令只能得到换了说法的流水账；三层一固定，AI 就从"复述"变成"提炼"。

**为什么"未指名"不许猜**：口语里"这个我来吧""回头我看看"根本分不清是谁，AI 猜错 → 事后没人认领 → 烂尾。留空 + 人工核一遍，比错的好。

---

## 三、工具说明

### 文件清单

| 文件 | 作用 |
|---|---|
| `02-AI指令模板.md` | 三层结构指令（标准版 + 进阶版），直接复制给任意 AI |
| `tools/build_minutes.py` | 本地脚本：把 AI 输出的三层文本拆成正式纪要 + 可勾选待办（md）+ 待办（csv） |
| `示例/转写稿-供应商季度评审.txt` | 完整示例输入（口语转写稿） |
| `示例/AI三层输出-供应商季度评审.txt` | 对应示例输出（AI 按模板产出） |
| `示例/生成结果/` | 脚本跑出来的成品（纪要.md + 待办.md + 待办.csv） |

### 快速开始

```bash
# 1. 把 AI 按模板输出的三层文本存成 .txt（或直接喂 AI 让它存出来）
# 2. 跑脚本
python3 tools/build_minutes.py 示例/AI三层输出-供应商季度评审.txt --out ./output

# 3. 出稿前人工核一遍"未指名"的待办，把责任人填上
```

脚本特点：
- **纯离线**：Python 标准库，无网络依赖，涉密会议也能用
- **待办可勾选**：md 版是 `- [ ]` 复选框，直接贴进任何 md 工具
- **待办可进表格**：csv 版（带责任人/事项/期限/状态列），Excel/WPS 直接打开

---

## 四、什么时候不要用

| 情况 | 原因 | 替代 |
|---|---|---|
| 会议没录音 / 没转写 | 没有输入 | 人工记 + 本结构手动填 |
| 转写质量差（抢话/口音/噪音重） | 方法本身没问题，输入先坏了 | 换转写工具 / 人工先清洗 |
| 涉密会议 | 云端 AI 有外流风险 | 本地模型，或全程人工 |
| 纯讨论无结论的会 | 三层里两层都是空的 | 只出"悬而未决 + 下一步" |
| 需要判断"这个决定对不对" | AI 只做事实整理，不做判断 | 判断永远是你自己的事 |

---

## 五、一个诚实的说明

**这套方法能省时间，但省的是"搬运"，不省"判断"。**

它能做到：
- 把 2.5 小时压到 20 分钟（转写 + 模板 + 脚本 + 核对）
- 产出可直接用的纪要 + 待办清单
- 待办能进表格/工单系统

它做不到：
- 替你决定"这个该不该定"
- 替你判断"谁的方案更好"
- 识别转写稿里的错误（错在哪它不知道）

**AI 负责整理，判断永远是你的事。**

---

## 六、自检表（用 10 次后回答）

| 问题 | 是 / 否 |
|---|---|
| 每次出稿是否 ≤30 分钟（含人工核对）？ | |
| "未指名"待办是否每次都核过？ | |
| 有没有发生"没人认领"的待办？（有 = 没核责任人） | |
| 悬而未决是否标了"卡在哪"？（没标 = 模板被改过） | |

> 本说明由 AI 辅助整理，方法经本人实际使用验证。

---

## 附：安装（可选）

脚本无第三方依赖。想固定到 PATH：

```bash
mkdir -p ~/.bin
cp tools/build_minutes.py ~/.bin/
# 确认 ~/.bin 在 PATH 里
```

---

## 更多作品

本仓库是 [suantea 作品集](https://suantea.github.io/portfolio/) 的一部分。

- [ai-doc-kit](https://github.com/suantea/ai-doc-kit) · 长文档三层拆解 + PDF 拆页
- [file-organizer](https://github.com/suantea/file-organizer) · 文件自动归档（可撤销）
- [writing-checklist](https://github.com/suantea/writing-checklist) · AI 写作自检清单 + 体检脚本
- [ai-tool-guide](https://github.com/suantea/ai-tool-guide) · AI 工具选型对照表
- [tietie-virus](https://github.com/suantea/tietie-virus) · 防艾科普桌游 + 平衡仿真

> 全部作品免费开源（MIT）。
