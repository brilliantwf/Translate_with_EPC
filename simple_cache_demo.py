#!/usr/bin/env python3
"""
简化的Prompt Caching效果演示
展示两次相同请求的性能差异
"""

import time
from datetime import datetime
from pathlib import Path

import boto3


def load_prompt_template():
    """加载游戏翻译提示词"""
    prompt_file = Path("game_translation_prompt.txt")
    if prompt_file.exists():
        with open(prompt_file, "r", encoding="utf-8") as f:
            return f.read()
    else:
        return """你是一位专业的游戏本地化翻译专家。请将以下游戏文本翻译成中文，保持游戏术语的准确性和一致性。

游戏术语对照：
- Level Up → 升级
- Experience Points (XP) → 经验值  
- Health Points (HP) → 生命值
- Mana Points (MP) → 魔法值
- Inventory → 背包
- Quest → 任务
- Achievement → 成就

请按照这些标准进行翻译。"""


def make_request(bedrock, prompt_template, text, request_name, use_cache=True):
    """发送翻译请求"""
    print(f"\n{'='*60}")
    print(f"🎯 {request_name}")
    print(f"{'='*60}")

    # 显示请求内容
    print(f"📝 翻译文本: {text}")
    print(f"🎮 提示词长度: {len(prompt_template)} 字符")
    print(f"🚀 使用缓存: {'是' if use_cache else '否'}")

    print(f"\n⏱️  开始请求... ({datetime.now().strftime('%H:%M:%S')})")

    start_time = time.time()

    try:
        # 构建消息
        if use_cache:
            # 使用system字段设置缓存点
            system = [
                {"text": prompt_template},
                {"cachePoint": {"type": "default"}}
            ]
            messages = [
                {
                    "role": "user",
                    "content": [{"text": f"请翻译以下游戏文本：\n\n{text}"}],
                }
            ]
            
            response = bedrock.converse(
                modelId="us.anthropic.claude-3-7-sonnet-20250219-v1:0", 
                messages=messages,
                system=system
            )
        else:
            # 不使用缓存，直接嵌入提示词
            full_prompt = f"{prompt_template}\n\n请翻译以下游戏文本：\n\n{text}"
            messages = [{"role": "user", "content": [{"text": full_prompt}]}]
            
            response = bedrock.converse(
                modelId="us.anthropic.claude-3-7-sonnet-20250219-v1:0", messages=messages
            )

        end_time = time.time()
        duration = end_time - start_time

        # 获取响应数据
        usage = response.get("usage", {})
        translation = response["output"]["message"]["content"][0]["text"]

        # 显示结果
        print(f"✅ 请求完成! ({datetime.now().strftime('%H:%M:%S')})")
        print(f"\n📋 翻译结果:")
        print(f"   {translation}")

        # 获取缓存相关指标
        cache_read = usage.get("cacheReadInputTokens", 0)
        cache_write = usage.get("cacheWriteInputTokens", 0)

        print(f"\n📊 性能指标:")
        print(f"   ⏱️  响应时间: {duration:.3f} 秒")
        print(f"   📥 inputTokens: {usage.get('inputTokens', 0):,}")
        print(f"   📤 outputTokens: {usage.get('outputTokens', 0):,}")
        print(f"   📊 totalTokens: {usage.get('totalTokens', 0):,}")
        print(f"   🚀 cacheRead: {cache_read:,}")
        print(f"   💾 cacheWrite: {cache_write:,}")
        
        # 简单的缓存状态说明
        if cache_write > 0:
            print(f"   📝 缓存状态: 写入缓存 ({cache_write:,} tokens)")
        elif cache_read > 0:
            print(f"   📝 缓存状态: 读取缓存 ({cache_read:,} tokens)")
        else:
            print(f"   📝 缓存状态: 未使用缓存")

        return {
            "success": True,
            "duration": duration,
            "usage": usage,
            "translation": translation,
            "cache_read": cache_read,
            "cache_write": cache_write,
        }

    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time

        print(f"❌ 请求失败: {e}")
        print(f"   ⏱️  耗时: {duration:.3f} 秒")

        return {"success": False, "duration": duration, "error": str(e)}


def main():
    """主演示函数"""
    print("🎮 Prompt Caching 系统提示词缓存演示")
    print("展示缓存系统提示词后的性能提升")
    print("=" * 60)

    # 初始化
    bedrock = boto3.client("bedrock-runtime")
    prompt_template = load_prompt_template()

    # 三个不同的长文本（约100个tokens）
    test_texts = [
        "Welcome to the Arena of Champions! Choose your warrior class carefully - each has unique abilities and playstyles that will define your journey. Warriors excel in melee combat with heavy armor and powerful weapons, dominating the battlefield through brute force. Mages harness elemental magic to devastate enemies from afar with devastating spells and arcane knowledge. Archers strike with deadly precision from long range using enchanted bows and magical arrows. Your choice will determine your path to victory in this epic battle for glory and honor.",  # ~100 tokens
        "Congratulations! You have successfully leveled up and gained valuable skill points to enhance your character's abilities and unlock new potential. Allocate these precious points wisely among strength, agility, intelligence, and vitality stats to maximize your effectiveness. Each attribute affects different aspects of combat performance, magical power, movement speed, and health regeneration in unique ways. Consider your preferred playstyle and combat strategies carefully when making these important character development decisions that will shape your adventure.",  # ~100 tokens
        "Quest Update: The Dragon's Lair expedition has been completed successfully with outstanding results! Your brave party has defeated the ancient fire dragon and recovered the legendary Crystal of Power from its treasure hoard. Rewards have been distributed among all party members: 5000 gold coins, rare enchanted equipment, powerful magical artifacts, and 10000 experience points. The entire kingdom celebrates your heroic achievement and legendary status. New challenging quests and dangerous adventures now await your experienced party of skilled adventurers.",  # ~100 tokens
    ]

    print(f"🎯 演示概述:")
    print(f"   - 模型: Claude 3.7 Sonnet (推理配置文件)")
    print(
        f"   - 系统提示词: {len(prompt_template)} 字符 (~{len(prompt_template)//4} tokens)"
    )
    print(f"   - 用户输入: 3个不同的长文本（每个约100 tokens）")
    print(f"   - 缓存目标: 系统提示词（游戏翻译指导规则）")
    print(f"   - 演示重点: 系统提示词被缓存后，处理不同用户输入的速度提升")

    results = []

    # 进行三次请求
    for i, text in enumerate(test_texts, 1):
        request_name = f"第{i}次请求"
        if i == 1:
            request_name += " - 建立系统提示词缓存"
        else:
            request_name += " - 复用系统提示词缓存"

        result = make_request(
            bedrock, prompt_template, text, request_name, use_cache=True
        )

        if not result["success"]:
            print(f"\n❌ {request_name}失败，停止演示")
            return

        results.append(result)

        # 在请求间等待，确保缓存生效
        if i < len(test_texts):
            print(f"\n⏳ 等待系统提示词缓存生效...")
            time.sleep(2)

    # 详细对比分析
    print(f"\n{'='*80}")
    print(f"📊 系统提示词缓存效果分析")
    print(f"{'='*80}")

    print(f"\n📝 用户输入对比（系统提示词相同）:")
    for i, text in enumerate(test_texts, 1):
        # 显示文本的前50个字符，然后显示预估token数
        text_preview = text[:50] + "..." if len(text) > 50 else text
        estimated_tokens = len(text.split()) * 1.3  # 粗略估算：英文单词数 * 1.3
        print(f'   第{i}次: "{text_preview}" (~{estimated_tokens:.0f} tokens)')

    print(f"\n🎯 系统提示词信息:")
    print(f"   - 内容: 游戏翻译专业指导、术语对照表、质量标准")
    print(f"   - 长度: {len(prompt_template)} 字符")
    print(f"   - 预估token数: ~{len(prompt_template)//4} tokens")
    print(f"   - 缓存状态: 第1次写入，第2-3次读取")

    print(f"\n⏱️  响应时间趋势:")
    for i, result in enumerate(results, 1):
        cache_status = "建立缓存" if i == 1 else f"使用缓存"
        print(f"   第{i}次请求: {result['duration']:.3f}秒 ({cache_status})")

    # 计算性能改善
    if len(results) >= 2:
        first_duration = results[0]["duration"]
        print(f"\n⚡ 缓存带来的性能提升:")
        improvements = []
        for i in range(1, len(results)):
            if first_duration > 0:
                improvement = (
                    (first_duration - results[i]["duration"]) / first_duration
                ) * 100
                improvements.append(improvement)
                print(f"   第{i+1}次 vs 第1次: {improvement:+.1f}% 改善")

    print(f"\n🎯 Token使用分析:")
    for i, result in enumerate(results, 1):
        usage = result["usage"]
        input_tokens = usage.get("inputTokens", 0)
        output_tokens = usage.get("outputTokens", 0)
        system_prompt_tokens = len(prompt_template) // 4  # 估算系统提示词token数
        user_input_tokens = input_tokens - system_prompt_tokens  # 估算用户输入token数
        print(
            f"   第{i}次 - 总输入: {input_tokens:,} (系统提示词: ~{system_prompt_tokens}, 用户输入: ~{user_input_tokens}), 输出: {output_tokens:,}"
        )

    print(f"\n🚀 缓存使用详情:")
    total_cache_read = 0
    total_cache_write = 0

    for i, result in enumerate(results, 1):
        usage = result["usage"]
        cache_read = usage.get("cacheReadInputTokens", 0)
        cache_write = usage.get("cacheWriteInputTokens", 0)

        total_cache_read += cache_read
        total_cache_write += cache_write

        if cache_write > 0:
            print(f"   第{i}次 - 写入缓存: {cache_write:,} tokens")
        elif cache_read > 0:
            print(f"   第{i}次 - 读取缓存: {cache_read:,} tokens")
        else:
            print(f"   第{i}次 - 未使用缓存")

    # 创建对比表格
    print(f"\n📊 详细对比表:")
    print(
        f"{'请求':<8} {'响应时间':<10} {'inputTokens':<12} {'outputTokens':<13} {'totalTokens':<12} {'cacheRead':<11} {'cacheWrite':<12}"
    )
    print(f"{'-'*8} {'-'*10} {'-'*12} {'-'*13} {'-'*12} {'-'*11} {'-'*12}")

    for i, result in enumerate(results, 1):
        usage = result["usage"]
        duration = f"{result['duration']:.3f}s"
        input_tokens = usage.get("inputTokens", 0)
        output_tokens = usage.get("outputTokens", 0)
        total_tokens = usage.get("totalTokens", 0)
        cache_read = usage.get("cacheReadInputTokens", 0)
        cache_write = usage.get("cacheWriteInputTokens", 0)

        print(
            f"第{i}次{'':<4} {duration:<10} {input_tokens:<12} {output_tokens:<13} {total_tokens:<12} {cache_read:<11} {cache_write:<12}"
        )

    # 总结分析
    print(f"\n💡 关键发现:")

    # 检查缓存是否生效
    cache_effective = any(r["cache_read"] > 0 for r in results[1:])

    if cache_effective:
        print(f"   ✅ 系统提示词缓存成功生效!")
        print(f"   ✅ 相同的系统提示词被缓存，处理不同用户输入时都能受益")

        # 计算平均改善
        if improvements:
            avg_improvement = sum(improvements) / len(improvements)
            print(f"   ✅ 平均响应时间改善: {avg_improvement:.1f}%")

        # 缓存统计
        print(f"   📊 总缓存写入: {total_cache_write:,} tokens")
        print(f"   📊 总缓存读取: {total_cache_read:,} tokens")

    else:
        print(f"   ⚠️  系统提示词缓存未生效，可能原因:")
        print(f"      - 系统提示词长度不足1024 tokens")
        print(f"      - 请求间隔太短")
        print(f"      - AWS配置问题")

    print(f"\n🎯 演示要点:")
    print(f"   • 系统提示词（游戏翻译规则）在第1次请求时被缓存")
    print(f"   • 第2、3次请求使用不同的用户输入文本")
    print(f"   • 但都复用了缓存的系统提示词，避免重复处理")
    print(f"   • 这展示了在批量处理场景中，系统提示词缓存的价值")
    print(f"   • 实际应用：游戏本地化中处理大量不同文本时的性能优化")

    print(f"\n🎉 演示完成!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n⏹️  演示被用户中断")
    except Exception as e:
        print(f"\n\n❌ 演示过程中出现错误: {e}")
        print(f"请检查AWS凭证配置和网络连接")
