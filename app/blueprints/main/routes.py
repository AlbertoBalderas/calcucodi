from flask import Blueprint, render_template, flash, redirect, url_for
from app import db
from app.forms import ContactForm
from app.models import ContactMessage

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html', title='Inicio')

@main_bp.route('/quienes-somos')
def about():
    return render_template('about.html', title='Quiénes Somos, Misión y Visión')

@main_bp.route('/arquitectura-esp32')
def hardware():
    return render_template('hardware.html', title='Hardware IoT y Esquemático ESP32')

@main_bp.route('/contacto', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        msg = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        db.session.add(msg)
        db.session.commit()
        flash('Tu mensaje ha sido recibido. Nuestro equipo de ingeniería se pondrá en contacto contigo.', 'success')
        return redirect(url_for('main.contact'))
    return render_template('contact.html', title='Contacto', form=form)
