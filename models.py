from datetime import datetime
from extensions import db

class Template(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(160), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    is_deleted = db.Column(db.Boolean, default=False)

class TemplateVersion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    template_id = db.Column(db.Integer, db.ForeignKey('template.id'), nullable=False)
    version = db.Column(db.Integer, nullable=False)
    body = db.Column(db.Text, nullable=False)
    variables_schema = db.Column(db.JSON, default=dict)
    examples = db.Column(db.JSON, default=list)
    status = db.Column(db.String(20), default="draft")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    template = db.relationship('Template', backref='versions')
