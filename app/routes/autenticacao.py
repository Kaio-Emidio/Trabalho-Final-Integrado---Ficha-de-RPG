from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app.forms.cadastro_form import CadastroForm
from app.forms.login_form import LoginForm
from app.services.AuthenticationService import AuthenticationService
from app.services.UsuarioService import UsuarioService

autenticacao_bp = Blueprint("autenticacao", __name__)

@autenticacao_bp.route("/login", methods=["GET", "POST"])
def login():
    formulario = LoginForm()
    if formulario.validate_on_submit():
        if AuthenticationService.login(formulario):
            flash("Login efetuado com sucesso.", "success")
            next_page = request.args.get('next')
            if not next_page:
                next_page = url_for('home')
            return redirect(next_page)
        flash("Usuário ou senha inválidos.", "error")
    elif request.method == "POST":
        flash("Não foi possível efetuar o login. Verifique os dados informados.", "error")
    return render_template('login.html', title='Login', form=formulario)


@autenticacao_bp.route('/cadastrar', methods=['GET', 'POST'])
def cadastrar():
    formulario = CadastroForm()
    if formulario.validate_on_submit():
        sucesso = UsuarioService.salvar(formulario)
        if sucesso:
            flash("Cadastro efetuado com sucesso. Faça login para continuar.", "success")
            return redirect(url_for('autenticacao.login'))
        else:
            flash("Erro ao cadastrar o novo usuário!", category = "error")
            return render_template("cadastro.html", form=formulario)
    if request.method == "POST":
        flash("Não foi possível concluir o cadastro. Verifique os dados informados.", "error")
    return render_template("cadastro.html", form=formulario, title="Cadastro de Usuário")


@autenticacao_bp.route('/logout')
@login_required
def logout():
    success = AuthenticationService.logout()
    if not success:
        flash("Erro ao efetuar logout!", category = "error")
    return redirect(url_for('home'))

