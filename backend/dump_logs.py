from services.db_service import db
import json

logs = db.get_logs()
for l in logs[-15:]:
    print(f"ID: {l['id']}")
    print(f"Agent: {l['agent']}")
    print(f"Action: {l['action']}")
    print(f"Details: {json.dumps(l['details'], indent=2)}")
    print("-" * 30)
