#!/usr/bin/env bash
# 用法：source scripts/me.sh <代号>
# 作用：给当前 shell 设定 git 提交身份（只影响这次会话，不影响别人）
# 代号与姓名在这里改：把 b / c 换成你队友的真名和邮箱

who="${1:-}"
case "$who" in
  hhm) name="黄贺鸣";  email="12511303@mail.sustech.edu.cn" ;;
  b)   name="刘沛轩";   email="12510223@mail.sustech.edu.cn" ;;
  c)   name="胡乐怡";   email="12310435@mail.sustech.edu.cn" ;;
  *)
    echo "用法: source scripts/me.sh <hhm|b|c>   （代号表见 scripts/me.sh 开头）"
    return 1 2>/dev/null || exit 1 ;;
esac
export GIT_AUTHOR_NAME="$name"    GIT_AUTHOR_EMAIL="$email"
export GIT_COMMITTER_NAME="$name" GIT_COMMITTER_EMAIL="$email"
echo "[me] 本次会话的提交身份 = $name <$email>"
