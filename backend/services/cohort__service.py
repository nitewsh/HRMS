from datetime import datetime
@router.get("/workforce/cohort")
def get_cohort(db: Session = Depends(get_db)):
    # calculate grouped breakdown

def calculate_tenure(join_date):
    years = (datetime.now() - join_date).days / 365

    if years < 1:
        return "<1 Year"
    if years < 3:
        return "1-3 Years"
    if years < 5:
        return "3-5 Years"
    return "5+ Years"