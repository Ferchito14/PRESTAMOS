from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3
from datetime import datetime

app = Flask(__name__)
DATABASE = 'database.db'

# -------------------- CONEXIÓN A BASE DE DATOS --------------------
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS equipos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                estado TEXT,
                ubicacion TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                cargo TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prestamos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_equipo INTEGER,
                id_usuario INTEGER,
                fecha_prestamo TEXT,
                fecha_devolucion TEXT,
                FOREIGN KEY (id_equipo) REFERENCES equipos(id),
                FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
            )
        ''')
        db.commit()

# -------------------- RUTAS --------------------
@app.route('/')
def index():
    return render_template('index.html')

# ---- EQUIPOS ----
@app.route('/equipos', methods=['GET', 'POST'])
def equipos():
    db = get_db()
    cursor = db.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        estado = request.form['estado']
        ubicacion = request.form['ubicacion']
        cursor.execute("INSERT INTO equipos (nombre, estado, ubicacion) VALUES (?, ?, ?)", (nombre, estado, ubicacion))
        db.commit()
        return redirect(url_for('equipos'))

    cursor.execute("SELECT * FROM equipos")
    equipos = cursor.fetchall()
    return render_template('equipos.html', equipos=equipos)

# ---- USUARIOS ----
@app.route('/usuarios', methods=['GET', 'POST'])
def usuarios():
    db = get_db()
    cursor = db.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        cargo = request.form['cargo']
        cursor.execute("INSERT INTO usuarios (nombre, cargo) VALUES (?, ?)", (nombre, cargo))
        db.commit()
        return redirect(url_for('usuarios'))

    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()
    return render_template('usuarios.html', usuarios=usuarios)

# ---- PRÉSTAMOS ----
@app.route('/prestamos', methods=['GET', 'POST'])
def prestamos():
    db = get_db()
    cursor = db.cursor()

    if request.method == 'POST':
        id_equipo = request.form['id_equipo']
        id_usuario = request.form['id_usuario']
        fecha_prestamo = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("INSERT INTO prestamos (id_equipo, id_usuario, fecha_prestamo, fecha_devolucion) VALUES (?, ?, ?, ?)",
                       (id_equipo, id_usuario, fecha_prestamo, None))
        db.commit()
        return redirect(url_for('prestamos'))

    cursor.execute("SELECT p.id, e.nombre, u.nombre, p.fecha_prestamo, p.fecha_devolucion FROM prestamos p JOIN equipos e ON p.id_equipo=e.id JOIN usuarios u ON p.id_usuario=u.id")
    prestamos = cursor.fetchall()

    cursor.execute("SELECT id, nombre FROM equipos")
    equipos = cursor.fetchall()

    cursor.execute("SELECT id, nombre FROM usuarios")
    usuarios = cursor.fetchall()

    return render_template('prestamos.html', prestamos=prestamos, equipos=equipos, usuarios=usuarios)

# ---- ALERTAS ----
@app.route('/alertas')
def alertas():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT e.nombre, u.nombre, p.fecha_prestamo FROM prestamos p JOIN equipos e ON p.id_equipo=e.id JOIN usuarios u ON p.id_usuario=u.id WHERE p.fecha_devolucion IS NULL")
    alertas = cursor.fetchall()
    return render_template('alertas.html', alertas=alertas)

# ---- REPORTE ----
@app.route('/reporte')
def reporte():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT u.nombre, COUNT(p.id) FROM prestamos p JOIN usuarios u ON p.id_usuario=u.id GROUP BY u.nombre")
    reporte = cursor.fetchall()
    return render_template('reporte.html', reporte=reporte)

# ---- DEVOLVER ----
@app.route('/devolver/<int:id>')
def devolver(id):
    db = get_db()
    cursor = db.cursor()
    fecha_dev = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("UPDATE prestamos SET fecha_devolucion = ? WHERE id = ?", (fecha_dev, id))
    db.commit()
    return redirect(url_for('prestamos'))

# --------------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
