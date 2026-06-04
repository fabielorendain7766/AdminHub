import pymysql
pymysql.install_as_MySQLdb()
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.security import generate_password_hash
from flask_mysqldb import MySQL
from config import config
from flask_login import login_user, LoginManager, logout_user, current_user, login_required
from functools import wraps
from models.entities.User import User
from models.ModelUser import ModelUser

AdminHubApp = Flask(__name__)
AdminHubApp.config.from_object(config['development'])

db = MySQL(AdminHubApp)

login_manager = LoginManager(AdminHubApp)
login_manager.login_view = 'signin'

# ===== USER LOADER =====
@login_manager.user_loader
def cargadorUsuarios(id):
    return ModelUser.get_by_id(db, id)

# ===== DECORADOR ADMIN =====
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.perfil != 'A':
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# ===== HOME =====
@AdminHubApp.route('/')
def home():
    return render_template('home.html')

# ===== USUARIO NORMAL =====
@AdminHubApp.route('/usuario')
@login_required
def usuario():

    cursor = db.connection.cursor()

    # ===== REPORTES =====
    cursor.execute("""
        SELECT r.id, r.departamento, r.id_maquina, r.contenido
        FROM reporte r
        WHERE r.id_usuario = %s
    """, (current_user.id,))

    reportes = cursor.fetchall()

    # ===== MENSAJES =====
    cursor.execute("""
        SELECT contenido, fecha
        FROM mensaje
        WHERE id_usuario = %s
        ORDER BY fecha DESC
    """, (current_user.id,))

    mensajes = cursor.fetchall()

    cursor.close()

    return render_template(
        'usuario.html',
        reportes=reportes,
        mensajes=mensajes
    )


# ===== USUARIOS (ADMIN) ===== ñom ñom
@AdminHubApp.route('/usuarios')
@login_required
@admin_required
def usuarios():
    cursor = db.connection.cursor()
    cursor.execute("SELECT id, nombre, correo, perfil FROM usuario")
    data = cursor.fetchall()
    cursor.close()

    return render_template('usuarios.html', usuarios=data)


# ===== REPORTES (ADMIN) =====
@AdminHubApp.route('/reportes')
@login_required
@admin_required
def reportes():
    cursor = db.connection.cursor()
    cursor.execute("""
        SELECT r.id, r.departamento, r.id_maquina, r.contenido,
               r.id_usuario, u.nombre
        FROM reporte r
        LEFT JOIN usuario u ON r.id_usuario = u.id
    """)
    data = cursor.fetchall()
    cursor.close()

    
    cursor2 = db.connection.cursor()
    cursor2.execute("SELECT id, nombre FROM usuario")
    usuarios = cursor2.fetchall()
    cursor2.close()

    return render_template('reportes.html', reportes=data, usuarios=usuarios)


@AdminHubApp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave = request.form['clave']

        cursor = db.connection.cursor()
        claveCifrada = generate_password_hash(clave)

        perfil = 'U'  

        cursor.execute(
            "INSERT INTO usuario (nombre, correo, clave, perfil) VALUES (%s, %s, %s, %s)",
            (nombre, correo, claveCifrada, perfil)
        )

        db.connection.commit()
        cursor.close()

        if current_user.is_authenticated and current_user.perfil == 'A':
            return redirect(url_for('usuarios'))  
        else:
            return redirect(url_for('signin'))

    return render_template('signup.html')

# ===== SIGNIN =====
@AdminHubApp.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0, None, request.form['correo'], request.form['clave'], None)
        usuarioAutenticado = ModelUser.signin(db, usuario)

        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)

                if usuarioAutenticado.perfil == 'A':
                    return redirect(url_for('usuarios'))
                else:
                    return redirect(url_for('usuario'))

            else:
                return 'Contraseña incorrecta'
        else:
            return 'Usuario inexistente'

    return render_template('signin.html')

# ===== LOGOUT =====
@AdminHubApp.route('/signout')
@login_required
def signout():
    logout_user()
    return redirect(url_for('home'))

# ===== ELIMINAR USUARIO =====
@AdminHubApp.route('/eliminar_usuario/<int:id>', methods=['POST'])
@login_required
@admin_required
def eliminar_usuario(id):
    cursor = db.connection.cursor()
    cursor.execute("DELETE FROM usuario WHERE id=%s", (id,))
    db.connection.commit()
    cursor.close()

    return redirect(url_for('usuarios'))

# ===== CREAR REPORTE =====
@AdminHubApp.route('/crear_reporte', methods=['GET', 'POST'])
@login_required
@admin_required
def crear_reporte():
    if request.method == 'POST':
        departamento = request.form['departamento']
        id_maquina   = request.form['id_maquina']
        contenido    = request.form['contenido']
        id_usuario   = request.form.get('id_usuario') or None   # ← nuevo

        cursor = db.connection.cursor()
        cursor.execute(
            "INSERT INTO reporte (departamento, id_maquina, contenido, id_usuario) VALUES (%s, %s, %s, %s)",
            (departamento, id_maquina, contenido, id_usuario)
        )
        db.connection.commit()
        cursor.close()
        return redirect(url_for('reportes'))

    # GET → mandar lista de usuarios al formulario
    cursor = db.connection.cursor()
    cursor.execute("SELECT id, nombre FROM usuario")
    usuarios = cursor.fetchall()
    cursor.close()
    return render_template('crear_reporte.html', usuarios=usuarios)

# ===== ELIMINAR REPORTE =====
@AdminHubApp.route('/eliminar_reporte/<int:id>', methods=['POST'])
@login_required
@admin_required
def eliminar_reporte(id):
    cursor = db.connection.cursor()
    cursor.execute("DELETE FROM reporte WHERE id=%s", (id,))
    db.connection.commit()
    cursor.close()

    return redirect(url_for('reportes'))

AdminHubApp.config['SESSION_PERMANENT'] = False
AdminHubApp.config['REMEMBER_COOKIE_DURATION'] = 0


# ===== ACTUALIZAR REPORTE =====
@AdminHubApp.route('/reasignar_reporte/<int:id>', methods=['POST'])
@login_required
@admin_required
def reasignar_reporte(id):
    id_usuario = request.form.get('id_usuario') or None
    cursor = db.connection.cursor()
    cursor.execute(
        "UPDATE reporte SET id_usuario=%s WHERE id=%s",
        (id_usuario, id)
    )
    db.connection.commit()
    cursor.close()
    return redirect(url_for('reportes'))


# ===== EDITAR REPORTE =====
@AdminHubApp.route('/editar_reporte/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def editar_reporte(id):
    cursor = db.connection.cursor()

    if request.method == 'POST':
        departamento = request.form['departamento']
        id_maquina   = request.form['id_maquina']
        contenido    = request.form['contenido']
        id_usuario   = request.form.get('id_usuario') or None

        cursor.execute(
            "UPDATE reporte SET departamento=%s, id_maquina=%s, contenido=%s, id_usuario=%s WHERE id=%s",
            (departamento, id_maquina, contenido, id_usuario, id)
        )
        db.connection.commit()
        cursor.close()
        return redirect(url_for('reportes'))

    # GET — cargar datos del reporte
    cursor.execute("""
        SELECT r.id, r.departamento, r.id_maquina, r.contenido, r.id_usuario, u.nombre
        FROM reporte r
        LEFT JOIN usuario u ON r.id_usuario = u.id
        WHERE r.id = %s
    """, (id,))
    reporte = cursor.fetchone()
    cursor.close()

    cursor2 = db.connection.cursor()
    cursor2.execute("SELECT id, nombre FROM usuario")
    usuarios = cursor2.fetchall()
    cursor2.close()

    return render_template('editar_reporte.html', reporte=reporte, usuarios=usuarios)


# ===== MENSAJES =====
@AdminHubApp.route('/mensajes', methods=['GET', 'POST'])
@login_required
@admin_required
def mensajes():

    cursor = db.connection.cursor()

    # ===== ENVIAR MENSAJE =====
    if request.method == 'POST':

        id_usuario = request.form['id_usuario']
        contenido  = request.form['contenido']

        cursor.execute(
            "INSERT INTO mensaje (id_usuario, contenido) VALUES (%s, %s)",
            (id_usuario, contenido)
        )

        db.connection.commit()

    # ===== USUARIOS =====
    cursor.execute("SELECT id, nombre FROM usuario")
    usuarios = cursor.fetchall()

    # ===== MENSAJES ENVIADOS =====
    cursor.execute("""
        SELECT m.id,
               u.nombre,
               m.contenido,
               m.fecha
        FROM mensaje m
        INNER JOIN usuario u
            ON m.id_usuario = u.id
        ORDER BY m.fecha DESC
    """)

    mensajes = cursor.fetchall()

    cursor.close()

    return render_template(
        'mensajes.html',
        usuarios=usuarios,
        mensajes=mensajes
    )

# ===== RUN =====
if __name__ == '__main__':
    AdminHubApp.run(port=5000)


