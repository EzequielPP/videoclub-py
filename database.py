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
                 (id_cliente, id_empleado, id_articulo, fecha_renta, cantidad_dias, monto_renta, comentario, estado) 
                 VALUES (%s, %s, %s, CURDATE(), %s, %s, %s, 'Activa')"""

        cursor.execute(sql, (id_cli, id_emp, id_art, dias, monto_total, comentario))
        db.commit()
        db.close()

    @staticmethod
    def listar_rentas():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        sql = """
            SELECT r.no_renta, c.nombre AS nombre_cliente, a.titulo AS titulo_pelicula, 
                r.monto_renta, r.estado, r.fecha_devolucion, r.fecha_renta, 
                r.cantidad_dias, r.comentario
            FROM rentas r
            JOIN clientes c ON r.id_cliente = c.id
            JOIN articulos a ON r.id_articulo = a.id
            ORDER BY r.no_renta DESC
        """
        cursor.execute(sql)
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

    @staticmethod
    def eliminar_articulo(id_articulo):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.execute("DELETE FROM articulos WHERE id = %s", (id_articulo,))
            db.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar película: {e}")
            return False
        finally:
            db.close()

    @staticmethod
    def validar_cedula_dominicana(cedula):
        cedula = cedula.replace("-", "").replace(" ", "")

        if len(cedula) != 11 or not cedula.isdigit() or len(set(cedula)) <= 1:
            return False

        suma = 0
        verificador_recibido = int(cedula[10])

        for i in range(10):
            digito = int(cedula[i])
            peso = 2 if i % 2 != 0 else 1
            mult = digito * peso

            if mult > 9:
                mult = (mult // 10) + (mult % 10)

            suma += mult

        verificador_esperado = (10 - (suma % 10)) % 10

        return verificador_recibido == verificador_esperado

    @staticmethod
    def insertar_cliente(nombre, cedula, telefono, direccion, tipo, limite):
        db = get_connection()
        cursor = db.cursor()
        sql = "INSERT INTO clientes (nombre, cedula, telefono, direccion, tipo_persona, limite_credito) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(sql, (nombre, cedula, telefono, direccion, tipo, limite))
        db.commit()
        db.close()

    @staticmethod
    def listar_clientes():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM clientes")
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def eliminar_cliente(id_cliente):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.execute("DELETE FROM clientes WHERE id = %s", (id_cliente,))
            db.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar cliente: {e}")
            return False
        finally:
            db.close()

    @staticmethod
    def registrar_devolucion(no_renta):
        db = get_connection()
        cursor = db.cursor()
        try:
            # Actualizamos el estado y la fecha de devolución al día de hoy
            sql = "UPDATE rentas SET estado = 'Devuelto', fecha_devolucion = CURDATE() WHERE no_renta = %s"
            cursor.execute(sql, (no_renta,))
            db.commit()
            return True
        except Exception as e:
            print(f"Error en devolución: {e}")
            return False
        finally:
            db.close()

    @staticmethod
    def obtener_datos_reporte_pdf():
        db = get_connection()
        cursor = db.cursor(dictionary=True)
        sql = """
            SELECT r.no_renta, c.nombre AS nombre_cliente, a.titulo AS titulo_pelicula, 
                r.monto_renta, r.estado, r.fecha_renta, r.cantidad_dias
            FROM rentas r
            JOIN clientes c ON r.id_cliente = c.id
            JOIN articulos a ON r.id_articulo = a.id
            ORDER BY r.fecha_renta DESC
        """
        cursor.execute(sql)
        res = cursor.fetchall()
        db.close()
        return res

    @staticmethod
    def obtener_datos_reporte_pdf():
        return VideoClubDAO.listar_rentas()

    @staticmethod
    def limpiar_historial_devueltos():
        db = get_connection()
        cursor = db.cursor()
        try:
            sql = "DELETE FROM rentas WHERE estado IN ('Devuelto', 'Finalizada')"
            cursor.execute(sql)
            db.commit()
            return True
        except Exception as e:
            print(f"Error al limpiar historial: {e}")
            return False
        finally:
            db.close()
