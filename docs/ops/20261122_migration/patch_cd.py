p = "/data/AI206/ai206group3/track2/track2/check_data.py"
s = open(p, encoding="utf-8").read()
if "import os" not in s:
    s = s.replace("import json\n", "import json\nimport os\n", 1)
helper = '''
def _find_scenes(root):
    """返回所有含 gt_poses.npy 的目录。

    必须用 os.walk(followlinks=True)：pathlib 的 rglob 不会跟进符号链接目录，
    而迁移后 data/_raw 与 data/<dataset> 都是 symlink，rglob 会扫不到任何场景。
    """
    out = set()
    for dirpath, _dirnames, filenames in os.walk(root, followlinks=True):
        if "gt_poses.npy" in filenames:
            out.add(Path(dirpath))
    return out


'''
if "_find_scenes" not in s:
    s = s.replace("def check_scene(", helper + "def check_scene(", 1)
old = '    scenes = sorted({p.parent for p in args.root.rglob("gt_poses.npy")})'
new = '    scenes = sorted(_find_scenes(args.root))'
if old not in s:
    old2 = "    scenes = sorted({p.parent for p in args.root.rglob('gt_poses.npy')})"
    if old2 in s:
        old = old2
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)
print("patched:", "_find_scenes(" in s, new in s)