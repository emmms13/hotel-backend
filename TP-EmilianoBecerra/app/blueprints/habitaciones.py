from flask import Blueprint, request, jsonify
from ..extensions import db, redis_client
from ..models import Habitacion, Reserva
from ..schemas import HabitacionDAO, HabitacionResponseDAO
from ..auth import token_required
from datetime import datetime

bluesprint = Blueprint('bluesprint_rooms', _name_)

@bluesprint.route('', methods=['POST'])
@token_required(roles=['Empleado'])
def crear_habitacion():
    data = request.get_json() or {}
    schema = HabitacionDAO()
    errors = schema.validate(data)
    if errors:
        return jsonify(errors), 400
    numero = data['numero']
    precio = data['precio']
    if Habitacion.query.filter_by(_numero=numero).first():
        return jsonify({"mensaje":"Numero de habitación ya existe"}), 400
    h = Habitacion(_numero=numero, _precio=precio, _activa=True)
    db.session.add(h)
    db.session.commit()
    return jsonify({"mensaje":"Habitación creada"}), 201

@bluesprint.route('/<int:numero>', methods=['GET'])
@token_required(roles=['Empleado'])
def get_habitacion(numero):
    h = Habitacion.query.filter_by(_numero=numero).first_or_404()
    reservas = Reserva.query.filter_by(_habitacion_id=h.id).all()
    reservas_list = [{"fecha": r._fecha.isoformat(), "cliente": r._cliente} for r in reservas]
    schema = HabitacionResponseDAO()
    return jsonify(schema.dump({"numero": h._numero, "precio": h._precio, "activa": h._activa, "reservas": reservas_list}))

@bluesprint.route('/<int:numero>', methods=['PUT'])
@token_required(roles=['Empleado'])
def editar_precio(numero):
    data = request.get_json() or {}
    precio = data.get('precio')
    if precio is None:
        return jsonify({"mensaje":"precio requerido"}), 400
    h = Habitacion.query.filter_by(_numero=numero).first_or_404()
    h._precio = precio
    db.session.commit()
    redis_client.client.delete(f"availability:room:{h._numero}")
    return jsonify({"mensaje":"Precio actualizado"}), 200

@bluesprint.route('/<int:numero>', methods=['DELETE'])
@token_required(roles=['Empleado'])
def desactivar_habitacion(numero):
    h = Habitacion.query.filter_by(_numero=numero).first_or_404()
    h._activa = False
    db.session.commit()
    redis_client.client.delete(f"availability:room:{h._numero}")
    return jsonify({"mensaje":"Habitación desactivada"}), 200

@bluesprint.route('/<int:numero>/reactivar', methods=['PUT'])
@token_required(roles=['Empleado'])
def reactivar_habitacion(numero):
    h = Habitacion.query.filter_by(_numero=numero).first_or_404()
    h._activa = True
    db.session.commit()
    return jsonify({"mensaje":"Habitación reactivada"}), 200

@bluesprint.route('/disponibles', methods=['GET'])
@token_required(roles=['Cliente'])
def buscar_disponibles_en_rango():
    formato = "%Y-%m-%d"
    f_inicio = request.args.get('fecha_inicio')
    f_fin = request.args.get('fecha_fin')
    if not f_inicio or not f_fin:
        return jsonify({"mensaje":"fecha_inicio y fecha_fin requeridos"}), 400
    try:
        inicio = datetime.strptime(f_inicio, formato).date()
        fin = datetime.strptime(f_fin, formato).date()
    except ValueError:
        return jsonify({"mensaje":"Formato de fecha invalido, use YYYY-MM-DD"}), 400
    rooms = Habitacion.query.filter_by(_activa=True).all()
    disponibles = []
    for r in rooms:
        conflict = Reserva.query.filter(Reserva._habitacion_id==r.id, Reserva._fecha.between(inicio, fin)).first()
        if not conflict:
            disponibles.append({"numero": r._numero, "precio": r._precio, "activa": r._activa})
    schema = HabitacionResponseDAO(many=True)
    return jsonify(schema.dump(disponibles)), 200

@bluesprint.route('/porprecio', methods=['GET'])
@token_required(roles=['Cliente'])
def buscar_por_precio():
    try:
        maxp = float(request.args.get('max', '0'))
    except ValueError:
        return jsonify({"mensaje":"max debe ser numero"}), 400
    rooms = Habitacion.query.filter(Habitacion._precio <= maxp, Habitacion._activa==True).all()
    out = [{"numero": r._numero, "precio": r._precio, "activa": r._activa} for r in rooms]
    schema = HabitacionResponseDAO(many=True)
    return jsonify(schema.dump(out)), 200

@bluesprint.route('/por_dia/<string:dia>', methods=['GET'])
@token_required(roles=['Cliente'])
def buscar_por_dia(dia):
    try:
        d = datetime.strptime(dia, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"mensaje":"Formato de fecha invalido"}), 400
    rooms = Habitacion.query.all()
    out = []
    for r in rooms:
        ocup = Reserva.query.filter_by(_habitacion_id=r.id, _fecha=d).first() is not None
        out.append({"numero": r._numero, "precio": r._precio, "activa": r._activa, "ocupada": ocup})
    return jsonify(out), 200