"""手撕 01：Scaled Dot-Product Attention + Multi-Head Attention（含因果 mask）

考点：
- attention 公式 softmax(QK^T / sqrt(d_k)) V，为什么除 sqrt(d_k)
- 多头拆分/合并的 reshape 与 transpose 维度顺序
- 因果 mask：未来 token 不可见（上三角置 -inf）
运行：python 01_attention.py
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F


def scaled_dot_product_attention(q, k, v, mask=None):
    # q,k,v: (B, heads, T, d_k)
    d_k = q.size(-1)
    scores = q @ k.transpose(-2, -1) / math.sqrt(d_k)   # (B,h,T,T)
    if mask is not None:                                 # mask: 1 可见 / 0 屏蔽
        scores = scores.masked_fill(mask == 0, float('-inf'))
    attn = F.softmax(scores, dim=-1)                     # 每行和为 1
    return attn @ v, attn                                # (B,h,T,d_k)


def causal_mask(T):
    # 下三角为 1（含对角），形状 (1,1,T,T) 便于广播
    return torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)


class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, n_heads):
        super().__init__()
        assert d_model % n_heads == 0
        self.h = n_heads
        self.d_k = d_model // n_heads
        self.d_model = d_model
        self.Wq = nn.Linear(d_model, d_model)
        self.Wk = nn.Linear(d_model, d_model)
        self.Wv = nn.Linear(d_model, d_model)
        self.Wo = nn.Linear(d_model, d_model)

    def forward(self, x, mask=None):
        B, T, _ = x.shape
        # 投影后拆头：(B,T,D) -> (B,T,h,d_k) -> (B,h,T,d_k)
        q = self.Wq(x).view(B, T, self.h, self.d_k).transpose(1, 2)
        k = self.Wk(x).view(B, T, self.h, self.d_k).transpose(1, 2)
        v = self.Wv(x).view(B, T, self.h, self.d_k).transpose(1, 2)
        out, _ = scaled_dot_product_attention(q, k, v, mask)
        # 合头：(B,h,T,d_k) -> (B,T,h,d_k) -> (B,T,D)
        out = out.transpose(1, 2).contiguous().view(B, T, self.d_model)
        return self.Wo(out)


def selftest():
    torch.manual_seed(0)
    B, H, T, D = 2, 4, 6, 8
    q, k, v = torch.randn(B, H, T, D), torch.randn(B, H, T, D), torch.randn(B, H, T, D)
    out, attn = scaled_dot_product_attention(q, k, v, causal_mask(T))
    assert out.shape == (B, H, T, D)
    assert torch.allclose(attn.sum(-1), torch.ones(B, H, T), atol=1e-5)   # 行和为 1
    upper = torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)
    assert torch.all(attn[..., upper] == 0)                              # 因果：未来权重为 0
    ref = F.scaled_dot_product_attention(q, k, v, is_causal=True)        # 对照官方实现
    assert torch.allclose(out, ref, atol=1e-5)
    mha = MultiHeadAttention(32, 4)
    assert mha(torch.randn(2, 6, 32), causal_mask(6)).shape == (2, 6, 32)
    print('01 attention OK')


if __name__ == '__main__':
    selftest()