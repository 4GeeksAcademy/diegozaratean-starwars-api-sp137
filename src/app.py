"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Empresa
from sqlalchemy import select
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# BEGIN ENDPOINTS


# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/user', methods=['GET'])
def get_users():

    print('Servicio para tear todos los usuarios')
    all_users = User.query.all()
    print(all_users)
    result = map(lambda user: user.serialize(),all_users)
    print(result)
    # print(list(result))

    response_body = {
        "msg": "Hello, this is your GET /user response ",
        "users":list(result)
    }

    return jsonify(response_body), 200



@app.route('/empresa', methods=['GET'])
def get_companies():
    # all_users = Empresa.query.all()
    all_users = db.session.execute(select(Empresa)).scalars().all()
    result = list(map(lambda user: user.serialize(),all_users))

    return jsonify(result), 200

@app.route('/empresa', methods=['POST'])
def create_company():
    # validar que esten bien
    body = request.get_json()
    if 'nombre' not in body:
        return jsonify({"msg":"Debes enviarme nombre"}), 400
    if body["nombre"] == '':
        return jsonify({"msg":"El nombre no puede ser vacio"}), 400
    # leer los datos de la compania (request body)
    print(request)
    print(request.get_json())
    print(request.get_json()["nombre"])
    # agregar a la BD
    company = Empresa(nombre =body["nombre"],ciduad = body["ciduad"],slogan=body["slogan"])
    db.session.add(company)
    db.session.commit()
    # contestar al servicio
    print(company)
    print(company.serialize())
    response_body = {
        "msg": "empresa creada correctmaente",
        "company": company.serialize()
    }

    return jsonify(response_body), 200

@app.route('/empresa/<int:company_id>', methods=['GET'])
def get_company(company_id):
    # empresa = Empresa.query.filter(Empresa.id == company_id).first()
    # empresa = Empresa.query.filter_by(id = company_id).first()
    # empresa = Empresa.query.get(company_id)
    empresa = db.session.execute(select(Empresa).where(Empresa.id == company_id)).scalar_one_or_none()

    return jsonify(empresa.serialize()), 200


@app.route('/empresa/<int:company_id>', methods=['DELETE'])
def delete_company(company_id):
    empresa = Empresa.query.get(company_id)
    db.session.delete(empresa)
    db.session.commit()
    

    response_body = {
        "msg": "Se eliino la empresa " + empresa.nombre
    }

    return jsonify(response_body), 200




@app.route('/test', methods=['GET'])
def test():

    response_body = {
        "msg": "test"
    }

    return jsonify(response_body), 200

# END ENDPOINTS

# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
