from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from datetime import datetime
from .utils import admin_required
from .models import Reserva, Usuario, Pista, Horario, Extra, Rol, HorarioReserva
from . import db

admin_bp = Blueprint('admin', __name__)

# ============================================================
#  LISTADO DE RESERVAS
# ============================================================

@admin_bp.get('/reservas')
@jwt_required()
@admin_required
def admin_list_reservations():
    reservas = Reserva.query.order_by(Reserva.fecha).all()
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
            'usuario': r.usuario.nombre,
            'dni': r.usuario.dni,
            'pista': r.pista.nombre,
            'pista_id': r.pista_id,
            'fecha': r.fecha.isoformat(),
            'horarios': horarios,
            'precio_total': f'{total:.2f}'
        })

    return jsonify(result), 200


# ============================================================
#  VER UNA RESERVA
# ============================================================

@admin_bp.get('/reservas/<int:reserva_id>')
@jwt_required()
@admin_required
def admin_get_reserva(reserva_id):
    reserva = Reserva.query.get(reserva_id)
    if not reserva:
        return jsonify({'error': 'Reserva no encontrada'}), 404

    horarios = []
    total = 0.0

    for hr in reserva.horarios:
        horarios.append({
            'horario_id': hr.horario_id,
            'franja': hr.horario.franja,
            'turno': hr.horario.turno,
            'precio': str(hr.precio)
        })
        total += float(hr.precio)

    return jsonify({
        'id': reserva.id,
        'usuario': {
            'id': reserva.usuario.id,
            'nombre': reserva.usuario.nombre,
            'dni': reserva.usuario.dni
        },
        'pista_id': reserva.pista_id,
        'pista_nombre': reserva.pista.nombre,
        'fecha': reserva.fecha.isoformat(),
        'horarios': horarios,
        'precio_total': f'{total:.2f}'
    }), 200


# ============================================================
#  EDITAR RESERVA (pista, fecha, horarios)
# ============================================================

@admin_bp.put('/reservas/<int:reserva_id>')
@jwt_required()
@admin_required
def admin_update_reserva(reserva_id):
    reserva = Reserva.query.get(reserva_id)
    if not reserva:
        return jsonify({'error': 'Reserva no encontrada'}), 404

    data = request.get_json() or {}

    pista_id = data.get('pista_id')
    fecha = data.get('fecha')
    horarios_ids = data.get('horarios')

    if pista_id is None or fecha is None or horarios_ids is None:
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    # Validar pista
    pista = Pista.query.get(pista_id)
    if not pista:
        return jsonify({'error': 'Pista no válida'}), 400

    # Validar fecha
    try:
        nueva_fecha = datetime.fromisoformat(fecha).date()
    except ValueError:
        return jsonify({'error': 'Formato de fecha inválido'}), 400

    # Limpiar horarios actuales
    reserva.horarios.clear()

    # Añadir nuevos horarios
    for hid in horarios_ids:
        horario = Horario.query.get(hid)
        if not horario:
            return jsonify({'error': f'Horario {hid} no válido'}), 400

        reserva.horarios.append(
            HorarioReserva(
                horario_id=horario.id,
                precio=horario.precio_base if hasattr(horario, 'precio_base') else 0
            )
        )

    reserva.pista_id = pista_id
    reserva.fecha = nueva_fecha

    db.session.commit()

    return jsonify({'message': 'Reserva actualizada correctamente'}), 200


# ============================================================
#  ELIMINAR RESERVA
# ============================================================

@admin_bp.delete('/reservas/<int:reserva_id>')
@jwt_required()
@admin_required
def admin_cancel_reservation(reserva_id):
    reserva = Reserva.query.get(reserva_id)
    if not reserva:
        return jsonify({'error': 'Reserva no encontrada'}), 404

    db.session.delete(reserva)
    db.session.commit()

    return jsonify({'message': 'Reserva cancelada por administrador'}), 200


# ============================================================
#  CREAR PISTA
# ============================================================

@admin_bp.post('/pistas')
@jwt_required()
@admin_required
def admin_create_court():
    data = request.get_json() or {}
    required = ['nombre', 'cubierta', 'plazas', 'precio_base']

    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    if Pista.query.filter_by(nombre=data['nombre']).first():
        return jsonify({'error': 'Ya existe una pista con ese nombre'}), 400

    pista = Pista(
        nombre=data['nombre'],
        cubierta=bool(data['cubierta']),
        plazas=int(data['plazas']),
        precio_base=data['precio_base']
    )

    db.session.add(pista)
    db.session.commit()

    return jsonify({'message': 'Pista creada', 'id': pista.id}), 201


# ============================================================
#  CREAR HORARIO
# ============================================================

@admin_bp.post('/horarios')
@jwt_required()
@admin_required
def admin_create_horario():
    data = request.get_json() or {}
    required = ['franja', 'turno']

    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    horario = Horario(
        franja=data['franja'],
        turno=data['turno']
    )

    db.session.add(horario)
    db.session.commit()

    return jsonify({'message': 'Horario creado', 'id': horario.id}), 201


# ============================================================
#  CREAR EXTRA
# ============================================================

@admin_bp.post('/extras')
@jwt_required()
@admin_required
def admin_create_extra():
    data = request.get_json() or {}
    required = ['nombre', 'cantidad_extra']

    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    extra = Extra(
        nombre=data['nombre'],
        cantidad_extra=data['cantidad_extra']
    )

    db.session.add(extra)
    db.session.commit()

    return jsonify({'message': 'Extra creado', 'id': extra.id}), 201


# ============================================================
#  CREAR USUARIO ADMIN
# ============================================================

@admin_bp.post('/usuarios/admin')
@jwt_required()
@admin_required
def admin_create_admin_user():
    data = request.get_json() or {}
    required = ['nombre', 'dni', 'password']

    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    if Usuario.query.filter_by(dni=data['dni']).first():
        return jsonify({'error': 'Ya existe un usuario con ese DNI'}), 400

    rol_admin = Rol.query.filter_by(nombre='admin').first()
    if not rol_admin:
        rol_admin = Rol(nombre='admin')
        db.session.add(rol_admin)
        db.session.commit()

    user = Usuario(
        nombre=data['nombre'],
        dni=data['dni'],
        foto=data.get('foto'),
        rol_id=rol_admin.id
    )

    user.set_password(data['password'])

    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'Usuario admin creado', 'id': user.id}), 201
