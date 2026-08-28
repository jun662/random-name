"""random_name_type 的公开异常。"""


class NamePoolExhaustedError(RuntimeError):
    """当前家族生成条件下的所有候选姓名均已使用。"""
