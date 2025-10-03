import jwt
from flask import request, current_app, jsonify
from functools import wraps
from datetime import datetime, timedelta
from .extensions import redis_client

def create_token(identity: dict, expires_minutes=480):
    payload = identity.copy()
    payload['exp'] = datetime.utcnow() + timedelta(minutes=expires_minutes)
    token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm=current_app.config['JWT_ALGORITHM'])
    return token

def decode_token(token):
    try:
        return jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=[current_app.config['JWT_ALGORITHM']])
    except jwt.ExpiredSignatureError:
        return None
    except Exception:
        return None

def token_required(roles=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth = request.headers.get('Authorization', None)
            if not auth:
                return jsonify({"mensaje":"Token requerido"}), 401
            parts = auth.split()
            if len(parts) != 2 or parts[0].lower() != 'bearer':
                return jsonify({"mensaje":"Formato de token inválido"}), 401
            token = parts[1]
            if redis_client.client.get(f"blacklist:{token}"):
                return jsonify({"mensaje":"Token invalido"}), 401
            data = decode_token(token)
            if not data:
                return jsonify({"mensaje":"Token inválido o expirado"}), 401
            if roles and data.get('categoria') not in roles:
                return jsonify({"mensaje":"No autorizado para este recurso"}), 403
            request.user = data
            return f(*args, **kwargs)
        return wrapper
    return decorator