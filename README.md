# AWS Bedrock Prompt Caching 演示项目

一个简洁的演示项目，展示AWS Bedrock的Prompt Caching功能如何提高翻译性能和降低成本。

## 项目概述

本项目通过游戏文本翻译场景，演示了Prompt Caching的核心价值：
- 系统提示词在第一次请求时被缓存
- 后续请求复用缓存的系统提示词，避免重复处理
- 显著提升响应速度，降低处理成本

## 核心功能

### 性能指标监控
每次翻译请求都会显示以下核心指标：
- **响应时间**: 完整请求处理时间
- **inputTokens**: 输入token数量
- **outputTokens**: 输出token数量  
- **totalTokens**: 总token数量
- **cacheRead**: 从缓存读取的token数量
- **cacheWrite**: 写入缓存的token数量

### 缓存工作机制
1. **第1次请求**: 建立缓存
   - cacheWrite > 0 (系统提示词写入缓存)
   - cacheRead = 0
   
2. **后续请求**: 使用缓存
   - cacheWrite = 0
   - cacheRead > 0 (从缓存读取系统提示词)
   - 响应时间显著改善

## 文件结构

```
translate_with_EPC/
├── run_demo.py                   # 启动脚本 (推荐使用)
├── simple_cache_demo.py          # 自动演示程序 (预设文本)
├── interactive_cache_demo.py     # 交互式演示程序 (用户自定义输入)
├── game_translation_prompt.txt   # 游戏翻译系统提示词
├── INTERACTIVE_GUIDE.md          # 交互式演示详细使用指南
├── test_interactive.py           # 交互式程序测试脚本
└── README.md                    # 项目说明
```

## 快速开始

### 1. 环境准备

确保已配置AWS凭证：
```bash
aws configure
```

或设置环境变量：
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

### 2. 安装依赖

```bash
pip install boto3
```

### 3. 运行演示

#### 一键启动 (推荐)
```bash
python3 run_demo.py
```
通过菜单选择演示模式，支持自动演示、交互式演示和使用指南查看。

#### 自动演示 (预设文本)
```bash
python3 simple_cache_demo.py
```

#### 交互式演示 (自定义输入)
```bash
python3 interactive_cache_demo.py
```

## 演示模式对比

### 自动演示模式 (`simple_cache_demo.py`)
- **适用场景**: 快速了解缓存效果
- **特点**: 使用3个预设的游戏文本，自动执行
- **优势**: 无需用户输入，直接展示完整的缓存效果对比
- **输出**: 详细的性能分析表格和改善统计

### 交互式演示模式 (`interactive_cache_demo.py`)
- **适用场景**: 深入测试和自定义内容验证
- **特点**: 用户可以自主选择或输入文本内容
- **优势**: 实时观察不同文本的缓存效果，支持自定义输入
- **功能**: 
  - 10个预设示例文本可选
  - 支持自定义文本输入
  - 实时性能指标显示
  - 累计统计信息
  - 交互式帮助系统

#### 交互式演示功能详解

**🎯 核心功能**
- **示例文本选择**: 10个不同类型的游戏文本示例
- **自定义输入**: 支持用户输入任意文本进行翻译测试
- **实时指标**: 每次请求后立即显示性能指标
- **累计统计**: 跟踪所有请求的性能数据和改善趋势

**⌨️ 交互命令**
- `1-10`: 选择预设示例文本
- `11` 或 `custom`: 输入自定义文本
- `help`: 显示详细帮助信息
- `stats`: 查看累计统计数据
- `quit`/`q`/`exit`: 退出程序

**📊 实时监控指标**
- 响应时间统计
- Token使用统计 (输入/输出/总计)
- 缓存状态 (读取/写入)
- 缓存使用次数统计

**💡 使用建议**
1. 先运行几个示例文本，观察缓存建立过程
2. 尝试不同长度的自定义文本，测试缓存效果
3. 使用 `stats` 命令查看累计缓存使用情况
4. 重点观察 cacheRead 和 cacheWrite 指标的变化

## 演示效果

### 典型输出示例

```
🎮 AWS Bedrock Prompt Caching 演示
展示系统提示词缓存后的性能提升
============================================================

🎯 演示概述:
   - 模型: Claude 3.7 Sonnet
   - 系统提示词: 3515 字符
   - 测试文本: 3 个不同的游戏文本
   - 缓存机制: 第1次写入缓存，后续读取缓存

============================================================
🎯 第1次请求 - 建立缓存
============================================================
📊 性能指标:
   ⏱️  响应时间: 11.695 秒
   📥 inputTokens: 130
   📤 outputTokens: 456
   📊 totalTokens: 3,116
   🚀 cacheRead: 0
   💾 cacheWrite: 2,530
   📝 缓存状态: 写入缓存 (2,530 tokens)

============================================================
🎯 第2次请求 - 使用缓存
============================================================
📊 性能指标:
   ⏱️  响应时间: 7.799 秒
   📥 inputTokens: 118
   📤 outputTokens: 390
   📊 totalTokens: 3,038
   🚀 cacheRead: 2,530
   💾 cacheWrite: 0
   📝 缓存状态: 读取缓存 (2,530 tokens)

⚡ 缓存性能提升:
   第2次 vs 第1次: +33.3% 改善
   第3次 vs 第1次: +25.1% 改善
```

### 性能对比表格

| 请求 | 响应时间 | inputTokens | outputTokens | totalTokens | cacheRead | cacheWrite |
|------|----------|-------------|--------------|-------------|-----------|------------|
| 第1次 | 11.695s | 130 | 456 | 3,116 | 0 | 2,530 |
| 第2次 | 7.799s | 118 | 390 | 3,038 | 2,530 | 0 |
| 第3次 | 8.756s | 125 | 420 | 3,075 | 2,530 | 0 |

## 技术要点

### 模型配置
- 使用Claude 3.7 Sonnet推理配置文件: `us.anthropic.claude-3-7-sonnet-20250219-v1:0`
- 支持Prompt Caching功能
- 最小缓存token要求: 1,024 tokens

### 缓存实现
```python
# 设置缓存点
system = [
    {"text": prompt_template},
    {"cachePoint": {"type": "default"}}
]

# 发送请求
response = bedrock.converse(
    modelId="us.anthropic.claude-3-7-sonnet-20250219-v1:0", 
    messages=messages,
    system=system
)
```

### 性能监控
```python
usage = response.get("usage", {})
cache_read = usage.get("cacheReadInputTokens", 0)
cache_write = usage.get("cacheWriteInputTokens", 0)
```

## 实际应用场景

### 游戏本地化
- 大量游戏文本需要翻译
- 相同的翻译规则和术语标准
- 系统提示词包含详细的翻译指导

### 批量文档处理
- 相同的处理规则
- 大量不同的输入内容
- 需要保持一致的输出质量

### 客服机器人
- 固定的角色设定和回复规则
- 大量不同的用户询问
- 需要快速响应

## 成本优化

### 缓存带来的优势
- **响应时间**: 平均提升25-35%
- **成本节省**: 缓存token享受折扣定价
- **一致性**: 相同系统提示词确保输出一致性
- **扩展性**: 适合大规模批量处理

### 最佳实践
1. 系统提示词长度应超过1,024 tokens以启用缓存
2. 保持系统提示词在请求间的一致性
3. 合理设置请求间隔，确保缓存生效
4. 监控缓存命中率和性能改善

## 故障排除

### 常见问题
1. **缓存未生效**
   - 检查系统提示词长度是否足够
   - 确认使用支持缓存的模型
   - 验证AWS凭证和权限

2. **模型访问错误**
   - 使用推理配置文件而非直接模型ID
   - 确认模型在当前区域可用

3. **性能提升不明显**
   - 检查网络延迟影响
   - 确认缓存token数量
   - 验证系统提示词是否被修改

## 扩展建议

### 功能增强
- 添加多语言翻译支持
- 实现批量文件处理
- 集成翻译质量评估

### 性能优化
- 实现异步请求处理
- 添加请求重试机制
- 优化系统提示词长度

---

**快速开始命令:**

自动演示 (预设文本):
```bash
python3 simple_cache_demo.py
```

交互式演示 (自定义输入):
```bash
python3 interactive_cache_demo.py
```

这个演示项目清晰展示了AWS Bedrock Prompt Caching的核心价值和实际应用效果。
