from flask import Flask, redirect, render_template, request, session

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
        total = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(monto_dia * cantidad_dias) FROM rentas")
        suma = cursor.fetchone()[0]
        ganancia = float(suma) if suma else 0.0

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
        nombre = request.form["nombre"]
        cedula_raw = request.form["cedula"]
        cedula_limpia = cedula_raw.replace("-", "").replace(" ", "")

        if len(cedula_limpia) != 11 or not cedula_limpia.isdigit():
            return "Error: La cedula debe tener exactamente 11 numeros (sin letras ni guiones)."

        tanda = request.form["tanda"]
        comision = request.form["comision"]
        fecha = request.form["fecha"]

        VideoClubDAO.insertar_empleado(nombre, cedula_limpia, tanda, comision, fecha)
        return redirect("/empleados")

    lista = VideoClubDAO.listar_empleados()
    return render_template("empleados.html", empleados=lista)


@app.route("/eliminar_empleado/<int:id>")
def eliminar_empleado(id):
    VideoClubDAO.eliminar_empleado(id)
    return redirect("/empleados")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
