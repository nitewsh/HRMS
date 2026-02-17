from backend.repositories.employee_repo import get_all_employees


def fetch_all_employees(db):
    return get_all_employees(db)