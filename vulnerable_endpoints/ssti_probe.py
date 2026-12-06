from flask import request
from jinja2 import Template

def probe_direct_template():
    name = request.args.get("name", "Guest")
    template = f"<h1>Hello {name}!</h1>"

    return Template(template).render()

# created a new function to probe for direct template injection