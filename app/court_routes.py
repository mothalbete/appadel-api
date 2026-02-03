from flask import Blueprint, jsonify
from .models import Pista

court_bp = Blueprint('court', __name__)

@court_bp.get('/')
def list_courts():
    pistas = Pista.query.all()
    result = []
    for p in pistas:
        result.append({
            'id': p.id,
            'nombre': p.nombre,
            'cubierta': p.cubierta,
            'plazas': p.plazas,
            'precio_base': str(p.precio_base)
        })
    return jsonify(result), 200
