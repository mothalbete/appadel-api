from app import create_app, db
from app.models import Rol, Usuario, Pista, Horario, Extra
from datetime import datetime

app = create_app()

def create_roles():
    roles = ["admin", "user"]
    for r in roles:
        if not Rol.query.filter_by(nombre=r).first():
            db.session.add(Rol(nombre=r))
    db.session.commit()
    print("✔ Roles creados")


def create_admin_user():
    admin_role = Rol.query.filter_by(nombre="admin").first()
    if not admin_role:
        print("❌ No existe el rol admin. Ejecuta create_roles primero.")
        return

    if not Usuario.query.filter_by(dni="00000000A").first():
        admin = Usuario(
            nombre="Administrador",
            dni="00000000A",
            foto=None,
            rol_id=admin_role.id
        )
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("✔ Usuario admin creado (dni: 00000000A, pass: admin123)")
    else:
        print("✔ Usuario admin ya existe")


def create_pistas():
    pistas = [
        ("Pista Central", True, 4, 12.00),
        ("Pista Norte", False, 4, 10.00),
        ("Pista Sur", False, 4, 10.00),
        ("Pista Cubierta 1", True, 4, 14.00),
    ]

    for nombre, cubierta, plazas, precio in pistas:
        if not Pista.query.filter_by(nombre=nombre).first():
            db.session.add(Pista(
                nombre=nombre,
                cubierta=cubierta,
                plazas=plazas,
                precio_base=precio
            ))
    db.session.commit()
    print("✔ Pistas creadas")


def create_horarios():
    horarios = [
        ("09:00-09:30", "mañana"),
        ("09:30-10:00", "mañana"),
        ("10:00-10:30", "mañana"),
        ("16:00-16:30", "tarde"),
        ("16:30-17:00", "tarde"),
        ("17:00-17:30", "tarde"),
        ("20:00-20:30", "noche"),
        ("20:30-21:00", "noche"),
        ("21:00-21:30", "noche"),
    ]

    for franja, turno in horarios:
        if not Horario.query.filter_by(franja=franja).first():
            db.session.add(Horario(franja=franja, turno=turno))

    db.session.commit()
    print("✔ Horarios creados")


def create_extras():
    extras = [
        ("Extra mañana", 1.00),
        ("Extra tarde", 1.50),
        ("Extra noche", 2.00),
    ]

    for nombre, cantidad in extras:
        if not Extra.query.filter_by(nombre=nombre).first():
            db.session.add(Extra(nombre=nombre, cantidad_extra=cantidad))

    db.session.commit()
    print("✔ Extras creados")


with app.app_context():
    print("🌱 Iniciando seed de la base de datos...")
    create_roles()
    create_admin_user()
    create_pistas()
    create_horarios()
    create_extras()
    print("🌱 Seed completado con éxito")
