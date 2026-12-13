# ai-tone-cues — 找出「凭什么判有 AI 味」的证据

> Show **why** a text sounds AI-written — with countable, appealable cues. Never rewrites, never labels the author.

一句话：**市面上的工具都帮你「去 AI 味」，这个帮你「看清凭什么判有 AI 味」。**

你被说「这篇有 AI 味」，却不知道哪句、哪个词触发的？审稿人给结论却不给判据，你没法申诉？`ai-tone-cues` 把「AI 味」从一句空泛判断，拆成**可数、可反驳的判据清单**——每条附命中片段、原句、字位、和你能用来申诉的理由。

**它只标证据，不判归属，不改原文，不给 AI 率。**

## 什么时候用它

- 文章被判「有 AI 味」，你想知道**具体是哪些句子、哪些写法**触发的
- 审稿复核时，要一份**可申诉的判据清单**（逐条能反驳）
- 去 AI 味之前，先看清**判据**再决定改哪

## 安装

```bash
npx skills add creekstone-studio/ai-tone-cues
```

## 六类判据（AI tone cues）

| 判据 | 例子 |
|---|---|
| three-part parallelism 三段式排比 | 不仅…而且…更 |
| dash density 破折号堆叠 | 这项技术——颠覆传统——重塑格局 |
| vague attribution 模糊归因 | 研究表明 / 数据显示 / 专家称 |
| promotional adjectives 宣传性形容词 | 革命性 / 赋能 / 重塑格局 |
| abstract-noun stacking 抽象名词堆砌 | 维度 / 生态 / 闭环 / 抓手 |
| filler endings 空泛结尾 | 综上所述，具有重要意义 |

## 使用

```bash
# 1. 把文本整理成 JSONL，每行一段
echo '{"id": "A1", "text": "这不仅提升了效率，而且降低了成本。"}' > draft.jsonl

# 2. 运行标注
python3 scripts/annotate.py --input draft.jsonl --output cues.md --format md

# 3. 自检
python3 scripts/annotate.py --self-test
```

每条判据返回：判据名、命中片段、原句、起始字位、作者可申诉理由。

## 为什么是「只标不改」

判据命中是「值得看一眼」，不是「有罪」。人写也常用三段式和破折号；宣传词在行业分析里可能是准确术语。这个 skill 把**判定权从工具拿回给人**——工具只列证据，裁决由人做。

## 依据

判据表来自对「文章去 AI 味」工具生态的反查：改写侧已是红海（大量「一键去 AI 味」），但「告诉你凭什么判」的供给几乎空白。本 skill 取 humanizer 方法论的反转视角。

## License

MIT
