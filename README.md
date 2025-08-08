# Wa-py 漏洞扫描框架

Wa-py 是一个轻量级的漏洞扫描框架，基于 Python 实现，支持插件化扩展。

## 项目结构

```
tree .
.
├── lib
│   ├── table.py # 表格输出
│   └── thread.py # 线程公共函数
├── main.py # 程序入口
├── plugins
│   ├── __init__.py
│   ├── base.py # 插件基类
│   ├── example_plugin.py # 插件示例
│   └── manager.py # 插件管理
└── README.md
```

## 功能特点

- 插件化架构，易于扩展
- 支持单个插件或批量运行所有插件
- 统一的漏洞信息格式
- 简单易用的 API


## 使用方法

### 运行所有插件

```bash
python main.py example.com
```

### 运行单个插件

```bash
python main.py example.com ExamplePlugin
```

## 开发新插件

1. 在 `plugins` 目录下创建新的 Python 文件
2. 导入基类 `PluginBase` 和 `VulnerabilityInfo`
3. 创建继承自 `PluginBase` 的新类
4. 实现 `start` 方法

示例：

```python
from typing import Optional
from .base import PluginBase, VulnerabilityInfo


class MyPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self.enable = True  # 启用插件
        self.priority = 1   # 设置优先级
        
    def start(self, target: str) -> Optional[VulnerabilityInfo]:
        # 实现漏洞检测逻辑
        # 如果发现漏洞，返回 VulnerabilityInfo 对象
        # 否则返回 None
        pass
```

## 漏洞信息结构

`VulnerabilityInfo` 类包含以下字段：

- `name`: 漏洞名称
- `severity`: 严重程度 (Critical, High, Medium, Low, Info)
- `description`: 漏洞描述
- `solution`: 修复方案
- `references`: 参考链接列表
- `details`: 详细信息字典

---
that's all