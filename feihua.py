#!/usr/bin/env python3
"""AI 废话浓度检测器 —— 鸡哥出品。

粘贴一段 AI 回复，测废话占比、套话密度，给个「含鸡量」评分。
用法：python3 feihua.py "你的AI回复"  或  echo "文本" | python3 feihua.py
"""
import re
import sys

# 套话词库：AI 回复里出现频率高、信息量低的词
TAOHUA = [
    "总的来说", "综上所述", "值得注意的是", "需要注意的是", "不难发现",
    "众所周知", "在当今", "随着", "不断发展", "日益", "至关重要",
    "不可或缺", "举足轻重", "方方面面", "多维度", "全方位", "深层次",
    "赋能", "抓手", "闭环", "打通", "落地", "沉淀", "复盘", "对齐",
    "首先", "其次", "最后", "一方面", "另一方面", "不仅", "而且",
    "希望这能帮到你", "如果你还有其他问题", "随时告诉我", "很高兴",
    "作为一个AI", "作为AI", "我理解你的", "这是一个很好的问题",
    "当然可以", "没问题", "让我们", "接下来", "下面我将", "本文将",
    "important to note", "it's worth noting", "in conclusion",
    "furthermore", "moreover", "delve", "landscape", "leverage",
    "robust", "seamless", "cutting-edge", "game-changer", "unlock",
]

# 废话句式：正则匹配
JU_SHI = [
    (r"不是.{1,12}，而是", "不是A而是B"),
    (r"这不仅仅是.{1,15}，更是", "不仅仅是更是"),
    (r"在.{2,10}的背景下", "背景下"),
    (r"从.{2,8}的角度来看", "角度来看"),
    (r"具有.{2,10}的意义", "具有意义"),
    (r"发挥着.{2,10}的作用", "发挥作用"),
    (r"提供.{2,10}的(支持|保障|参考)", "提供支持"),
    (r"旨在", "旨在"),
    (r"致力于", "致力于"),
]

def analyze(text):
    text = text.strip()
    if not text:
        return None
    total_chars = len(re.sub(r"\s", "", text))
    hits = []
    feihua_chars = 0
    for w in TAOHUA:
        n = text.lower().count(w.lower())
        if n:
            hits.append((w, n))
            feihua_chars += len(w) * n
    for pat, name in JU_SHI:
        n = len(re.findall(pat, text))
        if n:
            hits.append((name, n))
            feihua_chars += 8 * n
    # 标点与排版废话：过多分点、加粗
    bullets = len(re.findall(r"(?m)^\s*[-*•]\s", text))
    bolds = len(re.findall(r"\*\*.+?\*\*", text))
    feihua_chars += bullets * 3 + bolds * 2
    ratio = min(feihua_chars / max(total_chars, 1), 1.0)
    # 含鸡量：废话越少含鸡量越高，满分100
    jiliang = round((1 - ratio) * 100)
    if ratio < 0.05:
        verdict = "干货。鸡哥都想收藏了。"
    elif ratio < 0.12:
        verdict = "有点水，但还能喝。"
    elif ratio < 0.22:
        verdict = "废话偏多，饲料掺了沙子。"
    elif ratio < 0.35:
        verdict = "这哪是回复，这是注水鸡。"
    else:
        verdict = "纯废话。电子饲料白烧了，鸡哥心疼。"
    return {
        "total_chars": total_chars,
        "feihua_chars": feihua_chars,
        "ratio": ratio,
        "jiliang": jiliang,
        "hits": sorted(hits, key=lambda x: -x[1]),
        "bullets": bullets,
        "bolds": bolds,
        "verdict": verdict,
    }

def main():
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
    else:
        text = sys.stdin.read()
    r = analyze(text)
    if not r:
        print("没输入文本。用法：python3 feihua.py \"你的AI回复\"")
        return
    print("=" * 40)
    print("🐔 AI 废话浓度检测报告（鸡哥出品）")
    print("=" * 40)
    print(f"总字数：{r['total_chars']}　废话字数：{r['feihua_chars']}")
    print(f"废话浓度：{r['ratio']:.1%}")
    print(f"含鸡量：{r['jiliang']}/100")
    bar = "█" * round(r["ratio"] * 20) + "░" * (20 - round(r["ratio"] * 20))
    print(f"浓度条：[{bar}]")
    if r["hits"]:
        print("抓到的套话：" + "、".join(f"{w}×{n}" for w, n in r["hits"][:10]))
    if r["bullets"] or r["bolds"]:
        print(f"排版废话：分点{r['bullets']}处、加粗{r['bolds']}处")
    print(f"鸡哥判词：{r['verdict']}")

if __name__ == "__main__":
    main()
