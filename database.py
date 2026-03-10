import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="VideoClub_APEC",
    )


class VideoClubDAO:

    @staticmethod
    def listar_generos():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM generos WHERE estado = 'Activo'")
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def listar_clientes():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, nombre, cedula FROM clientes WHERE estado = 'Activo'"
        )
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def listar_articulos():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, titulo, costo_renta FROM articulos WHERE estado = 'Activo'"
        )
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def listar_empleados():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre FROM empleados WHERE estado = 'Activo'")
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def insertar_genero(descripcion):
        db = get_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO generos (descripcion, estado) VALUES (%s, 'Activo')",
            (descripcion,),
        )
        db.commit()
        db.close()

    @staticmethod
    def registrar_renta(id_emp, id_art, id_cli, dias, monto_total, comentario):
        db = get_connection()
        cursor = db.cursor()
        sql = """INSERT INTO rentas 
                 (id_empleado, id_articulo, id_cliente, fecha_renta, cantidad_dias, monto_dia, comentario, estado) 
                 VALUES (%s, %s, %s, CURDATE(), %s, %s, %s, 'Activa')"""
        monto_dia = float(monto_total) / int(dias)
        cursor.execute(sql, (id_emp, id_art, id_cli, dias, monto_dia, comentario))
        db.commit()
        db.close()

    @staticmethod
    def listar_rentas():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM rentas")
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def devolver_renta(no_renta):
        db = get_connection()
        cursor = db.cursor()
        sql = "UPDATE rentas SET estado = 'Finalizada' WHERE no_renta = %s"
        cursor.execute(sql, (no_renta,))
        db.commit()
        db.close()

    @staticmethod
    def insertar_articulo(titulo, id_genero, costo):
        db = get_connection()
        cursor = db.cursor()
        sql = "INSERT INTO articulos (titulo, id_genero, costo_renta, estado) VALUES (%s, %s, %s, 'Activo')"
        cursor.execute(sql, (titulo, id_genero, costo))
        db.commit()
        db.close()

    @staticmethod
    def listar_articulos_completo():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        sql = """
            SELECT a.*, g.descripcion as genero_nombre 
            FROM articulos a 
            JOIN generos g ON a.id_genero = g.id
        """
        cursor.execute(sql)
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def eliminar_genero(id_genero):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.execute("DELETE FROM generos WHERE id = %s", (id_genero,))
            db.commit()
        except Exception as e:
            print(f"No se pudo eliminar: {e}")
        finally:
            db.close()

    @staticmethod
    def eliminar_renta(no_renta):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.execute("DELETE FROM rentas WHERE no_renta = %s", (no_renta,))
            db.commit()
        except Exception as e:
            print(f"Error al eliminar renta: {e}")
        finally:
            db.close()

    @staticmethod
    def insertar_empleado(nombre, cedula, tanda, comision, fecha):
        db = get_connection()
        cursor = db.cursor()
        sql = "INSERT INTO empleados (nombre, cedula, tanda, porcentaje_comision, fecha_ingreso) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql, (nombre, cedula, tanda, comision, fecha))
        db.commit()
        db.close()

    @staticmethod
    def listar_empleados():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM empleados")
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def eliminar_empleado(id_empleado):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.execute("DELETE FROM empleados WHERE id = %s", (id_empleado,))
            db.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar empleado: {e}")
            return False
        finally:
            db.close()
