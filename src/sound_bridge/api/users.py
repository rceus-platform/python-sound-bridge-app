from flask import Blueprint, jsonify

from sound_bridge.csv_data import get_all_users

users_bp = Blueprint("users", __name__)


@users_bp.route("/users", methods=["GET"])
def list_users():
    users = get_all_users()

    return jsonify(
        [
            {
                "id": u["id"],
                "email": u["email"],
                "created_at": u["created_at"],
            }
            for u in users
        ]
    )
