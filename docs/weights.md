# 权重清单（weights/ 不在 git 里，这里是可追踪的副本）

# 权重清单

| 模型 | 位置 | 大小 | 校验 | 说明 |
|---|---|---|---|---|
| VGGT-1B | `hf/hub/models--facebook--VGGT-1B/snapshots/*/model.safetensors` | 5.03 GB | 来自 HF，可重现 | `from_pretrained("facebook/VGGT-1B")` 直接可用 |
| VGGT-Omega | `VGGT-Omega/vggt_omega_1b_416_reproduce.pt` | **4.577 GB** | sha256 `e900833330eb0e57…`（与 ModelScope 公布的 hash 一致） | **官方 2026-09-18 补发的复现版 checkpoint**，本组六臂里的 A3/A5/A7 用它 |

## VGGT-Omega 为什么不在 HF 缓存里

`facebook/VGGT-Omega` 在 HuggingFace 上是 **gated=manual**（需要登录并接受 Meta 条款），
`hf-mirror.com` 对 gated 仓库直接返回 **403**，而 `huggingface.co` 在本机不通。
所以改从 **ModelScope 镜像**（`facebook/VGGT-Omega`）下载，并逐个文件做了 sha256 校验。

- 下载日志：`../logs/weight_download.log`
- 旧的、不完整的 HF 缓存目录保留作证据：`hf/hub/models--facebook--VGGT-Omega.broken-20261129`（36 KB，只有 LICENSE）

## 加载自检

```
torch.load(..., map_location="cpu")  ->  dict，1411 个张量，共 1.144 B 参数
torch 2.14.1+cu130，耗时 43.7 s
```

**代码里请用本地路径加载，不要再用 HF id：**

```python
CKPT = "/data/AI206/ai206group3/weights/VGGT-Omega/vggt_omega_1b_416_reproduce.pt"
state = torch.load(CKPT, map_location="cpu")
```

## 许可

`LICENSE.txt` 为 **FAIR Noncommercial Research License**（非商业研究用途）。
报告与 slides 中引用该权重时注明来源（facebook/VGGT-Omega）与许可类型。
