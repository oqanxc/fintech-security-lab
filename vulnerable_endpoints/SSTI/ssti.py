from flask import Blueprint, render_template, request, render_template_string, jsonify
from markupsafe import escape

ssti_bp = Blueprint("ssti", __name__)

# @ssti_bp.route("/ssti/vulnerable", methods=["GET"])
# def vulnerable_ssti():
#     name = request.args.get("name", "Guest")

#     template = """
#     <html>
#         <body>
#             <h1>Hello {{name}}!</h1>
#         </body>
#     </html>
#     """

#     return render_template_string(template,name=name)
def get_greeting(template):
    if not template:
        return "Hello Guest!"

    return template


@ssti_bp.route("/ssti/user-template", methods=["GET"])
def user_controlled_template():
    greeting = get_greeting(request.args.get("template"))

    return render_template(
        "ssti/user_template.html",
        greeting=greeting
    )


