from flask import Blueprint, jsonify
from .models import Extra

extras_bp = Blueprint('extras', __name__)

@extras_bp.get('/')
def list_extras():
    extras = Extra.query.all()
    result = []
    for e in extras:
        result.append({
            'id': e.id,
            'nombre': e.nombre,
            'cantidad_extra': str(e.cantidad_extra)
        })
    return jsonify(result), 200
