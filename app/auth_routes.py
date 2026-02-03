from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from . import db
from .models import Usuario, Rol

auth_bp = Blueprint('auth', __name__)

@auth_bp.post('/register')
def register():
    data = request.get_json() or {}
    required = ['nombre', 'dni', 'password']
    if not all(k in data for k in required):
        return jsonify({'error': 'Faltan campos obligatorios'}), 400

    if Usuario.query.filter_by(dni=data['dni']).first():
        return jsonify({'error': 'Ya existe un usuario con ese DNI'}), 400

    rol_user = Rol.query.filter_by(nombre='user').first()
    if not rol_user:
        rol_user = Rol(nombre='user')
        db.session.add(rol_user)
        db.session.commit()

    user = Usuario(
        nombre=data['nombre'],
        dni=data['dni'],
        foto=data.get('foto'),
        rol_id=rol_user.id
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'Usuario registrado correctamente'}), 201


@auth_bp.post('/login')
def login():
    data = request.get_json() or {}
    dni = data.get('dni')
    password = data.get('password')

    if not dni or not password:
        return jsonify({'error': 'DNI y password son obligatorios'}), 400

    user = Usuario.query.filter_by(dni=dni).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Credenciales inválidas'}), 401

    access_token = create_access_token(identity=str(user.id))
    return jsonify({'access_token': access_token}), 200


@auth_bp.get('/me')
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = Usuario.query.get(user_id)

    return jsonify({
        "id": user.id,
        "nombre": user.nombre,
        "dni": user.dni,
        "foto": user.foto,
        "role": user.rol.nombre
    })
