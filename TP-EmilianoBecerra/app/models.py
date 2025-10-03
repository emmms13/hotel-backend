from .extensions import db

class Usuario(db.Model):
    _tablename_ = 'users_tbl'
    id = db.Column('user_id', db.Integer, primary_key=True)
    _username = db.Column('usr_name', db.String(80), unique=True, nullable=False)
    _password = db.Column('pwd_hash', db.String(200), nullable=False)
    _categoria = db.Column('role_cat', db.String(20), nullable=False)  # "Cliente" o "Empleado"

class Habitacion(db.Model):
    _tablename_ = 'rooms_tbl'
    id = db.Column('room_id', db.Integer, primary_key=True)
    _numero = db.Column('num_room', db.Integer, unique=True, nullable=False)
    _precio = db.Column('price_per_day', db.Float, nullable=False)
    _activa = db.Column('is_active', db.Boolean, default=True, nullable=False)

class Reserva(db.Model):
    _tablename_ = 'reserves_tbl'
    id = db.Column('reserve_id', db.Integer, primary_key=True)
    _habitacion_id = db.Column('room_fk', db.Integer, db.ForeignKey('rooms_tbl.room_id'), nullable=False)
    _fecha = db.Column('reserve_date', db.Date, nullable=False)
    _cliente = db.Column('guest_name', db.String(120), nullable=True)

    habitacion = db.relationship('Habitacion', backref='reservas')