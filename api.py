from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

# Импортируем SQL модули
from Students_SQL import get_students as sql_get_students, create_student as sql_create_student, update_student as sql_update_student, delete_student as sql_delete_student, get_statistics as sql_get_statistics
from Groups_SQL import get_groups as sql_get_groups, create_group as sql_create_group, update_group as sql_update_group, delete_group as sql_delete_group
from Science_SQL import get_sciences as sql_get_sciences, create_science as sql_create_science, update_science as sql_update_science, delete_science as sql_delete_science
from Curs_SQL import get_curses as sql_get_curses, create_curs as sql_create_curs, update_curs as sql_update_curs, delete_curs as sql_delete_curs

from Curs_SQL import get_curs_statistics as sql_get_curs_statistics
from Science_SQL import get_science_statistics as sql_get_science_statistics
from Groups_SQL import get_group_statistics as sql_get_group_statistics

app = FastAPI(title="Student Monitoring API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
class StudentBase(BaseModel):
    FIO: str
    Group_id: int
    Curs_id: int
    Science_id: int

class CursBase(BaseModel):
    curs_name: str

class ScienceBase(BaseModel):
    science_name: str

class GroupBase(BaseModel):
    group_name: str

class StatisticsResponse(BaseModel):
    total_students: int
    students_by_group: dict
    students_by_science: dict

class CursStatisticsResponse(BaseModel):
    total_curs: int
    most_popular_curs: dict
    least_popular_curs: dict

class ScienceStatisticsResponse(BaseModel):
    total_science: int
    most_popular_science: dict
    least_popular_science: dict

class GroupStatisticsResponse(BaseModel):
    total_groups: int
    most_popular_group: dict
    least_popular_group: dict

@app.get("/api/students")
async def get_students(group_id: Optional[int] = None, science_id: Optional[int] = None):
    students = sql_get_students(group_id, science_id)
    return [dict(student) for student in students]

@app.post("/api/students", response_model=dict)
async def create_student(student: StudentBase):
    student_id = sql_create_student(student.FIO, student.Group_id, student.Curs_id, student.Science_id)
    return {"message": "Student created successfully", "id": student_id}

@app.put("/api/students/{student_id}", response_model=dict)
async def update_student(student_id: int, student: StudentBase):
    sql_update_student(student_id, student.FIO, student.Group_id, student.Curs_id, student.Science_id)
    return {"message": "Student updated successfully", "id": student_id}

@app.delete("/api/students/{student_id}")
async def delete_student(student_id: int):
    sql_delete_student(student_id)
    return {"message": "Student deleted successfully"}

@app.get("/api/statistics", response_model=StatisticsResponse)
async def get_statistics():
    return sql_get_statistics()

@app.get("/api/groups")
async def get_groups():
    groups = sql_get_groups()
    return [dict(group) for group in groups]

@app.post("/api/groups", response_model=dict)
async def create_group(group: GroupBase):
    group_id = sql_create_group(group.group_name)
    return {"message": "Group created successfully", "id": group_id}

@app.put("/api/groups/{group_id}", response_model=dict)
async def update_group(group_id: int, group: GroupBase):
    sql_update_group(group_id, group.group_name)
    return {"message": "Group updated successfully", "id": group_id}

@app.delete("/api/groups/{group_id}")
async def delete_group(group_id: int):
    sql_delete_group(group_id)
    return {"message": "Group deleted successfully"}

@app.get("/api/sciences")
async def get_sciences():
    sciences = sql_get_sciences()
    return [dict(science) for science in sciences]

@app.post("/api/sciences", response_model=dict)
async def create_science(science: ScienceBase):
    science_id = sql_create_science(science.science_name)
    return {"message": "Science created successfully", "id": science_id}

@app.put("/api/sciences/{science_id}", response_model=dict)
async def update_science(science_id: int, science: ScienceBase):
    sql_update_science(science_id, science.science_name)
    return {"message": "Science updated successfully", "id": science_id}

@app.delete("/api/sciences/{science_id}")
async def delete_science(science_id: int):
    sql_delete_science(science_id)
    return {"message": "Science deleted successfully"}

@app.get("/api/curses")
async def get_curses():
    curses = sql_get_curses()
    return [dict(curs) for curs in curses]

@app.post("/api/curses", response_model=dict)
async def create_curs(curs: CursBase):
    curs_id = sql_create_curs(curs.curs_name)
    return {"message": "Curs created successfully", "id": curs_id}

@app.put("/api/curses/{curs_id}", response_model=dict)
async def update_curs(curs_id: int, curs: CursBase):
    sql_update_curs(curs_id, curs.curs_name)
    return {"message": "Curs updated successfully", "id": curs_id}

@app.delete("/api/curses/{curs_id}")
async def delete_curs(curs_id: int):
    sql_delete_curs(curs_id)
    return {"message": "Curs deleted successfully"}

@app.get("/api/statistics/curs", response_model=CursStatisticsResponse)
async def get_curs_statistics():
    return sql_get_curs_statistics()

@app.get("/api/statistics/science", response_model=ScienceStatisticsResponse)
async def get_science_statistics():
    return sql_get_science_statistics()

@app.get("/api/statistics/groups", response_model=GroupStatisticsResponse)
async def get_group_statistics():
    return sql_get_group_statistics()

def run_api():
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)

if __name__ == "__main__":
    run_api()