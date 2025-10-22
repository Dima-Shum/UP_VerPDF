import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import HTTPException

def get_db_connection():
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            dbname='ShumovDdb',
            user='postgres',
            password='1234',
            client_encoding='UTF8'
        )
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

def get_students(group_id=None, science_id=None):
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            query = '''
                SELECT 
                    s.id, 
                    s.fio, 
                    g.group_name, 
                    c.curs_name,   
                    sc.science_name,
                    s.group_id,
                    s.curs_id,
                    s.science_id
                FROM students s
                LEFT JOIN groups g ON s.group_id = g.id
                LEFT JOIN curs c ON s.curs_id = c.id
                LEFT JOIN science sc ON s.science_id = sc.id
                WHERE 1=1
            '''
            params = []

            if group_id is not None:
                query += " AND s.group_id = %s"
                params.append(group_id)

            if science_id is not None:
                query += " AND s.science_id = %s"
                params.append(science_id)

            query += " ORDER BY s.id"
            cursor.execute(query, params)
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
    finally:
        conn.close()

def create_student(FIO: str, Group_id: int, Curs_id: int, Science_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO Students (FIO, Group_id, Curs_id, Science_id) VALUES (%s, %s, %s, %s) RETURNING ID",
                (FIO, Group_id, Curs_id, Science_id)
            )
            student_id = cursor.fetchone()[0]
            conn.commit()
            return student_id
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating student: {str(e)}")
    finally:
        conn.close()

def update_student(student_id: int, FIO: str, Group_id: int, Curs_id: int, Science_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """UPDATE Students 
                SET FIO = %s, Group_id = %s, Curs_id = %s, Science_id = %s 
                WHERE id = %s RETURNING id""",
                (FIO, Group_id, Curs_id, Science_id, student_id)
            )
            result = cursor.fetchone()
            if not result:
                raise HTTPException(status_code=404, detail="Student not found")
            conn.commit()
            return student_id
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating student: {str(e)}")
    finally:
        conn.close()

def delete_student(student_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM Students WHERE id = %s", (student_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Student not found")
            conn.commit()
            return True
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting student: {str(e)}")
    finally:
        conn.close()

def get_statistics():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT COUNT(ID) as total FROM Students")
            total_students = cursor.fetchone()['total']

            cursor.execute('''
                SELECT g.Group_name, COUNT(s.ID) as count 
                FROM Groups g 
                LEFT JOIN Students s ON g.ID = s.Group_id 
                GROUP BY g.ID, g.Group_name
            ''')
            students_by_group = {row['group_name']: row['count'] for row in cursor.fetchall()}

            cursor.execute('''
                SELECT sc.Science_name, COUNT(s.ID) as count 
                FROM Science sc 
                LEFT JOIN Students s ON sc.ID = s.Science_id 
                GROUP BY sc.ID, sc.Science_name
            ''')
            students_by_science = {row['science_name']: row['count'] for row in cursor.fetchall()}

            return {
                "total_students": total_students,
                "students_by_group": students_by_group,
                "students_by_science": students_by_science
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching statistics: {str(e)}")
    finally:
        conn.close()