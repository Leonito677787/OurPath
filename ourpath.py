from flask import Flask, render_template, request, redirect, flash, url_for, flash
from flask_mysqldb import MySQL
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import config
from werkzeug.security import generate_password_hash
from models.entities.User import User
from models.ModelUser import ModelUser
from flask_mail import Mail, Message
from jinja2 import ChoiceLoader, FileSystemLoader
import os
import uuid


ourpathApp = Flask(__name__)
ourpathApp.config.from_object(config['development'])
db         = MySQL(ourpathApp)
mail       = Mail(ourpathApp)
adminUsuarios = LoginManager(ourpathApp)

@adminUsuarios.user_loader
def agregarUsuario(id):
    return ModelUser.get_by_id(db, id)

@ourpathApp.route('/')
def home():
    return render_template('home.html')

@ourpathApp.route('/signup', methods=['GET','POST'])
def signup():
     if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave   = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        regUsuario = db.connection.cursor()
        regUsuario.execute("INSERT INTO usuario (nombre,correo,clave) VALUES (%s, %s, %s)", (nombre,correo,claveCifrada))
        db.connection.commit()
        regUsuario.close()
        try:
            enviar_bienvenida(nombre, correo)
        except Exception as e:
            print(f"No se pudo enviar el correo: {e}")
        flash('Registro registrado satisfactoriamente ;)')
        return redirect(url_for('home'))
     else:
        return render_template('home.html')


@ourpathApp.route('/signin', methods=['GET','POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0,None,request.form['correo'],request.form['clave'], None)
        usuarioAutenticado = ModelUser.signin(db,usuario)
        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)
                if usuarioAutenticado.perfil == 'A':
                    return redirect (url_for('home_admin'))
                else:
                    return redirect (url_for('home_user'))
            else:
                flash('Contraseña Incorrecta')
                return redirect(url_for('home'))
        else:
            flash('Usuario inexistente')
            return redirect(url_for('home'))
    else:
        return render_template('home.html')

@ourpathApp.route('/signout', methods=['GET','POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))

@ourpathApp.route('/home_admin', methods=['GET','POST'])
def home_admin():
    selArticulo = db.connection.cursor()
    selArticulo.execute("SELECT * FROM articulo")
    a = selArticulo.fetchall()
    selArticulo.close()
    return render_template('home_admin.html', Articulos=a)

@ourpathApp.route('/home_user', methods=['GET','POST'])
def home_user():
    selArticulo = db.connection.cursor()
    selArticulo.execute("SELECT * FROM articulo")
    a = selArticulo.fetchall()
    selArticulo.close()
    return render_template('home_user.html', Articulos=a)

@ourpathApp.route('/sUsuario', methods=['GET','POST'])
@login_required
def sUsuario():
    if current_user.perfil == 'A':
        selUsuario = db.connection.cursor()
        selUsuario.execute("SELECT * FROM usuario")
        u = selUsuario.fetchall()
        selUsuario.close()
        return render_template('users.html', usuarios = u)
    else:
        return redirect(url_for('home'))

@ourpathApp.route('/uUsuario/<int:id>', methods=['GET','POST'])
@login_required
def uUsuario(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        correo = request.form['correo']
        perfil = request.form['perfil']
        actUsuario = db.connection.cursor()
        actUsuario.execute("UPDATE usuario SET nombre=%s, correo=%s, perfil=%s Where id=%s", (nombre, correo, perfil, id))
        db.connection.commit()
        actUsuario.close()
        flash('Registro actualizado correctamente')
        return redirect(url_for('sUsuario'))
    else:
        return render_template('home.html')

@ourpathApp.route('/iUsuario', methods=['GET','POST'])
@login_required
def iUsuario():
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        correo = request.form['correo']
        perfil = request.form['perfil']
        clave = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        regUsuario = db.connection.cursor()
        regUsuario.execute("INSERT INTO usuario (nombre,correo,perfil,clave) VALUES (%s, %s, %s, %s)", (nombre,correo,perfil,claveCifrada))
        db.connection.commit()
        flash('Registro registrado satisfactoriamente ;)')
        regUsuario.close()
        return redirect(url_for('sUsuario'))
    else:
        return render_template('home.html')


@ourpathApp.route('/sArticulo', methods=['GET', 'POST'])
@login_required
def sArticulo():
    if current_user.perfil == 'A':
        selectArticulo = db.connection.cursor()
        selectArticulo.execute("SELECT * FROM articulo")
        a = selectArticulo.fetchall()
        selectArticulo.close()
        return render_template('articulo.html', Articulos=a)
    else:
        return redirect(url_for('home_user'))


def guardar_imagen(archivo):
    if not archivo or archivo.filename == '':
        return None
    extension = os.path.splitext(archivo.filename)[1].lower()
    if extension not in ('.jpg', '.jpeg', '.png', '.webp', '.gif'):
        return None
    nombreArchivo = uuid.uuid4().hex[:10] + extension
    archivo.save(os.path.join(ourpathApp.root_path, 'static', 'img', nombreArchivo))
    return nombreArchivo


@ourpathApp.route('/iArticulo', methods=['GET','POST'])
@login_required
def iArticulo():
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre      = request.form['nombre']
        descripcion = request.form['descripcion']
        precio      = request.form['precio']
        stock       = request.form['stock']
        categoria   = request.form['categoria']
        imagen      = guardar_imagen(request.files.get('imagen')) or ''
        regArticulo = db.connection.cursor()
        regArticulo.execute("INSERT INTO articulo (nombre, descripcion, precio, stock, categoria, imagen) VALUES (%s, %s, %s, %s, %s, %s)", (nombre, descripcion, precio, stock, categoria, imagen))
        db.connection.commit()
        regArticulo.close()
        flash('Artículo agregado correctamente')
    return redirect(url_for('sArticulo'))


@ourpathApp.route('/uArticulo/<int:id>', methods=['GET','POST'])
@login_required
def uArticulo(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre      = request.form['nombre']
        descripcion = request.form['descripcion']
        precio      = request.form['precio']
        stock       = request.form['stock']
        categoria   = request.form['categoria']
        imagen      = guardar_imagen(request.files.get('imagen'))
        actArticulo = db.connection.cursor()
        if imagen:
            actArticulo.execute("UPDATE articulo SET nombre=%s, descripcion=%s, precio=%s, stock=%s, categoria=%s, imagen=%s WHERE id_articulo=%s", (nombre, descripcion, precio, stock, categoria, imagen, id))
        else:
            actArticulo.execute("UPDATE articulo SET nombre=%s, descripcion=%s, precio=%s, stock=%s, categoria=%s WHERE id_articulo=%s", (nombre, descripcion, precio, stock, categoria, id))
        db.connection.commit()
        actArticulo.close()
        flash('Artículo actualizado correctamente')
    return redirect(url_for('sArticulo'))


@ourpathApp.route('/dArticulo/<int:id>', methods=['GET','POST'])
@login_required
def dArticulo(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        delArticulo = db.connection.cursor()
        delArticulo.execute("DELETE FROM articulo WHERE id_articulo=%s", (id,))
        db.connection.commit()
        delArticulo.close()
        flash('Artículo eliminado correctamente')
    return redirect(url_for('sArticulo'))



@ourpathApp.route('/dUsuario/<int:id>', methods=['GET','POST'])
@login_required
def dUsuario(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        delUsuario = db.connection.cursor()
        delUsuario.execute("DELETE FROM usuario WHERE id=%s", (id,))
        db.connection.commit()
        delUsuario.close()
        flash('Registro eliminado correctamente')
        return redirect(url_for('sUsuario'))
    else:
        return render_template('home.html')

def enviar_bienvenida(nombre, correo):
    if not ourpathApp.config.get('MAIL_USERNAME') or not ourpathApp.config.get('MAIL_PASSWORD'):
        return
    msg = Message('¡Bienvenido a OurPath!', recipients=[correo])
    msg.body = f"Hola {nombre}, gracias por registrarte en OurPath."
    msg.html = f"""
        <h2>¡Hola {nombre}!</h2>
        <p>Gracias por registrarte en <b>Ourpath</b>.</p>
        <p>Comunidad, tecnología y estilo, todo en una sola aplicacion.</p>
    """
    mail.send(msg)


if __name__== '__main__':
    ourpathApp.run(port=8787)
