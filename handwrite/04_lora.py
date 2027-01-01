"""手撕 04：LoRA 低秩适配层（含推理合并）

考点：
- 冻结基座 W0，旁路加低秩 BA（r << min(d,k)）
- A 高斯初始化、B 置零 → 起点 ΔW=0；缩放 alpha/r
- 推理可合并 W0 + (alpha/r)BA，零额外延迟
运行：python 04_lora.py
"""
import torch
import torch.nn as nn


class LoRALinear(nn.Module):
    def __init__(self, in_f, out_f, r=8, alpha=16):
        super().__init__()
        self.base = nn.Linear(in_f, out_f, bias=False)
        self.base.weight.requires_grad_(False)          # 冻结基座
        self.A = nn.Parameter(torch.randn(r, in_f) * 0.01)
        self.B = nn.Parameter(torch.zeros(out_f, r))    # B 置零
        self.scaling = alpha / r

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scaling

    @torch.no_grad()
    def merged_weight(self):
        return self.base.weight + self.scaling * (self.B @ self.A)


def selftest():
    torch.manual_seed(0)
    l = LoRALinear(16, 16, r=4, alpha=8)
    x = torch.randn(2, 16)
    assert torch.allclose(l(x), l.base(x), atol=1e-6)   # 初始 B=0，输出等于基座
    l.B.data = torch.randn(16, 4) * 0.1                 # 模拟训练后
    merged = nn.Linear(16, 16, bias=False)
    merged.weight.data = l.merged_weight()
    assert torch.allclose(l(x), merged(x), atol=1e-5)   # 合并后等价
    trainable = sum(p.numel() for p in l.parameters() if p.requires_grad)
    assert trainable == 4 * 16 + 16 * 4                 # 只训 A,B
    print('04 lora OK')


if __name__ == '__main__':
    selftest()