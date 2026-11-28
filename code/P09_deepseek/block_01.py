# models.py
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __repr__(self):
        return f"Person(name={self.name!r}, age={self.age})"

    def __eq__(self, other):
        return isinstance(other, Person) and (self.name, self.age) == (other.name, other.age)
