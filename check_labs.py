from app import app
from models import PatientLabRecord, User

def check():
    with app.app_context():
        print(f"Total Lab Records: {PatientLabRecord.query.count()}")
        print(f"Total Users: {User.query.count()}")
        for r in PatientLabRecord.query.all():
            print(f"ID: {r.record_id}, Patient: {r.patient.full_name}, Test: {r.test.test_name}, Status: {r.result}")

if __name__ == "__main__":
    check()
