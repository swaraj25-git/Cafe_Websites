import random

from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean
from flask_bootstrap import Bootstrap5


app = Flask(__name__)

class Base(DeclarativeBase):
    pass

bootstrap = Bootstrap5(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


class Cafe(db.Model):
    id:Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250),unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(String(500), nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    seats: Mapped[str] = mapped_column(String(500), nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)


    def to_dict(self):
        return {column.name : getattr(self,column.name) for column in self.__table__.columns}



@app.route('/')
def home():
    return render_template('index.html')


# get a random cafe
@app.route('/random',methods=["GET"])
def get_random():
    result = db.session.execute(db.select(Cafe))
    all_cafes = result.scalars().all()
    random_cafe = random.choice(all_cafes)
    # return jsonify(cafe=random_cafe.to_dict())
    return render_template('random.html',cafe = random_cafe.to_dict())


@app.route('/all',methods=['GET'])
def get_all():
    # global cafes_dict
    results = db.session.execute(db.select(Cafe).order_by(Cafe.name))
    all_cafes = results.scalars().all()
    # print(all_cafes)
    cafes_dict = {cafee.id: cafee.to_dict() for cafee in all_cafes}
    # print(cafes_dict)

    # return jsonify(cafes = [cafe.to_dict() for cafe in all_cafes]) #restful api
    return render_template('cafes.html',all_dict = cafes_dict,)

@app.route('/faq?',methods=['GET'])
def faq():
    return render_template('faq.html')



@app.route('/search',methods=['GET'])
def search():
    query_loc = request.args.get('loc')
    result = db.session.execute(db.select(Cafe).where(Cafe.location == query_loc))
    all_cafes = result.scalars().all()
    if all_cafes:
        return jsonify(cafes=[cafe.to_dict() for  cafe in all_cafes])
    else:
        return jsonify(error={'Not Found':'Sorry No Cafe at current location!'}), 404


@app.route('/update-price/<int:cafe_id>', methods=['PATCH'])

def patch_new_cafe(cafe_id):
    new_price = request.args.get('new_price')
    try:
        cafe= db.get(Cafe,cafe_id)
    except AttributeError:
        return jsonify(
            error={'Not Found' : 'Sorry a cafe with that id was not Found'}
        ),404
    else:
        cafe.coffee_price = new_price
        db.session.commit()
        return jsonify(response={"Sucess":"Sucessfully added new Coffee Price to database"}), 200





if __name__ == "__main__":
    app.run(debug=True)