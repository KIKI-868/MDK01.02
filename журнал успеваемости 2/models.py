class Group:
    def __init__(self, id, name):
        self.id = id
        self.name = name

class Student:
    def __init__(self, id, name, group_id, birth_date, contact):
        self.id = id
        self.name = name
        self.group_id = group_id
        self.birth_date = birth_date
        self.contact = contact

class Discipline:
    def __init__(self, id, name, teacher_id):
        self.id = id
        self.name = name
        self.teacher_id = teacher_id

class Vedomost:
    def __init__(self, id, discipline_id, group_id, work_type, date):
        self.id = id
        self.discipline_id = discipline_id
        self.group_id = group_id
        self.work_type = work_type
        self.date = date