from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import urllib.request
import urllib.error
from urllib.parse import urlparse


@dataclass
class VulnerabilityInfo:
    name: str
    description: str
    solution: str
    risk_level: int
    references: List[str]
    details: Dict[str, Any]


class PluginBase(ABC):
    """插件基类
    """
    def __init__(self) -> None:
        self.name: Any = self.__class__.__name__
        self.description: str = ''
        self.enable: bool = True
        self.priority = 0
        self.session = None

    @abstractmethod
    def start(self, target: str) -> Optional[VulnerabilityInfo]:
        """每个子类都需要实现start方法
        target: 目标地址
        return:
            Optional[VulnerabilityInfo] -> 漏洞结果信息
        """
        raise NotImplementedError


    def send_request(self, method: str, url: str, **kwargs: Any) -> Any:
        """发送http请求
            method: 请求方法
            url: 目标地址
            **kwargs: 附加参数
        """
        import ssl
        import socket
        from http.client import IncompleteRead
        
        headers = kwargs.get('headers', {})
        data = kwargs.get('data')
        verify = kwargs.get('verify', False)  # 默认不验证证书
        timeout = kwargs.get('timeout', 10)   # 默认超时时间为10秒
        
        if isinstance(data, str):
            data = data.encode('utf-8')
            
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            # 创建一个不验证证书的上下文
            if not verify:
                context = ssl._create_unverified_context()
                return urllib.request.urlopen(req, context=context, timeout=timeout)
            else:
                return urllib.request.urlopen(req, timeout=timeout)
        except (urllib.error.URLError, socket.timeout, IncompleteRead, Exception) as e:
            return e

    def parser_response(self, response: Any) -> Dict[str, Any]:
        """解析响应
            response: 响应对象
            return:
                Dict[str, Any] -> 解析后的响应
        """
        from http.client import IncompleteRead
        import socket
        
        # 处理各种错误情况
        if isinstance(response, urllib.error.URLError):
            return {
                "status_code": 0,
                "headers": {},
                "content": str(getattr(response, 'reason', str(response))),
            }
        elif isinstance(response, socket.timeout):
            return {
                "status_code": 0,
                "headers": {},
                "content": "请求超时",
            }
        elif isinstance(response, IncompleteRead):
            return {
                "status_code": 0,
                "headers": {},
                "content": f"读取响应不完整: {str(response)}",
            }
        elif isinstance(response, Exception):
            return {
                "status_code": 0,
                "headers": {},
                "content": f"请求出错: {str(response)}",
            }
            
        # 处理正常响应
        try:
            return {
                "status_code": response.status,
                "headers": dict(response.getheaders()),
                "content": response.read().decode('utf-8', errors='ignore'),
            }
        except Exception as e:
            return {
                "status_code": 0,
                "headers": {},
                "content": f"解析响应出错: {str(e)}",
            }
