"""手撕 05：KV Cache 自回归解码

考点：
- 缓存历史 K/V，新 token 只算自己的 q/k/v，避免重复计算
- 增量解码结果必须与一次性全量前向一致（因果 mask 对齐）
- 每步把新 k/v 拼进缓存
运行：python 05_kv_cache.py
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F


class KVCacheAttention(nn.Module):
    def __init__(self, d_model, n_heads):
        super().__init__()
        self.h = n_heads
        self.dk = d_model // n_heads
        self.d = d_model
        self.Wq = nn.Linear(d_model, d_model)
        self.Wk = nn.Linear(d_model, d_model)
        self.Wv = nn.Linear(d_model, d_model)
        self.Wo = nn.Linear(d_model, d_model)

    def forward(self, x, cache=None):
        # x: (B, T_new, D)；cache: (k,v)，各 (B,h,T_past,dk)
        B, T, _ = x.shape
        q = self.Wq(x).view(B, T, self.h, self.dk).transpose(1, 2)
        k = self.Wk(x).view(B, T, self.h, self.dk).transpose(1, 2)
        v = self.Wv(x).view(B, T, self.h, self.dk).transpose(1, 2)
        if cache is not None:
            k = torch.cat([cache[0], k], dim=2)          # 拼接历史 K
            v = torch.cat([cache[1], v], dim=2)          # 拼接历史 V
        Tk = k.size(2)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.dk)
        # 因果 mask：当前 query 的全局位置 = Tk-T .. Tk-1
        qpos = torch.arange(Tk - T, Tk).unsqueeze(1)
        kpos = torch.arange(Tk).unsqueeze(0)
        mask = (kpos <= qpos).float()
        scores = scores.masked_fill(mask == 0, float('-inf'))
        attn = F.softmax(scores, dim=-1)
        out = (attn @ v).transpose(1, 2).contiguous().view(B, T, self.d)
        return self.Wo(out), (k, v)


def selftest():
    torch.manual_seed(0)
    m = KVCacheAttention(32, 4)
    x = torch.randn(1, 6, 32)
    full, _ = m(x)                                     # 一次性全量
    cache, outs = None, []
    for t in range(6):                                 # 逐 token 增量
        o, cache = m(x[:, t:t + 1, :], cache)
        outs.append(o)
    inc = torch.cat(outs, dim=1)
    assert torch.allclose(full, inc, atol=1e-5)        # 增量 == 全量
    print('05 kv_cache OK')


if __name__ == '__main__':
    selftest()