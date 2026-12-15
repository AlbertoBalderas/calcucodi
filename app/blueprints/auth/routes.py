from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, current_user, logout_user, login_required
from flask_mail import Message
from app import db, mail
from app.models import User
from app.forms import RegistrationForm, LoginForm, RequestResetForm, ResetPasswordForm

auth_bp = Blueprint('auth', __name__)

def send_reset_email(user):
    token = user.get_reset_token()
    reset_url = url_for('auth.reset_token', token=token, _external=True)
    msg = Message('Recuperación de contraseña - CalcuCoDi',
                  sender='noreply@calcucodi.mx',
                  recipients=[user.email])
    msg.body = f'''Para restablecer tu contraseña en CalcuCoDi, visita el siguiente enlace (válido por 30 minutos):
{reset_url}

Si no solicitaste este cambio, ignora este correo.
'''
    try:
        mail.send(msg)
        return True
    except Exception:
        # En entorno local sin SMTP configurado, mostramos el enlace en consola y flash para pruebas
        print(f"[DEBUG RESET URL]: {reset_url}")
        flash(f'Modo desarrollo (SMTP no configurado): Usa este enlace directo para restablecer: {reset_url}', 'info')
        return False

@auth_bp.route('/registro', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('calculator.virtual_calc'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            store_name=form.store_name.data,
            email=form.email.data,
            clabe=form.clabe.data if form.clabe.data else '000000000000000000'
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('¡Cuenta creada exitosamente! Ya puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html', title='Registro de Comercio', form=form)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('calculator.virtual_calc'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            flash(f'Bienvenido de nuevo, {user.store_name}.', 'success')
            return redirect(next_page) if next_page else redirect(url_for('calculator.virtual_calc'))
        else:
            flash('Correo o contraseña incorrectos.', 'danger')
    return render_template('auth/login.html', title='Iniciar Sesión', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/recuperar', methods=['GET', 'POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('calculator.virtual_calc'))
    form = RequestResetForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if send_reset_email(user):
            flash('Se ha enviado un correo con instrucciones para restablecer tu contraseña.', 'info')
        return redirect(url_for('auth.login'))
    return render_template('auth/reset_request.html', title='Recuperar Contraseña', form=form)

@auth_bp.route('/recuperar/<token>', methods=['GET', 'POST'])
def reset_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('calculator.virtual_calc'))
    user = User.verify_reset_token(token)
    if user is None:
        flash('El enlace es inválido o ha expirado.', 'warning')
        return redirect(url_for('auth.reset_request'))
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash('Tu contraseña ha sido actualizada. Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/reset_token.html', title='Nueva Contraseña', form=form)
