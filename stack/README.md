# 🧱 大模型全栈原理（硬件 → 驱动 → 框架 → 应用）

> 自底向上拆解大模型系统的每一层：**硬件算力 → 驱动与算子 → 训练/推理框架 → 推理服务器 → 上层应用**。理解各层职责与协作，是做大模型 Infra、性能优化与系统设计的底层功底。

## 全栈层级图

```
┌─────────────────────────────────────────────────────────────┐
│  应用层  Application                                          │
│  RAG · Agent · 对话/多模态应用 · API 网关 · 编排 · 评测运营      │
├─────────────────────────────────────────────────────────────┤
│  推理服务器  Serving Engines                                  │
│  vLLM · TGI · TensorRT-LLM · Triton · SGLang · llama.cpp · Ollama│
│  调度 batching · KV Cache 管理 · 量化 · 流式 · 多模型路由        │
├─────────────────────────────────────────────────────────────┤
│  框架层  Frameworks                                           │
│  训练: PyTorch · Megatron-LM · DeepSpeed · FSDP · ColossalAI   │
│  推理: PyTorch/ONNX · 并行策略(TP/PP/DP/EP) · 编译优化          │
├─────────────────────────────────────────────────────────────┤
│  驱动与算子层  Drivers & Kernels                              │
│  CUDA Driver/Runtime · cuDNN · cuBLAS · NCCL · Triton(编译)    │
│  ROCm(AMD) · CANN(昇腾) · oneAPI(Intel)                       │
├─────────────────────────────────────────────────────────────┤
│  硬件层  Hardware                                             │
│  GPU/NPU/TPU · SM/Tensor Core · HBM/L2/SRAM · NVLink/PCIe/IB   │
└─────────────────────────────────────────────────────────────┘
```

## 分层详解

| 层 | 内容 | 详解 |
|----|------|------|
| ① 硬件层 | GPU/NPU/TPU 架构、显存层次、互联、算力指标 | [01-硬件层.md](./01-硬件层.md) |
| ② 驱动与算子层 | CUDA 驱动/运行时、cuDNN/cuBLAS/NCCL、国产生态 | [02-驱动与算子层.md](./02-驱动与算子层.md) |
| ③ 训练框架层 | PyTorch、Megatron、DeepSpeed、FSDP、并行策略 | [03-训练框架层.md](./03-训练框架层.md) |
| ④ 推理服务器 | vLLM/TGI/TRT-LLM/Triton/SGLang/llama.cpp/Ollama 原理对比 | [04-推理服务器.md](./04-推理服务器.md) |
| ⑤ 应用层 | RAG、Agent、服务化、网关、编排运营 | [05-应用层.md](./05-应用层.md) |

## 一条请求的全栈旅程

以「用户发一条对话请求」为例，串起各层：

1. **应用层**：网关鉴权/限流 → 编排（是否检索 RAG、是否调工具）→ 拼 prompt。
2. **推理服务器**：请求入队 → continuous batching 调度 → 查 KV Cache（prefix 复用）→ 量化权重加载。
3. **框架层**：模型前向，TP/PP 切分跨卡，算子图编译优化。
4. **驱动与算子层**：cuBLAS 做 GEMM、FlashAttention kernel、NCCL 做卡间 all-reduce。
5. **硬件层**：Tensor Core 算矩阵、HBM 搬权重/KV、NVLink 传中间激活。
6. 逐 token 解码 → 流式回传 → 应用层组装响应。

> 💡 性能瓶颈定位思路：**先分层判断**——是算力受限（硬件/算子）、访存受限（HBM/KV Cache）、通信受限（互联/并行）、还是调度受限（服务器 batching）。对应到 [面试题库·系统设计](../interview/03-系统设计.md)。

## 关联阅读

- 知识笔记：[../note/](../note/)（预训练 / 微调 / 推理部署）
- 面试详解：[../interview/](../interview/)（ZeRO / FlashAttention / Continuous Batching / 量化）
- 实战代码：[../code/llm/](../code/llm/)、[../code/agent/chatflow/](../code/agent/chatflow/)

> ⚠️ 硬件规格与框架特性随版本演进，落地前请核对官方文档。