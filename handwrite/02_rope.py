"""手撕 02：RoPE 旋转位置编码（Rotary Position Embedding）

考点：
- 用旋转把绝对位置注入 q/k，使注意力分数只依赖相对位置 m-n
- 偶奇维度两两配对旋转，频率 inv_freq = 1/theta^(2i/d)
- 旋转保持向量模长不变
运行：python 02_rope.py
"""
import torch


def rope_freqs(dim, max_len, theta=10000.0):
    assert dim % 2 == 0
    inv_freq = 1.0 / (theta ** (torch.arange(0, dim, 2).float() / dim))  # (dim/2,)
    t = torch.arange(max_len).float()
    freqs = torch.outer(t, inv_freq)                                     # (max_len, dim/2)
    return torch.cos(freqs), torch.sin(freqs)


def apply_rope(x, cos, sin):
    # x: (B,H,T,D)，cos/sin: (max_len, D/2)
    T = x.shape[-2]
    cos = cos[:T].unsqueeze(0).unsqueeze(0)   # (1,1,T,D/2)
    sin = sin[:T].unsqueeze(0).unsqueeze(0)
    x1, x2 = x[..., 0::2], x[..., 1::2]
    out = torch.empty_like(x)
    out[..., 0::2] = x1 * cos - x2 * sin      # 旋转公式
    out[..., 1::2] = x1 * sin + x2 * cos
    return out


def _rotate_one(x, pos, cos, sin):
    c, s = cos[pos], sin[pos]
    x1, x2 = x[0::2], x[1::2]
    out = torch.empty_like(x)
    out[0::2] = x1 * c - x2 * s
    out[1::2] = x1 * s + x2 * c
    return out


def selftest():
    torch.manual_seed(0)
    B, H, T, D = 1, 2, 5, 8
    cos, sin = rope_freqs(D, 16)
    q = torch.randn(B, H, T, D)
    qr = apply_rope(q, cos, sin)
    assert torch.allclose(qr.norm(dim=-1), q.norm(dim=-1), atol=1e-5)   # 模长不变
    # 相对位置不变性：同一对 q/k 向量，偏移相同则分数相同
    qv, kv = torch.randn(D), torch.randn(D)
    score = lambda m, n: (_rotate_one(qv, m, cos, sin) * _rotate_one(kv, n, cos, sin)).sum()
    assert torch.allclose(score(3, 1), score(4, 2), atol=1e-4)          # 偏移都是 2
    assert not torch.allclose(score(3, 1), score(3, 0), atol=1e-4)      # 偏移不同则不同
    print('02 rope OK')


if __name__ == '__main__':
    selftest()