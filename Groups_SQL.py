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

def get_groups():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT ID, Group_name FROM groups ORDER BY Group_name")
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching groups: {str(e)}")
    finally:
        conn.close()

def create_group(group_name: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO groups (group_name) VALUES (%s) RETURNING id",
                (group_name,)
            )
            group_id = cursor.fetchone()[0]
            conn.commit()
            return group_id
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating group: {str(e)}")
    finally:
        conn.close()

def update_group(group_id: int, group_name: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE groups SET group_name = %s WHERE id = %s RETURNING id",
                (group_name, group_id)
            )
            result = cursor.fetchone()
            if not result:
                raise HTTPException(status_code=404, detail="Group not found")
            conn.commit()
            return group_id
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating group: {str(e)}")
    finally:
        conn.close()

def delete_group(group_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM groups WHERE id = %s", (group_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Group not found")
            conn.commit()
            return True
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting group: {str(e)}")
    finally:
        conn.close()


def get_group_statistics():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            # Общее количество групп
            cursor.execute("SELECT COUNT(id) as total FROM groups")
            total_groups = cursor.fetchone()['total']

            # Группа с наибольшим количеством студентов
            cursor.execute('''
                SELECT g.group_name, COUNT(s.id) as student_count 
                FROM groups g 
                LEFT JOIN students s ON g.id = s.group_id 
                GROUP BY g.id, g.group_name 
                ORDER BY student_count DESC 
                LIMIT 1
            ''')
            most_popular_group = cursor.fetchone()

            # Группа с наименьшим количеством студентов
            cursor.execute('''
                SELECT g.group_name, COUNT(s.id) as student_count 
                FROM groups g 
                LEFT JOIN students s ON g.id = s.group_id 
                GROUP BY g.id, g.group_name 
                ORDER BY student_count ASC 
                LIMIT 1
            ''')
            least_popular_group = cursor.fetchone()

            return {
                "total_groups": total_groups,
                "most_popular_group": most_popular_group,
                "least_popular_group": least_popular_group
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching group statistics: {str(e)}")
    finally:
        conn.close()