from flask_wtf import FlaskForm
from wtforms import Form, HiddenField, BooleanField, IntegerField, FieldList, FormField, SubmitField
from wtforms.validators import Optional


class ItemPericiaForm(Form):
    id_pericia = HiddenField()
    proficiencia = BooleanField("Proficiente")
    especializacao = BooleanField("Especialização")
    bonus_outro = IntegerField("Outro Bônus", default=0, validators=[Optional()])


class ModalPericiasForm(FlaskForm):
    pericias = FieldList(FormField(ItemPericiaForm))
    submit = SubmitField("Salvar")