# ✍️ 手撕代码系列（可运行 PyTorch）

> 大模型面试高频「手写实现」题。每题一个**独立可运行脚本**：逐行注释 + 自测断言 + 考点说明。先盖住代码自己写，再对照运行验证。
>
> 配套理论详解见 [../interview/](../interview/)，全栈原理见 [../stack/](../stack/)。

## 运行

```bash
pip install torch          # CPU 版即可
python run_tests.py        # 一键跑全部自测
python 01_attention.py     # 或单独跑某一题
```

## 题目与考点

| # | 文件 | 考点 | 自测验证 |
|---|------|------|----------|
| 01 | [01_attention.py](./01_attention.py) | Scaled Dot-Product / MHA、因果 mask、除 √d_k | 对照官方 SDPA、mask 上三角为 0 |
| 02 | [02_rope.py](./02_rope.py) | RoPE 旋转、相对位置不变性、模长守恒 | 同偏移分数相等、模长不变 |
| 03 | [03_norm.py](./03_norm.py) | LayerNorm vs RMSNorm | 对照 nn.LayerNorm |
| 04 | [04_lora.py](./04_lora.py) | LoRA 低秩旁路、B 置零、推理合并 | 合并前后等价、只训 A/B |
| 05 | [05_kv_cache.py](./05_kv_cache.py) | KV Cache 增量解码 | 增量结果 == 全量前向 |
| 06 | [06_sampling.py](./06_sampling.py) | temperature / top-k / top-p | top1 必选最大、nucleus 截断 |
| 07 | [07_bpe.py](./07_bpe.py) | BPE 合并规则训练 + 编码 | 编码可还原、学到高频合并 |

## 高频追问速记

- **为什么除 √d_k**：q·k 点积方差随 d_k 增大，除 √d_k 归一化，防 softmax 饱和梯度消失。
- **RoPE 为什么好**：注入相对位置、外推友好、不增参数；配合 NTK/YaRN 做长度外推。
- **RMSNorm 为什么省**：去掉均值统计，只做缩放，效果相当速度更快。
- **LoRA 为什么省显存**：优化器状态只针对可训练参数，A/B 极少 → 状态/梯度显存骤减。
- **KV Cache 为什么只存 K/V**：注意力只需当前 query 查历史 key/value，历史 Q 用完即弃。
- **top-p vs top-k**：top-k 固定个数；top-p 按概率质量自适应，分布尖锐时少留、平坦时多留。

## 进阶手撕（待补）

- FlashAttention 分块 + online softmax（伪实现）
- GEMM tiling（shared memory 分块）
- 投机解码草稿-校验
- Beam Search

> ⚠️ 教学简化版，生产请用官方算子/库（FlashAttention、cuBLAS、tiktoken 等）。欢迎补充真题与更优实现。