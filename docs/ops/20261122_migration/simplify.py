import pathlib, textwrap

R = pathlib.Path("/data/AI206/ai206group3/track2")

# ---------- 1. docs/OWNERS.md 改成「谁都能改」 ----------
(R / "docs/OWNERS.md").write_text("""# 谁能改什么（极简版）

## 结论：代码谁都能改

`track2/` 下**所有代码、配置、文档，三个人都可以直接改**，不需要事先打招呼，不需要开分支，不需要等谁批准。

## 只有两条硬约束（不是权限，是数据完整性）

| 约束 | 原因 |
|---|---|
| `results/*.jsonl` **只能由评测脚本写**，不许手工编辑 | 它是报告里每个数字的唯一来源；手改一行就失去可追溯性（评分细则：追不到命令的数字不得分） |
| `datasets/raw/` **只读** | 原始数据重下很贵；南头新照片走 `datasets/raw/nantou/_inbox/` |

## 目录怎么用

| 目录 | 用途 |
|---|---|
| `track2/` | **唯一的代码目录**，三个人共用，直接改、直接推 main |
| `repo/track2.git/` | origin，git 自己管，谁都不进去 |
| `datasets/` `weights/` `cache/` | 数据/权重/缓存，不进 git |

## 提交前必须做的两件事

1. `git pull --rebase`（先把别人的改动接上，否则推不上去）
2. `source scripts/me.sh <你的名字>`（让你的提交记在自己名下，报告里的贡献声明要用）
""", encoding="utf-8")
print("OWNERS.md 已改")

# ---------- 2. AGENTS.md：替换纪律段 ----------
p = R / "AGENTS.md"
s = p.read_text(encoding="utf-8") if p.exists() else ""
marker = "## 分支与提交纪律"
head = s.split(marker)[0].rstrip() if marker in s else s.rstrip()

new_rules = """

## 协作纪律（极简版：谁都能改，但按这个来）

- **不建分支，直接在 `main` 上改、直接 push。** 没有 merge 这一步。
- 开工第一件事：`git pull --rebase`
- 开工第一件事之二：`source scripts/me.sh <你的名字>`（设定提交身份，让 git history 记在你名下）
- 提交小而频：改完一小步就 `git add -A && git commit -m "..."`；不要攒半天一次大提交
- push 被拒（`non-fast-forward`）：`git pull --rebase` 再 `git push`，不要 `push -f`
- **改之前先 `git status -s`**：同一个目录三个人共用，别人的未提交改动会显示在你这里
- `results/*.jsonl` 只能由评测脚本写，不许手改
- `datasets/raw/` 只读；南头新照片放 `datasets/raw/nantou/_inbox/`
- 提交前跑 `python -m track2.selftest`（pre-commit 钩子会自动拦失败的提交）
- 不许 `git push -f`；不许 `git checkout -- .`（会连别人的未提交改动一起清掉）
"""
p.write_text(head + new_rules, encoding="utf-8")
print("AGENTS.md 已改，长度 =", len(head + new_rules))

# ---------- 3. scripts/me.sh ----------
me = R / "scripts" / "me.sh"
me.write_text("""#!/usr/bin/env bash
# 用法：source scripts/me.sh <代号>
# 作用：给当前 shell 设定 git 提交身份（只影响这次会话，不影响别人）
# 代号与姓名在这里改：把 b / c 换成你队友的真名和邮箱

who="${1:-}"
case "$who" in
  hhm) name="黄贺鸣";  email="12511303@mail.sustech.edu.cn" ;;
  b)   name="队友1";   email="teammate1@ai206.local" ;;
  c)   name="队友2";   email="teammate2@ai206.local" ;;
  *)
    echo "用法: source scripts/me.sh <hhm|b|c>   （代号表见 scripts/me.sh 开头）"
    return 1 2>/dev/null || exit 1 ;;
esac
export GIT_AUTHOR_NAME="$name"    GIT_AUTHOR_EMAIL="$email"
export GIT_COMMITTER_NAME="$name" GIT_COMMITTER_EMAIL="$email"
echo "[me] 本次会话的提交身份 = $name <$email>"
""", encoding="utf-8")
me.chmod(0o755)
print("scripts/me.sh 已写")