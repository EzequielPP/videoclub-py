import time

from flask import (
    Flask,
    flash,
    make_response,
    redirect,
    render_template,
    request,
    session,
)
from fpdf import FPDF

from database import VideoClubDAO, get_connection

app = Flask(__name__)
app.secret_key = "mi_llave_secreta_super_segura"


@app.before_request
def proteger_rutas():
    rutas_publicas = ["login", "register", "static"]

    if "user" not in session and request.endpoint not in rutas_publicas:
        return redirect("/login")


@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")
    try:
        db = get_connection()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) FROM rentas")
        resultado_conteo = cursor.fetchone()
        total = resultado_conteo[0] if resultado_conteo else 0

        cursor.execute("SELECT SUM(monto_renta) FROM rentas")
        resultado_suma = cursor.fetchone()
        suma = resultado_suma[0] if resultado_suma[0] is not None else 0.0

        ganancia = float(suma)

        db.close()
    except Exception as e:
        total = 0
        ganancia = 0.0
        print(f"Error en dashboard: {e}")

    return render_template("index.html", total_rentas=total, ganancia=ganancia)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["usuario"]
        pwd = request.form["password"]

        db = get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM usuarios WHERE usuario = %s AND password = %s", (user, pwd)
        )
        usuario_encontrado = cursor.fetchone()
        db.close()

        if usuario_encontrado:
            session["user"] = usuario_encontrado["nombre"]
            session["rol"] = usuario_encontrado["rol"]
            return redirect("/")
        else:
            return "Usuario o contraseña incorrectos"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre = request.form["nombre"]
        usuario = request.form["usuario"]
        pwd = request.form["password"]

        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO usuarios (nombre, usuario, password) VALUES (%s, %s, %s)",
                (nombre, usuario, pwd),
            )
            db.commit()
            return redirect("/login")
        except Exception as e:
            return f"Error: El usuario ya existe o hubo un problema. {e}"
        finally:
            db.close()

    return render_template("register.html")


@app.route("/generos", methods=["GET", "POST"])
def gestion_generos():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        descripcion = request.form["descripcion"]
        VideoClubDAO.insertar_genero(descripcion)
        return redirect("/generos")

    lista = VideoClubDAO.listar_generos()
    return render_template("generos.html", generos=lista)


@app.route("/rentar", methods=["GET", "POST"])
def rentar():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        id_emp = request.form["empleado"]
        id_art = request.form["articulo"]
        id_cli = request.form["cliente"]
        dias = request.form["dias"]
        total = request.form["total_oculto"]
        comentario = request.form["comentario"]

        VideoClubDAO.registrar_renta(id_emp, id_art, id_cli, dias, total, comentario)
        return redirect("/reportes")

    empleados = VideoClubDAO.listar_empleados()
    articulos = VideoClubDAO.listar_articulos()
    clientes = VideoClubDAO.listar_clientes()

    return render_template(
        "rentar.html", empleados=empleados, articulos=articulos, clientes=clientes
    )


@app.route("/reportes")
def reportes():
    if "user" not in session:
        return redirect("/login")
    rentas = VideoClubDAO.listar_rentas()
    return render_template("reportes.html", rentas=rentas)


@app.route("/devolver/<int:id>")
def devolver(id):
    if "user" not in session:
        return redirect("/login")
    VideoClubDAO.devolver_renta(id)
    return redirect("/reportes")


@app.route("/articulos", methods=["GET", "POST"])
def gestion_articulos():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        titulo = request.form["titulo"]
        id_gen = request.form["id_genero"]
        costo = request.form["costo"]
        VideoClubDAO.insertar_articulo(titulo, id_gen, costo)
        return redirect("/articulos")

    gens = VideoClubDAO.listar_generos()
    arts = VideoClubDAO.listar_articulos_completo()
    return render_template("articulos.html", generos=gens, articulos=arts)


@app.route("/eliminar_articulo/<int:id>")
def eliminar_articulo(id):
    VideoClubDAO.eliminar_articulo(id)
    return redirect("/articulos")


@app.route("/eliminar_genero/<int:id>")
def eliminar_genero(id):
    if "user" not in session:
        return redirect("/login")
    VideoClubDAO.eliminar_genero(id)
    return redirect("/generos")


@app.route("/eliminar_renta/<int:id>")
def eliminar_renta(id):
    if "user" not in session:
        return redirect("/login")
    VideoClubDAO.eliminar_renta(id)
    return redirect("/reportes")


@app.route("/empleados", methods=["GET", "POST"])
def gestion_empleados():
    if request.method == "POST":
        cedula_raw = request.form["cedula"]
        cedula_limpia = cedula_raw.replace("-", "").replace(" ", "")

        if not VideoClubDAO.validar_cedula_dominicana(cedula_limpia):
            flash("La cédula digitada no es válida. Por favor, verifíquela.", "danger")
            return redirect("/empleados")

        nombre = request.form["nombre"]
        VideoClubDAO.insertar_empleado(
            nombre,
            cedula_limpia,
            request.form["tanda"],
            request.form["comision"],
            request.form["fecha"],
        )
        flash("Empleado registrado exitosamente.", "success")
        return redirect("/empleados")

    lista = VideoClubDAO.listar_empleados()
    return render_template("empleados.html", empleados=lista)


@app.route("/clientes", methods=["GET", "POST"])
def gestion_clientes():
    if request.method == "POST":
        cedula = request.form["cedula"].replace("-", "").replace(" ", "")
        if not VideoClubDAO.validar_cedula_dominicana(cedula):
            flash(
                "Error: La cédula digitada no es válida en el sistema dominicano.",
                "danger",
            )
            return redirect("/clientes")

        try:
            limite = float(request.form["limite"])
            if limite < 0:
                flash(
                    "Error: El límite de crédito no puede ser un monto negativo.",
                    "danger",
                )
                return redirect("/clientes")
        except ValueError:
            flash("Error: El límite de crédito debe ser un número válido.", "danger")
            return redirect("/clientes")

        nombre = request.form["nombre"].strip()
        telefono = request.form["telefono"]
        direccion = request.form["direccion"]
        tipo = request.form["tipo"]

        VideoClubDAO.insertar_cliente(nombre, cedula, telefono, direccion, tipo, limite)
        flash(f"Cliente '{nombre}' registrado con éxito.", "success")
        return redirect("/clientes")

    lista = VideoClubDAO.listar_clientes()
    return render_template("clientes.html", clientes=lista)


@app.route("/eliminar_cliente/<int:id>")
def eliminar_cliente(id):
    VideoClubDAO.eliminar_cliente(id)
    return redirect("/clientes")


@app.route("/eliminar_empleado/<int:id>")
def eliminar_empleado(id):
    VideoClubDAO.eliminar_empleado(id)
    return redirect("/empleados")


@app.route("/exportar_pdf")
def exportar_pdf():
    try:
        rentas = VideoClubDAO.obtener_datos_reporte_pdf()
        if not rentas:
            flash("No hay datos para generar el reporte.", "warning")
            return redirect("/reportes")

        pdf = FPDF()
        pdf.add_page()

        pdf.set_fill_color(33, 37, 41)
        pdf.rect(0, 0, 210, 40, "F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 20)
        pdf.cell(190, 15, "SISTEMA VIDEO CLUB APEC", ln=True, align="C")
        pdf.set_font("Arial", "", 10)
        pdf.cell(
            190,
            5,
            f"Reporte Generado el: {time.strftime('%d/%m/%Y %H:%M')}",
            ln=True,
            align="C",
        )
        pdf.ln(20)

        pdf.set_text_color(0, 0, 0)

        mes_actual = ""
        total_general = 0

        for r in rentas:
            fecha_dt = r["fecha_renta"]
            mes_renta = str(fecha_dt)[:7]

            if mes_renta != mes_actual:
                if mes_actual != "":
                    pdf.ln(5)
                pdf.set_font("Arial", "B", 12)
                pdf.set_fill_color(240, 240, 240)
                pdf.cell(190, 10, f" PERIODO: {mes_renta}", 0, 1, "L", True)
                pdf.ln(2)
                pdf.set_font("Arial", "B", 9)
                pdf.set_fill_color(0, 123, 255)
                pdf.set_text_color(255, 255, 255)
                pdf.cell(15, 8, "No.", 1, 0, "C", True)
                pdf.cell(50, 8, "Cliente", 1, 0, "C", True)
                pdf.cell(60, 8, "Pelicula", 1, 0, "C", True)
                pdf.cell(25, 8, "Dias", 1, 0, "C", True)
                pdf.cell(40, 8, "Monto", 1, 1, "C", True)
                mes_actual = mes_renta

            pdf.set_font("Arial", "", 9)
            pdf.set_text_color(0, 0, 0)

            cli = str(r["nombre_cliente"]).encode("latin-1", "ignore").decode("latin-1")
            art = (
                str(r["titulo_pelicula"]).encode("latin-1", "ignore").decode("latin-1")
            )
            monto = float(r["monto_renta"] or 0)
            total_general += monto

            pdf.cell(15, 7, str(r["no_renta"]), 1, 0, "C")
            pdf.cell(50, 7, cli[:25], 1)
            pdf.cell(60, 7, art[:30], 1)
            dias_valor = r.get("cantidad_dias", 0)
            pdf.cell(25, 7, str(dias_valor), 1, 0, "C")
            pdf.cell(40, 7, f"RD$ {monto:,.2f}", 1, 1, "R")

        pdf.ln(10)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(150, 10, "TOTAL DE INGRESOS EN ESTE REPORTE:", 0, 0, "R")
        pdf.set_text_color(0, 123, 255)
        pdf.cell(40, 10, f"RD$ {total_general:,.2f}", 0, 1, "R")

        pdf_output = pdf.output(dest="S").encode("latin-1")
        response = make_response(pdf_output)
        response.headers["Content-Type"] = "application/pdf"
        response.headers["Content-Disposition"] = (
            f"attachment; filename=Reporte_Ventas_{int(time.time())}.pdf"
        )
        return response

    except Exception as e:
        print(f"Error PDF: {e}")
        return f"Error: {e}"


@app.route("/devolver/<int:id>")
def devolver_pelicula(id):
    VideoClubDAO.registrar_devolucion(id)
    flash(f"Renta #{id} marcada como devuelta con éxito.", "success")
    return redirect("/reportes")


@app.route("/limpiar_reportes")
def limpiar_reportes():
    VideoClubDAO.limpiar_historial_devueltos()
    flash("Se ha limpiado el historial de rentas finalizadas.", "info")
    return redirect("/reportes")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
