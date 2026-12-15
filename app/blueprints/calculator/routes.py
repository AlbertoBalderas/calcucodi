import io
import base64
import uuid
import json
from datetime import datetime, timezone
import qrcode
from flask import Blueprint, render_template, request, jsonify
from flask_login import current_user
from app import db
from app.models import Transaction

calc_bp = Blueprint('calculator', __name__)

@calc_bp.route('/')
def virtual_calc():
    recent_tx = []
    if current_user.is_authenticated:
        recent_tx = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.created_at.desc()).limit(10).all()
    return render_template('index.html', title='Calculadora Virtual CoDi', recent_tx=recent_tx, open_calc=True)

@calc_bp.route('/api/generar-qr', methods=['POST'])
def generate_codi_qr():
    data = request.get_json()
    try:
        amount = round(float(data.get('amount', 0)), 2)
    except (TypeError, ValueError):
        return jsonify({'error': 'Monto inválido'}), 400

    if amount <= 0:
        return jsonify({'error': 'El monto a cobrar debe ser mayor a $0.00 MXN'}), 400

    folio = f"CODI-{uuid.uuid4().hex[:8].upper()}"
    store_name = current_user.store_name if current_user.is_authenticated else "Tiendita Demo CalcuCoDi"
    clabe = current_user.clabe if (current_user.is_authenticated and current_user.clabe) else "012180001234567890"

    # Estructura estándar simulada de mensaje CoDi Banxico (JSON EMVCo simplificado)
    codi_payload = {
        "TYP": "CODI_DINAMICO",
        "VER": "1.0",
        "FOLIO": folio,
        "COMERCIO": store_name,
        "CLABE": clabe,
        "MONTO": f"{amount:.2f}",
        "MONEDA": "MXN",
        "TS": datetime.now(timezone.utc).isoformat()
    }

    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(json.dumps(codi_payload, ensure_ascii=False))
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    qr_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')

    tx = Transaction(
        folio=folio,
        amount=amount,
        concept="Cobro rápido mostrador",
        status="PENDIENTE",
        device_source="VIRTUAL_WEB",
        user_id=current_user.id if current_user.is_authenticated else None
    )
    db.session.add(tx)
    db.session.commit()

    return jsonify({
        'folio': folio,
        'amount': f"{amount:.2f}",
        'store_name': store_name,
        'qr_image': f"data:image/png;base64,{qr_b64}",
        'status': 'PENDIENTE'
    })

@calc_bp.route('/api/confirmar-pago/<folio>', methods=['POST'])
def confirm_payment(folio):
    tx = Transaction.query.filter_by(folio=folio).first()
    if not tx:
        return jsonify({'error': 'Folio no encontrado'}), 404

    tx.status = 'PAGADO'
    tx.confirmed_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify({
        'folio': tx.folio,
        'amount': f"{tx.amount:.2f}",
        'status': tx.status,
        'confirmed_at': tx.confirmed_at.strftime('%H:%M:%S UTC')
    })
