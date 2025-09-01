#!/usr/bin/env python3
"""
交互式Prompt Caching演示
用户可以自主输入内容，实时观察缓存效果和性能指标
"""

import time
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

import boto3


class CacheMetrics:
    """缓存性能指标跟踪器"""
    
    def __init__(self):
        self.requests: List[Dict[str, Any]] = []
        self.first_request_time = None
    
    def add_request(self, result: Dict[str, Any]):
        """添加请求结果"""
        self.requests.append(result)
        if self.first_request_time is None:
            self.first_request_time = result['duration']
    
    def get_performance_summary(self) -> str:
        """获取性能总结"""
        if not self.requests:
            return "暂无请求数据"
        
        summary = []
        summary.append(f"📊 累计请求: {len(self.requests)} 次")
        
        # 计算平均响应时间
        total_time = sum(r['duration'] for r in self.requests)
        avg_time = total_time / len(self.requests)
        summary.append(f"⏱️  平均响应时间: {avg_time:.3f} 秒")
        
        # 缓存统计
        total_cache_read = sum(r.get('cache_read', 0) for r in self.requests)
        total_cache_write = sum(r.get('cache_write', 0) for r in self.requests)
        
        if total_cache_write > 0:
            summary.append(f"💾 总缓存写入: {total_cache_write:,} tokens")
        if total_cache_read > 0:
            summary.append(f"🚀 总缓存读取: {total_cache_read:,} tokens")
        
        # 缓存使用情况统计
        cache_requests = [r for r in self.requests if r.get('cache_read', 0) > 0]
        if cache_requests:
            summary.append(f"✅ 缓存命中请求: {len(cache_requests)} 次")
        
        return "\n".join(summary)


class InteractiveCacheDemo:
    """交互式缓存演示类"""
    
    def __init__(self):
        self.bedrock = boto3.client("bedrock-runtime")
        self.prompt_template = self.load_prompt_template()
        self.metrics = CacheMetrics()
        self.request_count = 0
    
    def load_prompt_template(self) -> str:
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
    
    def make_request(self, text: str, use_cache: bool = True) -> Dict[str, Any]:
        """发送翻译请求"""
        self.request_count += 1
        
        print(f"\n{'='*60}")
        print(f"🎯 第{self.request_count}次请求")
        print(f"{'='*60}")
        
        # 显示请求信息
        print(f"📝 输入文本: {text[:100]}{'...' if len(text) > 100 else ''}")
        print(f"📏 文本长度: {len(text)} 字符")
        print(f"🚀 使用缓存: {'是' if use_cache else '否'}")
        print(f"⏱️  开始请求... ({datetime.now().strftime('%H:%M:%S')})")
        
        start_time = time.time()
        
        try:
            # 构建消息
            if use_cache:
                # 使用system字段设置缓存点
                system = [
                    {"text": self.prompt_template},
                    {"cachePoint": {"type": "default"}}
                ]
                messages = [
                    {
                        "role": "user",
                        "content": [{"text": f"请翻译以下游戏文本：\n\n{text}"}],
                    }
                ]
                
                response = self.bedrock.converse(
                    modelId="us.anthropic.claude-3-7-sonnet-20250219-v1:0", 
                    messages=messages,
                    system=system
                )
            else:
                # 不使用缓存，直接嵌入提示词
                full_prompt = f"{self.prompt_template}\n\n请翻译以下游戏文本：\n\n{text}"
                messages = [{"role": "user", "content": [{"text": full_prompt}]}]
                
                response = self.bedrock.converse(
                    modelId="us.anthropic.claude-3-7-sonnet-20250219-v1:0", 
                    messages=messages
                )
            
            end_time = time.time()
            duration = end_time - start_time
            
            # 获取响应数据
            usage = response.get("usage", {})
            translation = response["output"]["message"]["content"][0]["text"]
            
            # 获取缓存相关指标
            cache_read = usage.get("cacheReadInputTokens", 0)
            cache_write = usage.get("cacheWriteInputTokens", 0)
            
            # 显示结果
            print(f"✅ 请求完成! ({datetime.now().strftime('%H:%M:%S')})")
            print(f"\n📋 翻译结果:")
            print(f"   {translation}")
            
            # 显示性能指标
            self.display_metrics(duration, usage, cache_read, cache_write)
            
            result = {
                "success": True,
                "duration": duration,
                "usage": usage,
                "translation": translation,
                "cache_read": cache_read,
                "cache_write": cache_write,
                "text_length": len(text)
            }
            
            self.metrics.add_request(result)
            return result
            
        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"❌ 请求失败: {e}")
            print(f"   ⏱️  耗时: {duration:.3f} 秒")
            
            return {"success": False, "duration": duration, "error": str(e)}
    
    def display_metrics(self, duration: float, usage: Dict, cache_read: int, cache_write: int):
        """显示性能指标"""
        print(f"\n📊 性能指标:")
        print(f"   ⏱️  响应时间: {duration:.3f} 秒")
        print(f"   📥 inputTokens: {usage.get('inputTokens', 0):,}")
        print(f"   📤 outputTokens: {usage.get('outputTokens', 0):,}")
        print(f"   📊 totalTokens: {usage.get('totalTokens', 0):,}")
        print(f"   🚀 cacheRead: {cache_read:,}")
        print(f"   💾 cacheWrite: {cache_write:,}")
        
        # 缓存状态说明
        if cache_write > 0:
            print(f"   📝 缓存状态: 写入缓存 ({cache_write:,} tokens)")
        elif cache_read > 0:
            print(f"   📝 缓存状态: 读取缓存 ({cache_read:,} tokens)")
        else:
            print(f"   📝 缓存状态: 未使用缓存")
    
    def show_sample_texts(self):
        """显示示例文本"""
        samples = [
            "Welcome to the Arena! Choose your warrior class and begin your epic journey.",
            "Congratulations! You have leveled up and gained 5 skill points to allocate.",
            "Quest completed! You have defeated the dragon and earned 1000 XP and rare loot.",
            "Your inventory is full. Please sell or drop some items before continuing.",
            "Achievement unlocked: Master Explorer - You have discovered all hidden areas!",
            "Warning: Your health is low. Use a healing potion or find a safe place to rest.",
            "The ancient wizard offers you a choice: power, wisdom, or courage. Choose wisely.",
            "Guild invitation received from 'Dragon Slayers'. Do you want to join this guild?",
            "Tournament begins in 5 minutes. Prepare your best equipment and strategies.",
            "Server maintenance will begin in 30 minutes. Please save your progress."
        ]
        
        print(f"\n📝 示例文本 (输入数字选择，或输入 'custom' 自定义):")
        for i, text in enumerate(samples, 1):
            preview = text[:60] + "..." if len(text) > 60 else text
            print(f"   {i:2d}. {preview}")
        print(f"   11. 自定义输入")
    
    def get_user_input(self) -> str:
        """获取用户输入"""
        while True:
            try:
                print(f"\n" + "="*60)
                self.show_sample_texts()
                
                choice = input(f"\n请选择 (1-11) 或输入 'quit' 退出: ").strip()
                
                if choice.lower() in ['quit', 'q', 'exit']:
                    return None
                
                if choice == '11' or choice.lower() == 'custom':
                    custom_text = input(f"\n请输入您要翻译的文本: ").strip()
                    if custom_text:
                        return custom_text
                    else:
                        print("❌ 输入不能为空，请重新选择")
                        continue
                
                try:
                    choice_num = int(choice)
                    if 1 <= choice_num <= 10:
                        samples = [
                            "Welcome to the Arena! Choose your warrior class and begin your epic journey.",
                            "Congratulations! You have leveled up and gained 5 skill points to allocate.",
                            "Quest completed! You have defeated the dragon and earned 1000 XP and rare loot.",
                            "Your inventory is full. Please sell or drop some items before continuing.",
                            "Achievement unlocked: Master Explorer - You have discovered all hidden areas!",
                            "Warning: Your health is low. Use a healing potion or find a safe place to rest.",
                            "The ancient wizard offers you a choice: power, wisdom, or courage. Choose wisely.",
                            "Guild invitation received from 'Dragon Slayers'. Do you want to join this guild?",
                            "Tournament begins in 5 minutes. Prepare your best equipment and strategies.",
                            "Server maintenance will begin in 30 minutes. Please save your progress."
                        ]
                        return samples[choice_num - 1]
                    else:
                        print("❌ 请输入 1-11 之间的数字")
                        continue
                except ValueError:
                    print("❌ 请输入有效的数字或 'custom'")
                    continue
                    
            except KeyboardInterrupt:
                return None
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
🎮 交互式 Prompt Caching 演示帮助

📋 功能说明:
   • 实时测试不同文本的翻译效果
   • 观察系统提示词缓存的使用情况
   • 验证缓存机制的工作状态

🎯 缓存机制:
   • 第1次请求: 系统提示词写入缓存 (cacheWrite > 0)
   • 后续请求: 从缓存读取系统提示词 (cacheRead > 0)
   • 缓存优势: 避免重复处理相同的系统提示词，节省计算资源

📊 关键指标:
   • 响应时间: 完整请求处理时间
   • inputTokens: 输入token总数 (系统提示词 + 用户输入)
   • outputTokens: 输出token数量
   • cacheRead: 从缓存读取的token数量
   • cacheWrite: 写入缓存的token数量

💡 使用建议:
   • 先选择几个不同的示例文本进行测试
   • 观察缓存建立和使用过程
   • 尝试输入不同长度的自定义文本
   • 注意 cacheRead 和 cacheWrite 的变化

⌨️  操作指令:
   • 选择 1-10: 使用预设示例文本
   • 选择 11 或 'custom': 输入自定义文本
   • 输入 'quit', 'q', 'exit': 退出程序
   • 输入 'help': 显示此帮助信息
   • 输入 'stats': 显示累计统计信息
"""
        print(help_text)
    
    def show_stats(self):
        """显示统计信息"""
        print(f"\n{'='*60}")
        print(f"📊 累计统计信息")
        print(f"{'='*60}")
        print(self.metrics.get_performance_summary())
        
        if len(self.metrics.requests) > 1:
            print(f"\n📈 详细请求历史:")
            print(f"{'请求':<6} {'响应时间':<10} {'输入Token':<10} {'输出Token':<10} {'缓存读取':<10} {'缓存写入':<10}")
            print(f"{'-'*6} {'-'*10} {'-'*10} {'-'*10} {'-'*10} {'-'*10}")
            
            for i, req in enumerate(self.metrics.requests, 1):
                if req['success']:
                    usage = req['usage']
                    print(f"第{i}次{'':<2} {req['duration']:.3f}s{'':<3} "
                          f"{usage.get('inputTokens', 0):<10} "
                          f"{usage.get('outputTokens', 0):<10} "
                          f"{req.get('cache_read', 0):<10} "
                          f"{req.get('cache_write', 0):<10}")
    
    def run(self):
        """运行交互式演示"""
        print("🎮 交互式 AWS Bedrock Prompt Caching 演示")
        print("实时测试不同文本的翻译效果，观察缓存性能提升")
        print("="*60)
        
        print(f"🎯 系统信息:")
        print(f"   - 模型: Claude 3.7 Sonnet (推理配置文件)")
        print(f"   - 系统提示词长度: {len(self.prompt_template)} 字符")
        print(f"   - 缓存机制: 系统提示词自动缓存")
        print(f"   - 预期效果: 第1次建立缓存，后续请求使用缓存")
        
        print(f"\n💡 输入 'help' 查看详细说明，'stats' 查看统计，'quit' 退出")
        
        while True:
            try:
                user_input = input(f"\n请输入命令或选择文本: ").strip()
                
                if user_input.lower() in ['quit', 'q', 'exit']:
                    break
                elif user_input.lower() == 'help':
                    self.show_help()
                    continue
                elif user_input.lower() == 'stats':
                    self.show_stats()
                    continue
                elif user_input.lower() == 'clear':
                    # 清屏功能
                    import os
                    os.system('clear' if os.name == 'posix' else 'cls')
                    continue
                
                # 处理文本选择
                text_to_translate = None
                
                # 检查是否是数字选择
                try:
                    choice_num = int(user_input)
                    if 1 <= choice_num <= 10:
                        samples = [
                            "Welcome to the Arena! Choose your warrior class and begin your epic journey.",
                            "Congratulations! You have leveled up and gained 5 skill points to allocate.",
                            "Quest completed! You have defeated the dragon and earned 1000 XP and rare loot.",
                            "Your inventory is full. Please sell or drop some items before continuing.",
                            "Achievement unlocked: Master Explorer - You have discovered all hidden areas!",
                            "Warning: Your health is low. Use a healing potion or find a safe place to rest.",
                            "The ancient wizard offers you a choice: power, wisdom, or courage. Choose wisely.",
                            "Guild invitation received from 'Dragon Slayers'. Do you want to join this guild?",
                            "Tournament begins in 5 minutes. Prepare your best equipment and strategies.",
                            "Server maintenance will begin in 30 minutes. Please save your progress."
                        ]
                        text_to_translate = samples[choice_num - 1]
                    elif choice_num == 11:
                        custom_text = input(f"请输入您要翻译的文本: ").strip()
                        if custom_text:
                            text_to_translate = custom_text
                        else:
                            print("❌ 输入不能为空")
                            continue
                    else:
                        print("❌ 请输入 1-11 之间的数字")
                        continue
                except ValueError:
                    # 不是数字，可能是直接输入的文本
                    if len(user_input) > 5:  # 假设有效文本至少5个字符
                        text_to_translate = user_input
                    else:
                        print("❌ 无效输入。请输入数字选择示例文本，或直接输入要翻译的文本")
                        print("   输入 'help' 查看帮助信息")
                        continue
                
                if text_to_translate:
                    # 执行翻译请求
                    result = self.make_request(text_to_translate)
                    
                    if not result['success']:
                        print(f"请求失败，请检查网络连接和AWS配置")
                    
                    # 显示简要缓存状态
                    if len(self.metrics.requests) > 1:
                        cache_requests = [r for r in self.metrics.requests if r.get('cache_read', 0) > 0]
                        if cache_requests:
                            print(f"\n💡 缓存已生效，共 {len(cache_requests)} 次请求使用了缓存")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ 发生错误: {e}")
                continue
        
        # 显示最终统计
        if self.metrics.requests:
            print(f"\n{'='*60}")
            print(f"🎉 演示结束 - 最终统计")
            print(f"{'='*60}")
            self.show_stats()
            
            # 总结缓存效果
            cache_requests = [r for r in self.metrics.requests if r.get('cache_read', 0) > 0]
            if cache_requests:
                print(f"\n💡 缓存效果总结:")
                print(f"   ✅ 成功使用缓存的请求: {len(cache_requests)} 次")
                print(f"   ✅ 系统提示词缓存减少了重复处理开销")
                print(f"   ✅ 在实际应用中，这种优化对批量处理非常有价值")
                
                # 显示缓存节省的token数量
                total_cache_read = sum(r.get('cache_read', 0) for r in cache_requests)
                if total_cache_read > 0:
                    print(f"   📊 总计节省重复处理: {total_cache_read:,} tokens")
            else:
                print(f"\n⚠️  注意: 缓存可能未完全生效，建议:")
                print(f"   • 确保系统提示词长度足够 (当前: {len(self.prompt_template)} 字符)")
                print(f"   • 检查AWS区域和模型配置")
                print(f"   • 尝试增加请求间隔时间")
        
        print(f"\n👋 感谢使用 AWS Bedrock Prompt Caching 演示!")


def main():
    """主函数"""
    try:
        demo = InteractiveCacheDemo()
        demo.run()
    except KeyboardInterrupt:
        print(f"\n\n⏹️  演示被用户中断")
    except Exception as e:
        print(f"\n\n❌ 演示过程中出现错误: {e}")
        print(f"请检查AWS凭证配置和网络连接")
        print(f"\n💡 确保已正确配置:")
        print(f"   • AWS凭证 (aws configure 或环境变量)")
        print(f"   • 网络连接")
        print(f"   • 模型访问权限")


if __name__ == "__main__":
    main()
