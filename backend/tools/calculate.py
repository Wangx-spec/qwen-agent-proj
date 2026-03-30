from typing import Any, Dict

from .base import BaseTool, register_tool

@register_tool('calculate_sum')
class CalculateSumTool(BaseTool):
    name = 'calculate_sum'
    description = '计算两个数的和，输入参数 a 和 b，返回和。'
    parameters = [
        {
            'name': 'a',
            'type': 'number',
            'description': '第一个数',
            'required': True,
        },
        {
            'name': 'b',
            'type': 'number',
            'description': '第二个数',
            'required': True,
        },
    ]

    def call(self, params: Dict[str, Any], **kwargs: Any) -> str:
        a = params['a']
        b = params['b']
        return str(a + b)