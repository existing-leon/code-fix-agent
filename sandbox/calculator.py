def average(numbers: list[float]) -> float:
        """计算平均值；空列表返回 0.0。"""
        if not numbers:
            return 0.0

        return sum(numbers) / len(numbers)
    