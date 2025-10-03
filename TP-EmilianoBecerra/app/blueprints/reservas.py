from flask import Blueprint, request, jsonify
from ..extensions import db, redis_client
from ..models import Habitacion, Reserva
from ..auth import token_required
from datetime import datetime, timedelta

bluesprint = Blueprint('bluesprint_reservas', _name_)

@bluesprint.route('', methods=['POST'])
@token_required(roles=['Cliente'])
def reservar():
    data = request.get_json() or {}
    numero = data.get('numero_habitacion') or data.get('numero') or data.get('habitacion_numero')
    inicio = data.get('fecha_inicio')
    fin = data.get('fecha_fin')
    cliente = data.get('cliente', request.user.get('usuario'))
    if not (numero and inicio and fin):
        return jsonify({"mensaje":"numero_habitacion, fecha_inicio y fecha_fin obligatorios"}), 400
    try:
        f_inicio = datetime.strptime(inicio, "%Y-%m-%d").date()
        f_fin = datetime.strptime(fin, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"mensaje":"Formato de fecha invalido, use YYYY-MM-DD"}), 400
    if f_fin < f_inicio:
        return jsonify({"mensaje":"fecha_fin debe ser >= fecha_inicio"}), 400
    hab = Habitacion.query.filter_by(_numero=numero, _activa=True).first()
    if not hab:
        return jsonify({"mensaje":"Habitación no existe o no está activa"}), 404

    day = f_inicio
    while day <= f_fin:
        exists = Reserva.query.filter_by(_habitacion_id=hab.id, _fecha=day).first()
        if exists:
            return jsonify({"mensaje":f"Hab {numero} no disponible en {day.isoformat()}"}), 409
        day = day + timedelta(days=1)

    day = f_inicio
    created = 0
    while day <= f_fin:
        r = Reserva(_habitacion_id=hab.id, _fecha=day, _cliente=cliente)
        db.session.add(r)
        created += 1
        day = day + timedelta(days=1)
    db.session.commit()
    redis_client.client.delete(f"availability:room:{numero}")
    return jsonify({"mensaje":"Reserva creada", "dias_reservados": created}), 201

@bluesprint.route('/todas', methods=['GET'])
@token_required(roles=['Empleado'])
def todas_las_reservas():
    reservas = Reserva.query.all()
    out = [{"id": r.id, "habitacion_numero": r.habitacion._numero, "fecha": r._fecha.isoformat(), "cliente": r._cliente} for r in reservas]
    return jsonify(out), 200