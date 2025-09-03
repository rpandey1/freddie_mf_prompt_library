from sqlalchemy import func
from extensions import db
from models import Template, TemplateVersion

def create_template(key, title, description, body, variables_schema=None, examples=None, status="draft"):
    t = Template(key=key, title=title, description=description)
    db.session.add(t); db.session.flush()
    v = TemplateVersion(template_id=t.id, version=1, body=body,
                        variables_schema=variables_schema or {}, examples=examples or [], status=status)
    db.session.add(v); db.session.commit()
    return t, v

def next_version_num(template_id: int) -> int:
    cur = db.session.query(func.max(TemplateVersion.version)).filter_by(template_id=template_id).scalar() or 0
    return cur + 1

def add_version(template_id: int, body: str, variables_schema=None, examples=None, status="draft"):
    vnum = next_version_num(template_id)
    v = TemplateVersion(template_id=template_id, version=vnum, body=body,
                        variables_schema=variables_schema or {}, examples=examples or [], status=status)
    db.session.add(v); db.session.commit()
    return v

def delete_version(template_id: int, version: int):
    v = TemplateVersion.query.filter_by(template_id=template_id, version=version).first()
    if v:
        db.session.delete(v); db.session.commit(); return True
    return False

def soft_delete_template(template_id: int):
    t = Template.query.get(template_id)
    if t and not t.is_deleted:
        t.is_deleted = True; db.session.commit(); return True
    return False
