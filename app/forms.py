from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional, Regexp
from app.models import User

class RegistrationForm(FlaskForm):
    username = StringField('Nombre de usuario', validators=[DataRequired(), Length(min=3, max=64)])
    store_name = StringField('Nombre de tu tiendita o comercio', validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField('Correo electrónico', validators=[DataRequired(), Email()])
    clabe = StringField('CLABE Interbancaria (18 dígitos - Opcional para demo)', validators=[
        Optional(),
        Regexp(r'^\d{18}$', message='La CLABE debe contener exactamente 18 dígitos numéricos.')
    ])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmar contraseña', validators=[DataRequired(), EqualTo('password', message='Las contraseñas deben coincidir.')])
    submit = SubmitField('Crear cuenta en CalcuCoDi')

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError('Este nombre de usuario ya está en uso.')

    def validate_email(self, email):
        if User.query.filter_by(email=email.data).first():
            raise ValidationError('Este correo ya se encuentra registrado.')

class LoginForm(FlaskForm):
    email = StringField('Correo electrónico', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember = BooleanField('Mantener sesión iniciada')
    submit = SubmitField('Iniciar Sesión')

class RequestResetForm(FlaskForm):
    email = StringField('Correo electrónico registrado', validators=[DataRequired(), Email()])
    submit = SubmitField('Solicitar enlace de recuperación')

    def validate_email(self, email):
        if User.query.filter_by(email=email.data).first() is None:
            raise ValidationError('No existe una cuenta asociada a ese correo.')

class ResetPasswordForm(FlaskForm):
    password = PasswordField('Nueva contraseña', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmar nueva contraseña', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Restablecer contraseña')

class ContactForm(FlaskForm):
    name = StringField('Nombre completo', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Correo electrónico', validators=[DataRequired(), Email()])
    subject = StringField('Asunto (ej. Solicitud de prototipo físico, soporte)', validators=[DataRequired(), Length(min=4, max=150)])
    message = TextAreaField('Mensaje', validators=[DataRequired(), Length(min=10, max=2000)])
    submit = SubmitField('Enviar mensaje')
