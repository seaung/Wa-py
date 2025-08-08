import inspect
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Type, Optional, List
from plugins.base import PluginBase, VulnerabilityInfo


class PluginManager:
    """插件管理类
    """
    _instances: Any = None
    _plugins_dict: Dict[str, Type[PluginBase]] = {}

    def __new__(cls) -> Any:
        if cls._instances is None:
            cls._instances = super().__new__(cls)
        return cls._instances

    def register_plugin(self, plugin_class: Type[PluginBase]) -> None:
        """用于注册插件
            plugin_class: PluginBase子类
            return:
                None
        """
        if not inspect.isclass(plugin_class) or not issubclass(plugin_class, PluginBase):
            raise TypeError(f'{plugin_class.__name__} 不是有效插件')
        self._plugins_dict[plugin_class.__name__] = plugin_class

    def get_plugin_name(self) -> list[str]:
        """获取插件名称
            return:
                list[str] -> 插件名称列表
        """
        return list(self._plugins_dict.keys())

    def load_plugins(self, plugins_dir: str) -> None:
        """加载插件
            plugins_dir: 插件目录
        """
        import os
        import importlib.util
        import sys
        
        # 确保插件目录存在
        if not os.path.exists(plugins_dir) or not os.path.isdir(plugins_dir):
            raise ValueError(f"插件目录 {plugins_dir} 不存在或不是一个目录")
            
        # 遍历插件目录中的所有 Python 文件
        for filename in os.listdir(plugins_dir):
            if filename.endswith('.py') and filename != '__init__.py' and filename != 'base.py' and filename != 'manager.py':
                # 构建模块路径
                module_path = os.path.join(plugins_dir, filename)
                module_name = filename[:-3]  # 去掉 .py 后缀
                
                # 动态加载模块
                spec = importlib.util.spec_from_file_location(module_name, module_path)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[module_name] = module
                    spec.loader.exec_module(module)
                    
                    # 查找并注册模块中的所有 PluginBase 子类
                    for name, obj in module.__dict__.items():
                        if inspect.isclass(obj) and issubclass(obj, PluginBase) and obj != PluginBase:
                            self.register_plugin(obj)

    def run_all_plugin(self, target: str) -> Dict[str, Optional[VulnerabilityInfo]]:
        """运行所有插件
            target: 目标地址
            return:
                Dict[str, Optional[VulnerabilityInfo]] -> 插件名称和漏洞信息的字典
        """        
        results = {}
        for plugin_name, plugin_class in self._plugins_dict.items():
            if plugin_class:
                plugin_instance = plugin_class()
                if plugin_instance.enable:  # 只运行启用的插件
                    try:
                        result = plugin_instance.start(target)
                        results[plugin_name] = result
                    except Exception as e:
                        print(f"运行插件 {plugin_name} 时出错: {str(e)}")
        
        # 按优先级排序结果
        return results

    def run_single_plugin(self, plugin_name: str, target: str) -> Optional[VulnerabilityInfo]:
        """运行单个插件
            plugin_name: 插件名称
            target: 目标地址
            return:
                Optional[VulnerabilityInfo] -> 漏洞信息
        """
        if plugin_name not in self._plugins_dict:
            raise ValueError(f"插件 {plugin_name} 不存在")
            
        plugin_class = self._plugins_dict[plugin_name]
        plugin_instance = plugin_class()
        
        if not plugin_instance.enable:
            print(f"插件 {plugin_name} 已禁用")
            return None
            
        try:
            return plugin_instance.start(target)
        except Exception as e:
            print(f"运行插件 {plugin_name} 时出错: {str(e)}")
            return None
            
    def _run_plugin_thread(self, plugin_name: str, plugin_class: Type[PluginBase], target: str, results: Dict[str, Optional[VulnerabilityInfo]], lock: threading.Lock) -> None:
        """在线程中运行插件
            plugin_name: 插件名称
            plugin_class: 插件类
            target: 目标地址
            results: 结果字典
            lock: 线程锁
        """
        plugin_instance = plugin_class()
        if not plugin_instance.enable:  # 只运行启用的插件
            return
            
        try:
            result = plugin_instance.start(target)
            with lock:
                results[plugin_name] = result
        except Exception as e:
            print(f"运行插件 {plugin_name} 时出错: {str(e)}")
            
    def run_all_plugin_threaded(self, target: str, max_workers: int = 5) -> Dict[str, Optional[VulnerabilityInfo]]:
        """使用多线程运行所有插件
            target: 目标地址
            max_workers: 最大线程数
            return:
                Dict[str, Optional[VulnerabilityInfo]] -> 插件名称和漏洞信息的字典
        """
        results = {}
        lock = threading.Lock()
        
        # 获取启用的插件列表
        enabled_plugins = []
        for plugin_name, plugin_class in self._plugins_dict.items():
            if plugin_class:
                plugin_instance = plugin_class()
                if plugin_instance.enable:
                    enabled_plugins.append((plugin_name, plugin_class))
        
        # 如果插件数量少于线程数，调整线程数
        thread_count = min(max_workers, len(enabled_plugins))
        if thread_count == 0:
            return results
            
        # 使用线程池运行插件
        with ThreadPoolExecutor(max_workers=thread_count) as executor:
            futures = []
            for plugin_name, plugin_class in enabled_plugins:
                future = executor.submit(
                    self._run_plugin_thread,
                    plugin_name,
                    plugin_class,
                    target,
                    results,
                    lock
                )
                futures.append(future)
                
            # 等待所有任务完成
            for future in futures:
                try:
                    future.result()
                except Exception as e:
                    print(f"线程池执行出错: {str(e)}")
        
        return results
