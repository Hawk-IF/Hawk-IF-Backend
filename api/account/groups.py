from enum import Enum


class SystemGroups(Enum):
    
    INSTITUTION_COORDINATOR = "institution_coordinator"
    TEACHER_GROUP="teacher"
    COORDINATOR_GROUP="coordinator"
    COADS_GROUP="coads"
    STUDENT_GROUP="student"
    VISITOR = "visitor"