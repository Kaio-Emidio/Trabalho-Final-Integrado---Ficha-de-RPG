from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, SubmitField


class ModalAtributosForm(FlaskForm):
    # Cada atributo possui: valor base, bônus extra,
    # proficiência na salvaguarda e bônus extra da salvaguarda.

    valor_for = IntegerField("Valor Base", default=10)
    outro_bon_for = IntegerField("Outro Bônus", default=0)
    salv_prof_for = BooleanField("Proficiente")
    outro_bon_salv_for = IntegerField("Outro Bônus", default=0)

    valor_des = IntegerField("Valor Base", default=10)
    outro_bon_des = IntegerField("Outro Bônus", default=0)
    salv_prof_des = BooleanField("Proficiente")
    outro_bon_salv_des = IntegerField("Outro Bônus", default=0)

    valor_con = IntegerField("Valor Base", default=10)
    outro_bon_con = IntegerField("Outro Bônus", default=0)
    salv_prof_con = BooleanField("Proficiente")
    outro_bon_salv_con = IntegerField("Outro Bônus", default=0)

    valor_int = IntegerField("Valor Base", default=10)
    outro_bon_int = IntegerField("Outro Bônus", default=0)
    salv_prof_int = BooleanField("Proficiente")
    outro_bon_salv_int = IntegerField("Outro Bônus", default=0)

    valor_sab = IntegerField("Valor Base", default=10)
    outro_bon_sab = IntegerField("Outro Bônus", default=0)
    salv_prof_sab = BooleanField("Proficiente")
    outro_bon_salv_sab = IntegerField("Outro Bônus", default=0)

    valor_car = IntegerField("Valor Base", default=10)
    outro_bon_car = IntegerField("Outro Bônus", default=0)
    salv_prof_car = BooleanField("Proficiente")
    outro_bon_salv_car = IntegerField("Outro Bônus", default=0)

    submit = SubmitField("Salvar")
