"""手撕 03：LayerNorm 与 RMSNorm

考点：
- LayerNorm：减均值除标准差（重居中+缩放），有 gamma/beta
- RMSNorm：只除均方根（去均值项），更省算力，LLaMA 采用
- 沿最后一维归一化；var 用有偏估计（unbiased=False）
运行：python 03_norm.py
"""
import torch
import torch.nn as nn


class LayerNorm(nn.Module):
    def __init__(self, d, eps=1e-5):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(d))
        self.beta = nn.Parameter(torch.zeros(d))
        self.eps = eps

    def forward(self, x):
        mean = x.mean(-1, keepdim=True)
        var = x.var(-1, keepdim=True, unbiased=False)
        return self.gamma * (x - mean) / torch.sqrt(var + self.eps) + self.beta


class RMSNorm(nn.Module):
    def __init__(self, d, eps=1e-6):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(d))
        self.eps = eps

    def forward(self, x):
        rms = x.pow(2).mean(-1, keepdim=True).add(self.eps).sqrt()
        return self.gamma * x / rms


def selftest():
    torch.manual_seed(0)
    x = torch.randn(2, 5, 8)
    ln = LayerNorm(8)
    ref = nn.LayerNorm(8)                       # 默认 gamma=1,beta=0,eps=1e-5
    assert torch.allclose(ln(x), ref(x), atol=1e-5)
    rn = RMSNorm(8)
    manual = x / x.pow(2).mean(-1, keepdim=True).add(1e-6).sqrt()
    assert torch.allclose(rn(x), manual, atol=1e-5)
    print('03 norm OK')


if __name__ == '__main__':
    selftest()