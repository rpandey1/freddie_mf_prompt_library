import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
import json, sys
from app import create_app
from extensions import db
from models import Template
from services.templatesvc import create_template, add_version

def main(path):
    app = create_app()
    with app.app_context():
        db.create_all()
        data = json.load(open(path))
        for t in data:
            key = t["key"]; title = t["title"]
            description = t.get("description","")
            body = t["body"]
            variables_schema = t.get("variables_schema", {})
            examples = t.get("examples", [])
            status = t.get("status", "draft")

            existing = Template.query.filter_by(key=key, is_deleted=False).first()
            if not existing:
                create_template(key, title, description, body, variables_schema=variables_schema, examples=examples, status=status)
                print(f"[created] {key}")
            else:
                add_version(existing.id, body=body, variables_schema=variables_schema, examples=examples, status=status)
                print(f"[version+1] {key}")

        db.session.commit()
        print("Import complete.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python import_templates.py <path_to_json>")
        sys.exit(1)
    main(sys.argv[1])
