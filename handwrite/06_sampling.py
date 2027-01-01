"""手撕 06：温度 / Top-k / Top-p（nucleus）采样

考点：
- temperature 缩放 logits 控制随机性
- top-k：只保留概率最高的 k 个
- top-p：按累积概率截断（nucleus），保留刚好覆盖 p 的最小集合
运行：python 06_sampling.py
"""
import torch
import torch.nn.functional as F


def sample(logits, temperature=1.0, top_k=0, top_p=0.0):
    logits = logits / temperature
    if top_k > 0:
        kth = torch.topk(logits, top_k).values[..., -1, None]
        logits = logits.masked_fill(logits < kth, float('-inf'))
    if top_p > 0:
        sorted_logits, sorted_idx = torch.sort(logits, descending=True)
        probs = F.softmax(sorted_logits, dim=-1)
        cum = torch.cumsum(probs, dim=-1)
        remove = (cum - probs) > top_p                 # 累积超出 p 的尾部剔除
        sorted_logits = sorted_logits.masked_fill(remove, float('-inf'))
        logits = torch.empty_like(logits).scatter_(-1, sorted_idx, sorted_logits)
    probs = F.softmax(logits, dim=-1)
    return torch.multinomial(probs, 1)


def selftest():
    torch.manual_seed(0)
    logits = torch.tensor([10.0, 1.0, 0.1, -5.0])
    for _ in range(5):
        assert sample(logits.clone(), top_k=1).item() == 0      # top1 必选最大
    assert sample(logits.clone(), top_p=0.5).item() == 0        # nucleus 只留最大
    # 高温更均匀：统计 top_k=4 时非 0 索引出现概率 > 0
    cnt = sum(sample(logits.clone(), temperature=5.0, top_k=4).item() != 0 for _ in range(200))
    assert cnt > 0
    print('06 sampling OK')


if __name__ == '__main__':
    selftest()