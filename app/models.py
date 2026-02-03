from . import db, bcrypt
from datetime import datetime

class Rol(db.Model):
    __tablename__ = 'rol'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)

    usuarios = db.relationship('Usuario', backref='rol', lazy=True)


class Usuario(db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    dni = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    foto = db.Column(db.String(255), nullable=True)
    rol_id = db.Column(db.Integer, db.ForeignKey('rol.id'), nullable=False)

    reservas = db.relationship('Reserva', backref='usuario', lazy=True)

    def set_password(self, raw_password):
        self.password = bcrypt.generate_password_hash(raw_password).decode('utf-8')

    def check_password(self, raw_password):
        return bcrypt.check_password_hash(self.password, raw_password)


class Pista(db.Model):
    __tablename__ = 'pistas'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    cubierta = db.Column(db.Boolean, default=False)
    plazas = db.Column(db.Integer, nullable=False)
    precio_base = db.Column(db.Numeric(10, 2), nullable=False)

    reservas = db.relationship('Reserva', backref='pista', lazy=True)


class Horario(db.Model):
    __tablename__ = 'horarios'

    id = db.Column(db.Integer, primary_key=True)
    franja = db.Column(db.String(20), nullable=False)  # "09:00-09:30"
    turno = db.Column(db.String(20), nullable=False)   # mañana/tarde/noche

    reservas = db.relationship('HorarioReserva', backref='horario', lazy=True)


class Reserva(db.Model):
    __tablename__ = 'reserva'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    pista_id = db.Column(db.Integer, db.ForeignKey('pistas.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)

    horarios = db.relationship('HorarioReserva', backref='reserva', lazy=True, cascade='all, delete-orphan')

    __table_args__ = (
        db.UniqueConstraint('usuario_id', 'pista_id', 'fecha', name='uq_reserva_usuario_pista_fecha'),
    )


class HorarioReserva(db.Model):
    __tablename__ = 'horario_reserva'

    reserva_id = db.Column(db.Integer, db.ForeignKey('reserva.id'), primary_key=True)
    horario_id = db.Column(db.Integer, db.ForeignKey('horarios.id'), primary_key=True)
    precio = db.Column(db.Numeric(10, 2), nullable=False)


class Extra(db.Model):
    __tablename__ = 'extras'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    cantidad_extra = db.Column(db.Numeric(10, 2), nullable=False)
