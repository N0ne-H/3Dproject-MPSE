# 运维脚本留档

这些是 2026-11-22 目录迁移时用的一次性脚本，留作审计与回滚参考，**日常不需要运行**。

| 文件 | 作用 |
|---|---|
| `migrate.sh` | git init + baseline commit → 数据/权重搬到 `/data` → symlink → 二次 commit |
| `fixup.sh` | 修 `data/_raw` 链接、清掉误入 git 的 `.venv/db/ply`、建 bare origin 与三个 clone |
| `fixup2.sh` | 重写 pre-commit 钩子、写 AGENTS.md 纪律、分发到三个 clone |
| `_premigration_tree.txt` | 迁移前的两层目录树快照（回滚时对照用） |

迁移产生的日志（`migration.log` / `fixup.log`）留在 `/data/AI206/ai206group3/`，不进 git（`*.log` 已忽略）。
