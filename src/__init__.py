import os
from flask import Flask
from .config import Config, BASE_DIR
from .database import db, init_db

def create_app(config_class=Config):
    # Khởi tạo Flask với thư mục template và static ở root
    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, 'templates'),
        static_folder=os.path.join(BASE_DIR, 'static')
    )
    app.config.from_object(config_class)
    app.url_map.strict_slashes = False

    # Khởi tạo Database
    db.init_app(app)

    # Đăng ký Blueprints (Modular Routes)
    from .routes.auth import auth_bp
    from .routes.dashboard import dashboard_bp
    from .routes.campaigns import campaigns_bp
    from .routes.contacts import contacts_bp
    from .routes.templates import templates_bp
    from .routes.logs import logs_bp
    from .routes.settings import settings_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(campaigns_bp, url_prefix='/campaigns')
    app.register_blueprint(contacts_bp, url_prefix='/contacts')
    app.register_blueprint(templates_bp, url_prefix='/email-templates')
    app.register_blueprint(logs_bp, url_prefix='/logs')
    app.register_blueprint(settings_bp, url_prefix='/settings')

    # Khởi tạo các bảng và cột khi khởi động
    init_db(app)

    return app
