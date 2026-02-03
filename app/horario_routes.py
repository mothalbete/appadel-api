from flask import Blueprint, jsonify
from .models import Horario

horario_bp = Blueprint('horario', __name__)

@horario_bp.get('/')
def list_horarios():
    horarios = Horario.query.all()
    result = []
    for h in horarios:
        result.append({
            'id': h.id,
            'franja': h.franja,
            'turno': h.turno
        })
    return jsonify(result), 200
