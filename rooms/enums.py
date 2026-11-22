from enum import Enum


class RoomsStatus(str,Enum):
  FREE = "Free"
  USED = "Used"
  INACCESSIBLE = "Inaccessible"


class RoomsTypes(str, Enum):
    LABORATORY = "Laboratory"
    CLASSROOM = "Classroom"
    TEACHER = "Teacher"
    OTHERS = "Others"
    MANAGEMENT = "Management"
    
class DevicesTypes(str, Enum):
    SENSORS = "Sensors"