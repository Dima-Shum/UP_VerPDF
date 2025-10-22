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

def get_sciences():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT ID, Science_name FROM science ORDER BY Science_name")
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sciences: {str(e)}")
    finally:
        conn.close()

def create_science(science_name: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO science (science_name) VALUES (%s) RETURNING id",
                (science_name,)
            )
            science_id = cursor.fetchone()[0]
            conn.commit()
            return science_id
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating science: {str(e)}")
    finally:
        conn.close()

def update_science(science_id: int, science_name: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE science SET science_name = %s WHERE id = %s RETURNING id",
                (science_name, science_id)
            )
            result = cursor.fetchone()
            if not result:
                raise HTTPException(status_code=404, detail="Science not found")
            conn.commit()
            return science_id
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating science: {str(e)}")
    finally:
        conn.close()

def delete_science(science_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM science WHERE id = %s", (science_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Science not found")
            conn.commit()
            return True
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting science: {str(e)}")
    finally:
        conn.close()


def get_science_statistics():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            # Общее количество направлений
            cursor.execute("SELECT COUNT(id) as total FROM science")
            total_science = cursor.fetchone()['total']

            # Направление с наибольшим количеством студентов
            cursor.execute('''
                SELECT sc.science_name, COUNT(s.id) as student_count 
                FROM science sc 
                LEFT JOIN students s ON sc.id = s.science_id 
                GROUP BY sc.id, sc.science_name 
                ORDER BY student_count DESC 
                LIMIT 1
            ''')
            most_popular_science = cursor.fetchone()

            # Направление с наименьшим количеством студентов
            cursor.execute('''
                SELECT sc.science_name, COUNT(s.id) as student_count 
                FROM science sc 
                LEFT JOIN students s ON sc.id = s.science_id 
                GROUP BY sc.id, sc.science_name 
                ORDER BY student_count ASC 
                LIMIT 1
            ''')
            least_popular_science = cursor.fetchone()

            return {
                "total_science": total_science,
                "most_popular_science": most_popular_science,
                "least_popular_science": least_popular_science
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching science statistics: {str(e)}")
    finally:
        conn.close()