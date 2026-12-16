from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import StringField, SelectField, SubmitField, IntegerField
from wtforms.validators import DataRequired, Length, NumberRange

class ModalPerfilForm(FlaskForm):
    nivel = IntegerField(
        "Nível",
        validators=[
            DataRequired(message="Informe o nível do personagem."),
            NumberRange(min=1, max=20, message="O nível deve estar entre 1 e 20."),
        ],
    )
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
    foto = FileField("Foto do personagem",
                     validators=[
                         FileAllowed(
                             ["jpg", "jpeg", "png", "webp", "gif"],
                             message="Envie uma imagem JPG, PNG, WEBP ou GIF.")])
    submit = SubmitField("Salvar")