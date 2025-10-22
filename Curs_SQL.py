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

def get_curses():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT id, curs_name FROM curs ORDER BY curs_name")
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching curses: {str(e)}")
    finally:
        conn.close()

def create_curs(curs_name: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO curs (curs_name) VALUES (%s) RETURNING id",
                (curs_name,)
            )
            curs_id = cursor.fetchone()[0]
            conn.commit()
            return curs_id
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating curs: {str(e)}")
    finally:
        conn.close()

def update_curs(curs_id: int, curs_name: str):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE curs SET curs_name = %s WHERE id = %s RETURNING id",
                (curs_name, curs_id)
            )
            result = cursor.fetchone()
            if not result:
                raise HTTPException(status_code=404, detail="Curs not found")
            conn.commit()
            return curs_id
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating curs: {str(e)}")
    finally:
        conn.close()

def delete_curs(curs_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM curs WHERE id = %s", (curs_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Curs not found")
            conn.commit()
            return True
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting curs: {str(e)}")
    finally:
        conn.close()


def get_curs_statistics():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            # Общее количество курсов
            cursor.execute("SELECT COUNT(id) as total FROM curs")
            total_curs = cursor.fetchone()['total']

            # Курс с наибольшим количеством студентов
            cursor.execute('''
                SELECT c.curs_name, COUNT(s.id) as student_count 
                FROM curs c 
                LEFT JOIN students s ON c.id = s.curs_id 
                GROUP BY c.id, c.curs_name 
                ORDER BY student_count DESC 
                LIMIT 1
            ''')
            most_popular_curs = cursor.fetchone()

            # Курс с наименьшим количеством студентов
            cursor.execute('''
                SELECT c.curs_name, COUNT(s.id) as student_count 
                FROM curs c 
                LEFT JOIN students s ON c.id = s.curs_id 
                GROUP BY c.id, c.curs_name 
                ORDER BY student_count ASC 
                LIMIT 1
            ''')
            least_popular_curs = cursor.fetchone()

            return {
                "total_curs": total_curs,
                "most_popular_curs": most_popular_curs,
                "least_popular_curs": least_popular_curs
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching curs statistics: {str(e)}")
    finally:
        conn.close()