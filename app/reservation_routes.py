from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from . import db
from .models import Reserva, HorarioReserva, Horario, Pista, Extra

reservation_bp = Blueprint('reservation', __name__)

# ============================================================
# OPCIONES (CORS) — unificado y correcto
# ============================================================

@reservation_bp.route('', methods=['OPTIONS'])
def options_reservas():
    response = make_response()
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, DELETE, OPTIONS"
    return response, 200

@reservation_bp.route('/calcular-precio', methods=['OPTIONS'])
def options_calcular_precio():
    response = make_response()
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return response, 200

@reservation_bp.route('/disponibilidad', methods=['OPTIONS'])
def options_disponibilidad():
    response = make_response()
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    return response, 200

# ============================================================
# FUNCIÓN DE PRECIO
# ============================================================

def calcular_precio_franja(pista, horario, fecha):
    precio = float(pista.precio_base)
    turno = horario.turno.lower().strip()

    extra = Extra.query.filter(
        Extra.nombre.ilike(f"%{turno}%")
    ).first()

    if extra:
        precio += float(extra.cantidad_extra)

    return precio

# ============================================================
# DISPONIBILIDAD
# ============================================================

@reservation_bp.get('/disponibilidad')
@jwt_required()
def disponibilidad():
    pista_id = request.args.get('pista_id', type=int)
    fecha_str = request.args.get('fecha')

    if not pista_id or not fecha_str:
        return jsonify({'error': 'Faltan parámetros pista_id y fecha'}), 400

    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Formato de fecha inválido'}), 400

    ocupados = (
        db.session.query(HorarioReserva.horario_id)
        .join(Reserva)
        .filter(
            Reserva.pista_id == pista_id,
            Reserva.fecha == fecha
        )
        .all()
    )

    ocupados_ids = [h[0] for h in ocupados]

    return jsonify({'ocupados': ocupados_ids}), 200

# ============================================================
# CALCULAR PRECIO
# ============================================================

@reservation_bp.post('/calcular-precio')
@jwt_required()
def calcular_precio_reserva():
    data = request.get_json() or {}
    required = ['pista_id', 'fecha', 'horarios']
    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    pista_id = data['pista_id']
    fecha_str = data['fecha']
    horarios_ids = data.get('horarios', [])

    if not isinstance(horarios_ids, list) or not horarios_ids:
        return jsonify({'error': 'Debe indicar al menos un horario'}), 400

    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Formato de fecha inválido'}), 400

    pista = Pista.query.get(pista_id)
    if not pista:
        return jsonify({'error': 'Pista no encontrada'}), 404

    total = 0.0
    detalle = []

    for hid in horarios_ids:
        horario = Horario.query.get(hid)
        if not horario:
            return jsonify({'error': f'Horario {hid} no existe'}), 400

        precio = calcular_precio_franja(pista, horario, fecha)
        total += float(precio)

        detalle.append({
            'horario_id': hid,
            'franja': horario.franja,
            'turno': horario.turno,
            'precio': f'{precio:.2f}'
        })

    return jsonify({
        'precio_total': f'{total:.2f}',
        'detalle': detalle
    }), 200

# ============================================================
# CREAR RESERVA
# ============================================================

@reservation_bp.post('')
@jwt_required()
def create_reservation():
    data = request.get_json() or {}
    required = ['pista_id', 'fecha', 'horarios']
    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    user_id = int(get_jwt_identity())
    pista_id = data['pista_id']
    fecha = datetime.strptime(data['fecha'], '%Y-%m-%d').date()
    horarios_ids = data.get('horarios', [])

    if not isinstance(horarios_ids, list) or not horarios_ids:
        return jsonify({'error': 'Debe indicar al menos un horario'}), 400

    pista = Pista.query.get(pista_id)
    if not pista:
        return jsonify({'error': 'Pista no encontrada'}), 404

    solapada = (
        db.session.query(HorarioReserva)
        .join(Reserva)
        .filter(
            Reserva.pista_id == pista_id,
            Reserva.fecha == fecha,
            HorarioReserva.horario_id.in_(horarios_ids)
        )
        .first()
    )

    if solapada:
        return jsonify({'error': 'Alguna de las franjas seleccionadas ya está reservada'}), 409

    reserva = Reserva(
        usuario_id=user_id,
        pista_id=pista_id,
        fecha=fecha
    )
    db.session.add(reserva)
    db.session.flush()

    for hid in horarios_ids:
        horario = Horario.query.get(hid)
        if not horario:
            db.session.rollback()
            return jsonify({'error': f'Horario {hid} no existe'}), 400

        precio = calcular_precio_franja(pista, horario, fecha)
        hr = HorarioReserva(
            reserva_id=reserva.id,
            horario_id=hid,
            precio=precio
        )
        db.session.add(hr)

    db.session.commit()

    return jsonify({
        'message': 'Reserva creada',
        'reserva_id': reserva.id
    }), 201

# ============================================================
# LISTAR MIS RESERVAS
# ============================================================

@reservation_bp.get('')
@jwt_required()
def list_my_reservations():
    user_id = int(get_jwt_identity())
    reservas = Reserva.query.filter_by(usuario_id=user_id).order_by(Reserva.fecha).all()
    result = []

    for r in reservas:
        horarios = []
        total = 0.0

        for hr in r.horarios:
            horarios.append({
                'horario_id': hr.horario_id,
                'franja': hr.horario.franja,
                'turno': hr.horario.turno,
                'precio': str(hr.precio)
            })
            total += float(hr.precio)

        result.append({
            'id': r.id,
            'pista_id': r.pista_id,
            'pista_nombre': r.pista.nombre,
            'fecha': r.fecha.isoformat(),
            'horarios': horarios,
            'precio_total': f'{total:.2f}'
        })

    return jsonify(result), 200

# ============================================================
# CANCELAR RESERVA
# ============================================================

@reservation_bp.delete('/<int:reserva_id>')
@jwt_required()
def cancel_reservation(reserva_id):
    user_id = int(get_jwt_identity())
    reserva = Reserva.query.filter_by(id=reserva_id, usuario_id=user_id).first()

    if not reserva:
        return jsonify({'error': 'Reserva no encontrada o no pertenece al usuario'}), 404

    db.session.delete(reserva)
    db.session.commit()

    return jsonify({'message': 'Reserva cancelada'}), 200
