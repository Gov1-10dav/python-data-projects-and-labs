from copy import deepcopy
class Student:
    def __init__(self, name, grades):
        self.name = name
        self.grades = grades

    def clone(self):
        return deepcopy(self)

stud1 = Student("Alferov", [3,4,5])
stud2 = stud1.clone()

stud2.name = "Dmitriy"
stud2.grades.append(5)

print(stud1.name, stud1.grades)
print(stud2.name, stud2.grades)