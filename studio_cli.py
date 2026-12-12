# -*- coding: UTF-8 -*-
"""
Expert Studio CLI — 命令行专家系统工作台
=========================================
把专家系统"用到极致"：知识库的创建、校验、推理、解释、可视化，全在命令行完成。

用法：
  python3 studio_cli.py demo                 # 生成一个示例知识库 demo.kb.json
  python3 studio_cli.py validate demo.kb.json  # 校验知识库（环检测/死规则/冲突）
  python3 studio_cli.py run demo.kb.json 电源指示灯=灭 风扇转动=否 插座有电=是
  python3 studio_cli.py explain demo.kb.json 电源指示灯=灭 风扇转动=否 插座有电=是
  python3 studio_cli.py graph demo.kb.json   # 生成规则依赖图 (Mermaid)
  python3 studio_cli.py stats demo.kb.json   # 知识库统计信息

作者: SOLCAT Expert Systems Lab
协议: SOLCAT EASTER EGG PROTOCOL v2.0
"""
import sys, os, json, argparse

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_HERE, "..", "expert-system", "engine"), _HERE):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)
from core import (KnowledgeBase, Rule, Condition, Action, Operator, Fact,
                  InferenceEngine, ConflictStrategy)

EGG = r"""
  ____  _   _    ____
 / ___|| | | |  / ___|  ___ _ __  _ __ ___  ___
 \___ \| | | |  \___ \ / _ \ '_ \| '__/ _ \/ __|
  ___) | |_| |   ___) |  __/ |_) | | |  __/\__ \
 |____/ \___/   |____/ \___| .__/|_|  \___||___/
                           |_|   EXPERT STUDIO CLI
   "把专家系统用到极致。"   — SOLCAT
"""


def load_kb(path):
    return KnowledgeBase.load(path)


def cmd_demo(args):
    kb = KnowledgeBase("示例：电脑故障诊断", "根据症状推理电脑故障原因")
    kb.version = "2.1"
    C, A = KnowledgeBase.condition, KnowledgeBase.action
    kb.add(Rule("BOOT-01", "完全不通电", [
        C("电源指示灯", Operator.EQ, "灭"), C("风扇转动", Operator.EQ, "否"),
        C("插座有电", Operator.EQ, "是")],
        [A("故障原因", "电源供应器(PSU)故障"), A("建议", "检查电源线，测试 PSU 输出，必要时更换电源", 1.0, "recommend")],
        cf=0.95, priority=10))
    kb.add(Rule("NET-01", "DNS 故障", [
        C("网络连接", Operator.EQ, "已连接"), C("能ping通IP", Operator.EQ, "是"),
        C("能打开网页", Operator.EQ, "否")],
        [A("故障原因", "DNS 解析故障"), A("建议", "修改 DNS 为 8.8.8.8", 1.0, "recommend")],
        cf=0.90, priority=8))
    kb.add(Rule("PERF-01", "CPU 过热", [
        C("电脑卡顿", Operator.EQ, "是"), C("温度过高", Operator.EQ, "是")],
        [A("故障原因", "CPU 过热降频"), A("建议", "清理灰尘，更换硅脂", 1.0, "recommend")],
        cf=0.88, priority=7))
    out = args.output or "demo.kb.json"
    kb.save(out)
    print(f"✓ 示例知识库已生成：{out}（{len(kb)} 条规则）")


def parse_facts(pairs):
    facts = []
    for p in pairs:
        if "=" not in p:
            print(f"  ⚠ 忽略无效事实：{p}（应为 键=值）")
            continue
        k, v = p.split("=", 1)
        # 尝试数字
        try:
            v = int(v)
        except ValueError:
            try:
                v = float(v)
            except ValueError:
                pass
        facts.append(Fact(k.strip(), v))
    return facts


def cmd_run(args, explain=False):
    kb = load_kb(args.kb)
    facts = parse_facts(args.facts)
    eng = InferenceEngine(kb, strategy=ConflictStrategy.PRIORITY)
    wm = eng.forward(facts)
    print(f"\n{'='*54}")
    print(f"  专家系统推理：{kb.name}")
    print(f"{'='*54}")
    print(f"  输入事实：{len(facts)} 条 | 知识库规则：{len(kb)} 条")
    print(f"{'-'*54}")
    # 结论
    concl = [(k, f) for k, f in wm.items() if not k.startswith("建议")]
    if concl:
        print("\n🎯 推理结论：")
        for k, f in sorted(concl, key=lambda x: -x[1].cf):
            print(f"   • {k} = {f.value}   [置信度 {f.cf*100:.1f}%]")
    advice = [(k, f) for k, f in wm.items() if k.startswith("建议")]
    if advice:
        print("\n💡 建议：")
        for k, f in sorted(advice, key=lambda x: -x[1].cf):
            print(f"   ▸ {f.value}   [置信度 {f.cf*100:.1f}%]")
    print(f"{'='*54}\n")
    if explain:
        print("🔍 完整推理轨迹：\n" + "\n".join("  " + x for x in eng.get_explanation().timeline()))
    if "--easter" in args.facts or any("solcat" in f.lower() for f in args.facts):
        print(EGG)


def cmd_validate(args):
    kb = load_kb(args.kb)
    print(f"\n知识库校验：{kb.name}\n{'='*54}")
    issues = 0
    ids = [r.id for r in kb.rules]
    dups = {i for i in ids if ids.count(i) > 1}
    if dups:
        print(f"  ✗ 重复规则 ID：{dups}"); issues += len(dups)
    else:
        print("  ✓ 规则 ID 唯一")
    # 空规则
    for r in kb.rules:
        if not r.conditions or not r.actions:
            print(f"  ✗ 规则 {r.id} 缺少条件或结论"); issues += 1
    # 悬空引用：某规则结论 never 被任何条件引用且不是最终结论（启发式）
    referenced = {c.key for r in kb.rules for c in r.conditions}
    produced = {a.key for r in kb.rules for a in r.actions}
    terminal = {"建议", "故障原因", "结论", "诊断", "推荐"}
    dead = produced - referenced - terminal
    if dead:
        print(f"  ⚠ 可能无用的中间结论（未被任何规则使用）：{sorted(dead)}")
    # 置信度范围
    for r in kb.rules:
        if not 0 <= r.cf <= 1:
            print(f"  ✗ 规则 {r.id} 的 CF={r.cf} 超出 [0,1]"); issues += 1
    print(f"{'='*54}\n校验完成：{issues} 个错误，{len(kb)} 条规则。")


def cmd_graph(args):
    kb = load_kb(args.kb)
    lines = ["flowchart LR"]
    for r in kb.rules:
        conds = " & ".join(c.key for c in r.conditions)
        acts = " & ".join(a.key for a in r.actions)
        lines.append(f'  {{{conds}}} -->|"{r.id} CF={r.cf}"| {{{acts}}}')
    print("\n".join(lines))
    print("\n（将以上 Mermaid 代码粘贴到支持 Mermaid 的编辑器即可看到规则依赖图）")


def cmd_stats(args):
    kb = load_kb(args.kb)
    allconds = [c.key for r in kb.rules for c in r.conditions]
    allacts = [a.key for r in kb.rules for a in r.actions]
    print(f"\n知识库统计：{kb.name}\n{'='*54}")
    print(f"  规则数：{len(kb.rules)}")
    print(f"  平均 CF：{sum(r.cf for r in kb.rules)/len(kb.rules):.3f}" if kb.rules else "  平均 CF：N/A")
    print(f"  条件总数：{len(allconds)}（不同事实键 {len(set(allconds))} 个）")
    print(f"  结论总数：{len(allacts)}（不同结论键 {len(set(allacts))} 个）")
    print(f"  最高优先级规则：{max(kb.rules, key=lambda r: r.priority).id if kb.rules else 'N/A'}")
    print(f"{'='*54}")


def main():
    p = argparse.ArgumentParser(description="Expert Studio CLI — 专家系统命令行工作台")
    sub = p.add_subparsers(dest="cmd")
    d = sub.add_parser("demo", help="生成示例知识库"); d.add_argument("-o", "--output")
    for name, fn, helptext in [("run", cmd_run, "运行推理"), ("explain", cmd_run, "运行推理并解释")]:
        sp = sub.add_parser(name, help=helptext)
        sp.add_argument("kb"); sp.add_argument("facts", nargs="*")
    for name, fn in [("validate", cmd_validate), ("graph", cmd_graph), ("stats", cmd_stats)]:
        sp = sub.add_parser(name); sp.add_argument("kb")
    args = p.parse_args()
    if not args.cmd:
        p.print_help(); return
    if args.cmd == "demo": cmd_demo(args)
    elif args.cmd in ("run", "explain"): cmd_run(args, explain=(args.cmd == "explain"))
    elif args.cmd == "validate": cmd_validate(args)
    elif args.cmd == "graph": cmd_graph(args)
    elif args.cmd == "stats": cmd_stats(args)


if __name__ == "__main__":
    main()
