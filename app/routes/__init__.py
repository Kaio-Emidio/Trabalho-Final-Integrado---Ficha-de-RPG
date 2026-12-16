from app import app

from . import routes as _main_routes
from .admin_user import admin_user_bp
from .autenticacao import autenticacao_bp
from .classe import classe_bp
from .defeito import defeito_bp
from .deus import deus_bp
from .error import erros_bp
from .ficha import ficha_bp
from .habi_divina import hab_deus_bp
from .hab_classe import hab_classe_bp
from .hab_raca import hab_raca_bp
from .magia import magia_bp
from .oficio import oficio_bp
from .raca import raca_bp
from .talento import talento_bp


app.register_blueprint(admin_user_bp)
app.register_blueprint(autenticacao_bp)
app.register_blueprint(classe_bp)
app.register_blueprint(defeito_bp)
app.register_blueprint(deus_bp)
app.register_blueprint(erros_bp)
app.register_blueprint(ficha_bp)
app.register_blueprint(hab_deus_bp)
app.register_blueprint(hab_classe_bp)
app.register_blueprint(hab_raca_bp)
app.register_blueprint(magia_bp)
app.register_blueprint(oficio_bp)
app.register_blueprint(raca_bp)
app.register_blueprint(talento_bp)
