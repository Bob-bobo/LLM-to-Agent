"""手撕 07：BPE 分词器（训练合并规则 + 编码）

考点：
- 从字符出发，反复合并「频率最高的相邻符号对」
- 词尾加 </w> 区分词内/词尾；合并规则有序，编码按训练顺序应用
- 这是简化教学版（真实用 SentencePiece/tiktoken，含字节级与预分词）
运行：python 07_bpe.py
"""
from collections import Counter


def train_bpe(corpus, num_merges):
    vocab = Counter(tuple(list(w) + ['</w>']) for w in corpus)   # 词 -> 频次
    merges = []
    for _ in range(num_merges):
        pairs = Counter()
        for word, freq in vocab.items():
            for p in zip(word, word[1:]):
                pairs[p] += freq
        if not pairs:
            break
        best = max(pairs, key=pairs.get)               # 最高频对
        merges.append(best)
        new_vocab = {}
        for word, freq in vocab.items():
            new, i = [], 0
            while i < len(word):
                if i < len(word) - 1 and (word[i], word[i + 1]) == best:
                    new.append(word[i] + word[i + 1]); i += 2
                else:
                    new.append(word[i]); i += 1
            new_vocab[tuple(new)] = freq
        vocab = new_vocab
    return merges


def encode(word, merges):
    symbols = list(word) + ['</w>']
    for a, b in merges:                                # 按训练顺序应用
        new, i = [], 0
        while i < len(symbols):
            if i < len(symbols) - 1 and symbols[i] == a and symbols[i + 1] == b:
                new.append(a + b); i += 2
            else:
                new.append(symbols[i]); i += 1
        symbols = new
    return symbols


def selftest():
    corpus = (['low'] * 5 + ['lower'] * 2 + ['newest'] * 6 + ['widest'] * 3)
    merges = train_bpe(corpus, 10)
    assert len(merges) > 0
    enc = encode('low', merges)
    assert ''.join(enc).replace('</w>', '') == 'low'   # 编码可还原
    assert ('e', 's') in merges or ('l', 'o') in merges  # 学到常见合并
    print('07 bpe OK, 前5个合并:', merges[:5])


if __name__ == '__main__':
    selftest()