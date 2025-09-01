#!/usr/bin/env python3
"""
AWS Bedrock Prompt Caching 演示启动器
让用户选择运行哪种演示模式
"""

import sys
import subprocess
from pathlib import Path


def show_menu():
    """显示演示选择菜单"""
    print("🎮 AWS Bedrock Prompt Caching 演示")
    print("="*50)
    print()
    print("请选择演示模式:")
    print()
    print("1. 🚀 自动演示 (simple_cache_demo.py)")
    print("   - 使用3个预设文本自动演示")
    print("   - 快速了解缓存效果")
    print("   - 无需用户交互")
    print("   - 适合初次了解功能")
    print()
    print("2. 🎯 交互式演示 (interactive_cache_demo.py)")
    print("   - 用户可自主选择或输入文本")
    print("   - 实时观察缓存效果")
    print("   - 支持自定义内容测试")
    print("   - 提供详细统计分析")
    print()
    print("3. 📖 查看使用指南")
    print("   - 显示交互式演示的详细使用说明")
    print()
    print("4. ❌ 退出")
    print()


def run_simple_demo():
    """运行自动演示"""
    print("🚀 启动自动演示...")
    print("="*50)
    try:
        subprocess.run([sys.executable, "simple_cache_demo.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ 自动演示运行失败: {e}")
    except FileNotFoundError:
        print("❌ 找不到 simple_cache_demo.py 文件")


def run_interactive_demo():
    """运行交互式演示"""
    print("🎯 启动交互式演示...")
    print("="*50)
    try:
        subprocess.run([sys.executable, "interactive_cache_demo.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ 交互式演示运行失败: {e}")
    except FileNotFoundError:
        print("❌ 找不到 interactive_cache_demo.py 文件")


def show_guide():
    """显示使用指南"""
    guide_file = Path("INTERACTIVE_GUIDE.md")
    if guide_file.exists():
        print("📖 交互式演示使用指南")
        print("="*50)
        with open(guide_file, "r", encoding="utf-8") as f:
            content = f.read()
            # 显示前2000个字符，避免输出过长
            if len(content) > 2000:
                print(content[:2000])
                print("\n...")
                print(f"\n💡 完整指南请查看: {guide_file}")
            else:
                print(content)
    else:
        print("❌ 找不到使用指南文件: INTERACTIVE_GUIDE.md")


def main():
    """主函数"""
    while True:
        try:
            show_menu()
            choice = input("请选择 (1-4): ").strip()
            
            if choice == "1":
                run_simple_demo()
                print("\n" + "="*50)
                input("按回车键返回主菜单...")
                
            elif choice == "2":
                run_interactive_demo()
                print("\n" + "="*50)
                input("按回车键返回主菜单...")
                
            elif choice == "3":
                show_guide()
                print("\n" + "="*50)
                input("按回车键返回主菜单...")
                
            elif choice == "4":
                print("👋 感谢使用 AWS Bedrock Prompt Caching 演示!")
                break
                
            else:
                print("❌ 无效选择，请输入 1-4")
                input("按回车键继续...")
            
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\n⏹️  程序被用户中断")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            input("按回车键继续...")


if __name__ == "__main__":
    # 检查必要文件是否存在
    required_files = ["simple_cache_demo.py", "interactive_cache_demo.py"]
    missing_files = [f for f in required_files if not Path(f).exists()]
    
    if missing_files:
        print("❌ 缺少必要文件:")
        for file in missing_files:
            print(f"   - {file}")
        print("\n请确保所有演示文件都在当前目录中")
        sys.exit(1)
    
    main()
