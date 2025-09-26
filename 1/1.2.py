class Vector2d:
    def __init__(self, x: int, y: int):
        self._x = x
        self._y = y

    @property
    def x(self) -> int:
        return self._x

    @x.setter
    def x(self, value: int):
        if not isinstance(value, int):
            raise TypeError("x must be integer")
        self._x = value

    @property
    def y(self) -> int:
        return self._y

    @y.setter
    def y(self, value: int):
        if not isinstance(value, int):
            raise TypeError("y must be integer")
        self._y = value


    @classmethod
    def from_points(cls, start: 'Point2d', end: 'Point2d') -> 'Vector2d':
        return cls(end.x - start.x, end.y - start.y)


    def __getitem__(self, index: int) -> int: #Доступ к координатам по индексу
        if index == 0:
            return self.x
        elif index == 1:
            return self.y
        raise IndexError("Vector2d index out of range")

    def __setitem__(self, index: int, value: int): #Установка значения координаты по индексу
        if index == 0:
            self.x = value
        elif index == 1:
            self.y = value
        else:
            raise IndexError("Vector2d index out of range")


    def __iter__(self): #Итератор по координатам вектора
        yield self.x
        yield self.y

    def __len__(self) -> int: #Количество координат вектора
        return 2


    def __eq__(self, other: 'Vector2d') -> bool: #сравнениe объектов на эквивалентность
        if not isinstance(other, Vector2d):
            return False
        return self.x == other.x and self.y == other.y


    def __str__(self) -> str:
        return f"Vector2d({self.x}, {self.y})"

    def __repr__(self) -> str:
        return f"Vector2d({self.x}, {self.y})"


    def __abs__(self) -> float: #Вычисление модуля (длины) вектора
        return (self.x ** 2 + self.y ** 2) ** 0.5


    def __add__(self, other: 'Vector2d') -> 'Vector2d':
        if not isinstance(other, Vector2d):
            raise TypeError("Can only add Vector2d to Vector2d")
        return Vector2d(self.x + other.x, self.y + other.y)

    def __sub__(self, other: 'Vector2d') -> 'Vector2d':
        if not isinstance(other, Vector2d):
            raise TypeError("Can only subtract Vector2d from Vector2d")
        return Vector2d(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> 'Vector2d':
        if not isinstance(scalar, (int, float)):
            raise TypeError("Can only multiply by scalar")
        return Vector2d(int(self.x * scalar), int(self.y * scalar))

    def __truediv__(self, scalar: float) -> 'Vector2d':
        if not isinstance(scalar, (int, float)):
            raise TypeError("Can only divide by scalar")
        if scalar == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return Vector2d(int(self.x / scalar), int(self.y / scalar))

#метод инстанса с одним аргументовм
    def dot(self, other: 'Vector2d') -> float: #Скалярное
        if not isinstance(other, Vector2d):
            raise TypeError("Argument must be Vector2d")
        return self.x * other.x + self.y * other.y

    def cross(self, other: 'Vector2d') -> float: #Векторное
        if not isinstance(other, Vector2d):
            raise TypeError("Argument must be Vector2d")
        return self.x * other.y - self.y * other.x

#статический метод (метода класса) с двумя аргументами
    @staticmethod
    def dot_product(a: 'Vector2d', b: 'Vector2d') -> float:
        return a.dot(b)

    @staticmethod
    def cross_product(a: 'Vector2d', b: 'Vector2d') -> float:
        return a.cross(b)

    @staticmethod
    def triple_product(a: 'Vector2d', b: 'Vector2d', c: 'Vector2d') -> float:
        return a.cross(b) * c.x + a.cross(b) * c.y


v1 = Vector2d(3, 4)
v2 = Vector2d(1, 2)
v3 = Vector2d(1,2)
#getitem, setitem
print(f"Координата x через индекс: {v1[0]}\nКоордината y через индекс: {v1[1]}")

v1[0]=6
v1[1]=8

print(f"(x,y): {v1[0]}, {v1[1]}")

#iter, len
print("Координаты вектора:")
for coord in v1:
    print(coord)

print(f"длина v1 = {len(v1)}, длина v2 = {len(v2)}")

#eq

print(f"v1==v2 {v1==v2}, v2==v3 {v2==v3}")

#str
print(f"Вектор 1: {v1}")
print(f"Вектор 2: {v2}")

#abs
print(f"Модуль v1: {abs(v1)}")

# операции сложения, вычитания, умножения на число, деления на число
print(f"Сумма: {v1 + v2}")
print(f"Разность: {v1 - v2}")
print(f"Умножение на 2: {v1 * 2}")
print(f"Деление на 2: {v1 / 2}")

# скалярное произведение
print(v1.dot(v2))
print(Vector2d.dot_product(v1, v2))

# векторное произведение
print(v1.cross(v2))
print(Vector2d.cross_product(v1, v2))

# смешанное произведение
print(Vector2d.triple_product(v1, v2, v3))