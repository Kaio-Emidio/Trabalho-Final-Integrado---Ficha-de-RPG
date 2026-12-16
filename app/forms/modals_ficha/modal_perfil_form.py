from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length

class ModalPerfilForm(FlaskForm):
    nome = StringField("Nome",
                       validators=[
                           DataRequired(message="Informe o nome do personagem."),
                           Length(
                            max=65, 
                            message="O nome não pode ter mais de 65 caracteres")])
    alcunha = StringField("Alcunha",
                          validators=[
                              Length(
                                  max=65, 
                                  message="A alcunha não pode ter mais de 65 caracteres")])
    classe = SelectField("Classe",
                         coerce=int,
                         choices=[],
                         validate_choice=False)
    deus = SelectField("Deus",
                       coerce=int,
                       choices=[],
                       validate_choice=False)
    raca = SelectField("Raça",
                       coerce=int,
                       choices=[],
                       validate_choice=False)
    oficio = SelectField("Ofício",
                         coerce=int,
                         choices=[],
                         validate_choice=False)
    alinhamento = SelectField("Alinhamento",
                              coerce=int,
                              choices=[],
                              validators=[DataRequired(message="Selecione um alinhamento.")])
    jogador = StringField("Jogador")
    submit = SubmitField("Salvar")