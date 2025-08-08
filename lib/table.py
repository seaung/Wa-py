from typing import List, Optional, Any


class Table:
    """表格输出类
        用于美化输出，提供一个终端可视化的表格输出展示结果
    """
    def __init__(self, headers: Optional[List[str]] = None, data: Optional[List[List[Any]]] = None) -> None:
        self.headers: List[str] = headers or []
        self.data: List[List[Any]] = data or []
        self.column_widths: List[int] = []

    def add_row(self, row: List[Any]) -> None:
        """添加行
            用于添加表格行
            row: 行数据，接受一个Any类型的列表
            return:
                None
        """
        self.data.append(row)

    def set_headers(self, headers: List[str]) -> None:
        """添加表头
            为表格添加表头
            headers: 表头列表，接受一个Any类型的列表
            return:
                None
        """
        self.headers = headers

    def _calculate_column_widths(self) -> List[Any]:
        """ 计算列的宽度
            return:
                List[Any]
        """
        if not self.headers and not self.data:
            return []
        all_rows = []
        if self.headers:
            all_rows.append(self.headers)
        all_rows.extend(self.data)

        max_columns = max(len(row) for row in all_rows) if all_rows else 0
        column_widths = []

        for col_idx in range(max_columns):
            max_width = 0
            for row in all_rows:
                if col_idx < len(row):
                    cell_content = str(row[col_idx])
                    width = self._get_display_width(cell_content)
                    max_width = max(max_width, width)
            column_widths.append(max(3, min(max_width, 50)))

        return column_widths

    def _get_display_width(self, text: str) -> int:
        """计算文本的显示宽度,处理中文字符
            text: 显示的文本
            return:
                返回字符宽度
        """
        width = 0
        for char in str(text):
            # 中文字符和一些特殊字符宽度为2，其他为1
            if ord(char) > 127:  # 非ASCII字符
                width += 2
            else:
                width += 1
        return width

    def _pad_string(self, text, width) -> str:
        """根据显示宽度填充字符串
            text: 显示字符
            width: 宽度
            return:
                返回截断的字符
        """
        text = str(text)
        text_width = self._get_display_width(text)
        padding_needed = width - text_width
        
        if padding_needed > 0:
            return text + ' ' * padding_needed
        else:
            # 如果文本过长，进行截断
            return self._truncate_string(text, width)
    
    def _truncate_string(self, text, max_width) -> str:
        """截断字符串到指定宽度
            text: 显示的字符
            max_width: 最大宽度
            return:
                被截断的字符
        """
        if max_width <= 0:
            return ""
            
        result = ""
        current_width = 0
        
        for char in text:
            char_width = 2 if ord(char) > 127 else 1
            if current_width + char_width > max_width - 1:  # 留一个位置给省略号
                break
            result += char
            current_width += char_width
            
        # 如果截断了，添加省略号
        if len(result) < len(text):
            # 确保省略号能放下
            while current_width + 1 > max_width - 1 and result:
                removed_char = result[-1]
                result = result[:-1]
                current_width -= 2 if ord(removed_char) > 127 else 1
            result += "…"
            
        return result
    
    def _create_separator(self, widths, char='-') -> str:
        """创建分隔线
            widths: 宽度
            char: 字符
            return:
                返回分割线
        """
        parts = []
        for width in widths:
            parts.append(char * (width + 2))  # +2 是为了边框间距
        return '+' + '+'.join(parts) + '+'
    
    def _format_row(self, row, widths) -> str:
        """格式化一行数据
            row: 行
            widths: 宽度
            return:
                返回格式化后的行
        """
        cells = []
        for i, cell in enumerate(row):
            if i < len(widths):
                formatted_cell = self._pad_string(str(cell), widths[i])
                cells.append(' ' + formatted_cell + ' ')
            else:
                cells.append(' ' + str(cell) + ' ')
                
        # 如果行的列数少于计算的列数，补充空列
        while len(cells) < len(widths):
            width = widths[len(cells)]
            cells.append(' ' + ' ' * width + ' ')
            
        return '|' + '|'.join(cells) + '|'
    
    def display(self) -> None:
        """显示表格"""
        if not self.headers and not self.data:
            print("空表格")
            return
            
        # 计算列宽
        self.column_widths = self._calculate_column_widths()
        
        if not self.column_widths:
            print("无法计算表格宽度")
            return
            
        # 创建分隔线
        separator = self._create_separator(self.column_widths)
        header_separator = self._create_separator(self.column_widths, '=')
        
        # 打印表格
        print(separator)
        
        # 打印表头
        if self.headers:
            print(self._format_row(self.headers, self.column_widths))
            print(header_separator)
        
        # 打印数据行
        for row in self.data:
            print(self._format_row(row, self.column_widths))
            print(separator)
    
    def __str__(self):
        """返回表格的字符串表示"""
        import io
        import sys
        
        # 重定向输出到字符串
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()
        
        try:
            self.display()
            return buffer.getvalue()
        finally:
            sys.stdout = old_stdout

