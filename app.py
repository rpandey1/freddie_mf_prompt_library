from flask import Flask, redirect, url_for
from config import Config
from extensions import db, migrate

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app); migrate.init_app(app, db)
    with app.app_context(): import models  # noqa

    from blueprints.library.routes import bp as library_bp
    app.register_blueprint(library_bp)

    @app.get('/')
    def root(): return redirect(url_for('library.index'))

    @app.cli.command('init-db')
    def init_db_cmd():
        from extensions import db
        db.create_all(); print('DB initialized.')

    @app.cli.command('seed')
    def seed_cmd():
        from services.templatesvc import create_template
        create_template(
            key="mf.uw.extract_comps",
            title="Extract Comparable Properties",
            description="Extract comps from appraisal text.",
            body="Extract comps with: address, units, cap_rate, distance_km.\nInput: {{ appraisal_text }}",
            variables_schema={"type":"object","properties":{"appraisal_text":{"type":"string"}}},
            examples=[{"variables":{"appraisal_text":"123 Main St, 24 units, cap 6.2%"},"notes":"Basic example"}],
            status="published"
        )
        print('Seeded sample template.')

    return app

if __name__ == '__main__':
    app = create_app(); app.run(debug=True)
