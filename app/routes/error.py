from flask import Blueprint, render_template


erros_bp = Blueprint("erros", __name__)
    
@erros_bp.app_errorhandler(403)
def erro_403(e):
    return render_template('erros/403.html'), 403


@erros_bp.app_errorhandler(404)
def erro_404(e):
    return render_template('404.html'), 404
