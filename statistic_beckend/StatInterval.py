class Interval:
    def __init__(self, l_bracket: bool, left: float, right: float, r_bracket: bool):
        self.l_bracket = l_bracket
        self.left = left
        self.right = right
        self.r_bracket = r_bracket

    def in_the_interval(self, tmp: float):
        if self.left <= tmp < self.right:
            return True
        if self.r_bracket and tmp == self.right:
            return True
        return False

    def __str__(self):
        return f"[{self.left};{self.right}{']' if self.r_bracket else ')'}"

    def __repr__(self):
        return f"Interval({self.left}, {self.right})"

    def to_serializable(self):
        return {
            'left': self.left,
            'right': self.right,
            'l_bracket': self.l_bracket,
            'r_bracket': self.r_bracket,
            'str': str(self)
        }