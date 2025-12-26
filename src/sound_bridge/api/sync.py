from uuid import uuid4

from flask import Blueprint, jsonify

from sound_bridge.csv_data import create_sync_job

sync_bp = Blueprint("sync", __name__, url_prefix="/sync")


@sync_bp.route("/start", methods=["POST"])
def start_sync():
    job_id = str(uuid4())

    job = create_sync_job(
        user_id=1,  # Assume user 1 for now
        source_platform="spotify",
        target_platform="apple_music",
        status="pending",
    )

    return jsonify({"sync_job_id": job["id"]})
