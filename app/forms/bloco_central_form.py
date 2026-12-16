from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    FloatField,
    HiddenField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Optional


class ItemInventarioForm(FlaskForm):
    id_item = HiddenField()
    nome = StringField(
        "Nome do Item",
        validators=[DataRequired(message="Informe o nome do item."), Length(max=65)],
    )
    quantidade = IntegerField(
        "Quantidade",
        default=1,
        validators=[DataRequired(message="Informe a quantidade.")],
    )
    submit_salvar = SubmitField("Salvar")
    submit_excluir = SubmitField("Excluir")


class DinheiroForm(FlaskForm):
    dinheiro = IntegerField(
        "Dinheiro",
        default=0,
        validators=[DataRequired(message="Informe o valor em dinheiro.")],
    )
    submit = SubmitField("Salvar")


class ConfigConjuracaoForm(FlaskForm):
    habilidade_chave = SelectField(
        "Habilidade Chave",
        choices=[
            ("FOR", "Força"),
            ("DES", "Destreza"),
            ("CON", "Constituição"),
            ("INT", "Inteligência"),
            ("SAB", "Sabedoria"),
            ("CAR", "Carisma"),
        ],
    )
    meio_conjurador = BooleanField("Meio Conjurador?")
    submit = SubmitField("Salvar")


class HabilidadeOutraForm(FlaskForm):
    id_habilidade = HiddenField()
    nome = StringField(
        "Nome",
        validators=[DataRequired(message="Informe o nome."), Length(max=65)],
    )
    origem = StringField(
        "Origem",
        default="Outros",
        validators=[Optional(), Length(max=65)],
    )
    nivel = IntegerField("Nível", default=1, validators=[Optional()])
    descricao = TextAreaField("Descrição", validators=[Optional()])
    submit = SubmitField("Salvar")


class SobrePersonagemForm(FlaskForm):
    idade = IntegerField("Idade", validators=[Optional()])
    altura = FloatField("Altura", validators=[Optional()])
    peso = FloatField("Peso", validators=[Optional()])
    genero = StringField("Gênero", validators=[Optional(), Length(max=65)])
    cabelo = StringField("Cabelos", validators=[Optional(), Length(max=65)])
    olho = StringField("Olhos", validators=[Optional(), Length(max=65)])
    pele = StringField("Pele", validators=[Optional(), Length(max=65)])
    aura = StringField("Aura", validators=[Optional(), Length(max=65)])
    roupas = TextAreaField("Roupas", validators=[Optional()])
    basinfo_tracos_personalidade = TextAreaField("Traços de Personalidade", validators=[Optional()])
    basinfo_ideais = TextAreaField("Ideais", validators=[Optional()])
    basinfo_ligacoes = TextAreaField("Ligações", validators=[Optional()])
    basinfo_defeitos = TextAreaField("Defeitos", validators=[Optional()])
    submit = SubmitField("Salvar")