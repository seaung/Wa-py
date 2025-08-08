from typing import Optional
from plugins.base import PluginBase, VulnerabilityInfo
from urllib.parse import urlparse


class ExamplePlugin(PluginBase):
    """示例插件，用于检测网站是否存在某个特定路径
    """
    
    def __init__(self):
        super().__init__()
        self.enable = True  # 启用插件
        self.priority = 1   # 设置优先级
        
    def start(self, target: str) -> Optional[VulnerabilityInfo]:
        """开始检测
            target: 目标地址
            return:
                Optional[VulnerabilityInfo] -> 漏洞信息
        """
        # 确保目标地址是完整的URL
        if not target.startswith('http'):
            target = f'http://{target}'
            
        # 构建测试路径
        test_path = '/robots.txt'
        parsed_url = urlparse(target)
        test_url = f"{parsed_url.scheme}://{parsed_url.netloc}{test_path}"
        
        try:
            print(f"正在检测 {test_url}")
            # 发送请求
            response = self.send_request('GET', test_url)
            
            # 解析响应
            result = self.parser_response(response)
            print(f"响应状态码: {result['status_code']}")
            print(f"响应内容前100个字符: {result['content'][:100]}")
            
            # 如果响应成功且包含特定内容，则认为存在漏洞
            if result["status_code"] == 200 and 'User-agent' in result["content"]:
                print("发现 robots.txt 文件")
                return VulnerabilityInfo(
                    name="Robots.txt Found",
                    risk_level=1,  # 低风险
                    description="网站存在 robots.txt 文件，可能泄露敏感目录信息",
                    solution="检查 robots.txt 文件中是否包含敏感目录，如果有，考虑移除或限制访问",
                    references=["https://example.com/robots-txt-security"],
                    details={
                        "url": test_url,
                        "content": result["content"][:200] + ("..." if len(result["content"]) > 200 else "")
                    }
                )
            print("未发现 robots.txt 文件或文件内容不符合条件")
            return None
        except Exception as e:
            print(f"ExamplePlugin 执行出错: {str(e)}")
            return None