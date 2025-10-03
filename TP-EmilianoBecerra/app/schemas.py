from marshmallow import Schema, fields

class UsuarioDAO(Schema):
    usuario = fields.String(required=True, data_key='usuario')
    clave = fields.String(required=True, data_key='clave', load_only=True)
    categoria = fields.String(data_key='categoria')

class HabitacionDAO(Schema):
    numero = fields.Integer(required=True, data_key='numero')
    precio = fields.Float(required=True, data_key='precio')
    activa = fields.Boolean(data_key='activa')

class HabitacionResponseDAO(Schema):
    numero = fields.Integer(data_key='numero')
    precio = fields.Float(data_key='precio')
    activa = fields.Boolean(data_key='activa')
    reservas = fields.List(fields.Dict(), data_key='reservas')

class ReservaDAO(Schema):
    habitacion_numero = fields.Integer(required=True, data_key='numero_habitacion')
    fecha = fields.Date(required=True, data_key='fecha')
    cliente = fields.String(required=False, data_key='cliente')

class LoginResponseDAO(Schema):
    token = fields.String(data_key='token')
    categoria = fields.String(data_key='categoria')