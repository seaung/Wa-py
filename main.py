#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
from plugins.manager import PluginManager
from plugins.base import VulnerabilityInfo
from typing import Dict, Optional, List, Any
from lib.table import Table
from lib.thread import run_threading


def print_vulnerability_info(vuln_info: VulnerabilityInfo) -> None:
    """打印漏洞信息
        vuln_info: 漏洞信息
        return: None
    """
    # 风险级别映射
    risk_levels = {
        0: "信息",
        1: "低风险",
        2: "中风险",
        3: "高风险",
        4: "严重"
    }
    
    print("\n" + "=" * 50)
    print(f"漏洞名称: {vuln_info.name}")
    print(f"严重程度: {risk_levels.get(vuln_info.risk_level, '未知')}")
    print(f"漏洞描述: {vuln_info.description}")
    print(f"修复方案: {vuln_info.solution}")
    print("参考链接:")
    for ref in vuln_info.references:
        print(f"  - {ref}")
    print("详细信息:")
    for key, value in vuln_info.details.items():
        print(f"  {key}: {value}")
    print("=" * 50)


def print_results(results: Dict[str, Optional[VulnerabilityInfo]]) -> None:
    """使用表格打印扫描结果
        results: 漏洞结构字典
        return: None
    """
    # 风险级别映射
    risk_levels = {
        0: "信息",
        1: "低风险",
        2: "中风险",
        3: "高风险",
        4: "严重"
    }
    
    vuln_count = 0
    table = Table()
    table.set_headers(["插件名称", "漏洞名称", "风险级别", "描述"])
    
    for plugin_name, vuln_info in results.items():
        if vuln_info:
            vuln_count += 1
            table.add_row([
                plugin_name,
                vuln_info.name,
                risk_levels.get(vuln_info.risk_level, '未知'),
                vuln_info.description
            ])
    
    if vuln_count == 0:
        print("\n未发现漏洞")
    else:
        print(f"\n共发现 {vuln_count} 个漏洞:")
        table.display()
        
        # 打印详细信息
        for plugin_name, vuln_info in results.items():
            if vuln_info:
                print(f"\n插件 {plugin_name} 发现漏洞详情:")
                print_vulnerability_info(vuln_info)


def main() -> None:
    """主函数
    """
    # 获取命令行参数
    if len(sys.argv) < 2:
        print("用法: python main.py <目标地址> [插件名称]")
        return
    
    target = sys.argv[1]
    plugin_name = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 初始化插件管理器
    manager = PluginManager()
    
    # 获取插件目录的绝对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    plugins_dir = os.path.join(current_dir, "plugins")
    
    # 加载插件
    try:
        manager.load_plugins(plugins_dir)
        print(f"已加载插件: {', '.join(manager.get_plugin_name())}")
    except Exception as e:
        print(f"加载插件时出错: {str(e)}")
        return
    
    # 运行插件
    if plugin_name:
        # 运行单个插件
        try:
            start_time = time.time()
            result = manager.run_single_plugin(plugin_name, target)
            end_time = time.time()
            
            print(f"扫描耗时: {end_time - start_time:.2f} 秒")
            
            if result:
                print(f"\n插件 {plugin_name} 发现漏洞:")
                print_vulnerability_info(result)
            else:
                print(f"\n插件 {plugin_name} 未发现漏洞")
        except ValueError as e:
            print(f"错误: {str(e)}")
    else:
        # 运行所有插件（使用多线程）
        start_time = time.time()
        
        # 使用线程池并行运行插件
        results = manager.run_all_plugin_threaded(target)
        
        end_time = time.time()
        print(f"扫描耗时: {end_time - start_time:.2f} 秒")
        
        print_results(results)


if __name__ == "__main__":
    main()