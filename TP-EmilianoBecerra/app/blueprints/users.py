from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import Usuario
from ..schemas import UsuarioDAO, LoginResponseDAO
from ..auth import create_token
from werkzeug.security import generate_password_hash, check_password_hash

bluesprint = Blueprint('bluesprint_users', _name_)

@bluesprint.route('/registro', methods=['POST'])
def registro():
    data = request.get_json() or {}
    schema = UsuarioDAO()
    errors = schema.validate(data)
    if errors:
        return jsonify(errors), 400
    username = data['usuario']
    clave = data['clave']
    categoria = data.get('categoria', 'Cliente')
    if Usuario.query.filter_by(_username=username).first():
        return jsonify({"mensaje":"Usuario ya existe"}), 400
    user = Usuario(_username=username, _password=generate_password_hash(clave), _categoria=categoria)
    db.session.add(user)
    db.session.commit()
    return jsonify({"mensaje":"Usuario creado"}), 201

@bluesprint.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    schema = UsuarioDAO()
    errors = schema.validate(data)
    if errors:
        return jsonify(errors), 400
    username = data['usuario']
    clave = data['clave']
    user = Usuario.query.filter_by(_username=username).first()
    if not user or not check_password_hash(user._password, clave):
        return jsonify({"mensaje":"Usuario o clave incorrecta"}), 401
    payload = {"usuario": user._username, "categoria": user._categoria}
    token = create_token(payload)
    resp_schema = LoginResponseDAO()
    return jsonify(resp_schema.dump({"token": token, "categoria": user._categoria})), 200