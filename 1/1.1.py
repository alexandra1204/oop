class Point2d:
    WIDTH = 800
    HEIGHT = 600


    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    @property
    def x(self) -> int:
        return self._x

    @x.setter
    def x(self, value: int):
        if not (0 <= value <= self.WIDTH):
            raise ValueError(f"x must be between 0 and {self.WIDTH}")
        self._x = value

    @property
    def y(self) -> int:
        return self._y

    @y.setter
    def y(self, value: int):
        if not (0 <= value <= self.HEIGHT):
            raise ValueError(f"y must be between 0 and {self.HEIGHT}")
        self._y = value

    def __eq__(self, other) -> bool:
        if not isinstance(other, Point2d):
            return False
        return self.x == other.x and self.y == other.y

    def __str__(self) -> str:
        return f"Point2d(x={self.x}, y={self.y})"

    def __repr__(self) -> str:
        return f"Point2d(x={self.x}, y={self.y})"


p1 = Point2d(100, 200)
p2 = Point2d(100, 200)
p3 = Point2d(300, 400)

# eq
print(p1 == p2)
print(p1 == p3)

# str
print(p1)

# ограничения
try:
    p4 = Point2d(800, 700)
except ValueError as e:
    print(e)

p = Point2d(50, 60)
