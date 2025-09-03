from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from extensions import db
from models import Template, TemplateVersion
from services.templatesvc import create_template, add_version, delete_version, soft_delete_template
from ai_providers import get_provider
from config import Config
import json

bp = Blueprint('library', __name__, url_prefix='/library')

@bp.get('/')
def index():
    q = request.args.get('q','').strip()
    query = Template.query.filter_by(is_deleted=False)
    if q:
        like = f'%{q}%'
        query = query.filter(or_(Template.title.ilike(like), Template.description.ilike(like), Template.key.ilike(like)))
    templates = query.order_by(Template.title.asc()).all()
    return render_template('library/index.html', templates=templates, q=q)

@bp.get('/new')
def new_template():
    return render_template('library/new.html')

@bp.post('/new')
def create_new_template():
    key = request.form.get('key','').strip()
    title = request.form.get('title','').strip()
    description = request.form.get('description','').strip()
    body = request.form.get('body','').strip()
    schema = request.form.get('variables_schema','{}').strip()
    try:
        variables_schema = json.loads(schema) if schema else {}
    except json.JSONDecodeError as e:
        flash(f'Invalid JSON in variables_schema: {e}', 'danger'); return redirect(url_for('library.new_template'))
    if not key or not title or not body:
        flash('Key, Title and Body are required.', 'danger'); return redirect(url_for('library.new_template'))
    t, v = create_template(key, title, description, body, variables_schema=variables_schema, status='published')
    flash('Template created.', 'success'); return redirect(url_for('library.detail', template_id=t.id))

@bp.get('/<int:template_id>')
def detail(template_id):
    t = Template.query.get_or_404(template_id)
    versions = TemplateVersion.query.filter_by(template_id=t.id).order_by(TemplateVersion.version.desc()).all()
    current = versions[0] if versions else None
    return render_template('library/detail.html', t=t, versions=versions, current=current)

@bp.get('/<int:template_id>/edit')
def edit(template_id):
    t = Template.query.get_or_404(template_id)
    latest = TemplateVersion.query.filter_by(template_id=t.id).order_by(TemplateVersion.version.desc()).first()
    return render_template('library/edit.html', t=t, latest=latest)

@bp.post('/<int:template_id>/edit')
def save_version(template_id):
    t = Template.query.get_or_404(template_id)
    body = request.form.get('body','').strip()
    schema = request.form.get('variables_schema','{}').strip()
    status = request.form.get('status','draft').strip()
    try:
        variables_schema = json.loads(schema) if schema else {}
    except json.JSONDecodeError as e:
        flash(f'Invalid JSON in variables_schema: {e}', 'danger'); return redirect(url_for('library.edit', template_id=template_id))
    v = add_version(t.id, body=body, variables_schema=variables_schema, status=status)
    flash(f'Saved version v{v.version}.', 'success'); return redirect(url_for('library.detail', template_id=template_id))

@bp.post('/<int:template_id>/delete')
def delete_template(template_id):
    ok = soft_delete_template(template_id)
    flash('Template deleted.' if ok else 'Nothing to delete.', 'warning'); return redirect(url_for('library.index'))

@bp.post('/<int:template_id>/versions/<int:version>/delete')
def delete_template_version(template_id, version):
    ok = delete_version(template_id, version)
    flash(f'Deleted v{version}.' if ok else 'Version not found.', 'warning')
    return redirect(url_for('library.detail', template_id=template_id))

@bp.post('/generate')
def generate_from_ai():
    brief = request.form.get('brief','').strip()
    if not brief:
        flash('Please provide a brief.', 'danger'); return redirect(url_for('library.new_template'))
    provider = get_provider(vars(Config))
    suggestion = provider.generate_template(brief)
    return render_template('library/new.html', pre_title=suggestion.get('title'), pre_body=suggestion.get('body'), pre_schema=suggestion.get('variables_schema'), brief=brief)
