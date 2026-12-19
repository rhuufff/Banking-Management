from datetime import datetime, timezone
from database import audit_logs_collection


def log_action(
    user_id: str,
    role: str,
    action: str,
    description: str
):
    audit_data = {
        "user_id": str(user_id),
        "role": role,
        "action": action,
        "description": description,
        "created_at": datetime.now(timezone.utc)
    }

    result = audit_logs_collection.insert_one(audit_data)

    print("Audit log inserted:", result.inserted_id)

    return True