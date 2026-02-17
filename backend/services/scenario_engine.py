from sqlalchemy.orm import Session
from backend.models.employee import Employee
from backend.models.performance import PerformanceReview
from backend.models.scenario import AttritionSignal   # if defined there
from backend.models.workflow import PayrollRecord    # or wherever defined


def compute_projection(db: Session, scenario):

    total_employees = db.query(Employee).count()
    payroll_rows = db.query(PayrollRecord).all()
    reviews = db.query(PerformanceReview).all()
    attrition_rows = db.query(AttritionSignal).all()

    base_payroll = sum(p.paid_amount for p in payroll_rows)
    base_avg_rating = (
        sum(r.rating for r in reviews) / len(reviews)
        if reviews else 0
    )

    base_high_risk = len([a for a in attrition_rows if a.risk_level == "High"])

    # === Apply Scenario Adjustments ===

    projected_headcount = total_employees * (1 + scenario.hire_increase_pct / 100)

    projected_payroll = base_payroll * (1 + scenario.hire_increase_pct / 100)

    projected_avg_rating = base_avg_rating * (
        1 + scenario.performance_boost_pct / 100
    )

    projected_high_risk = base_high_risk * (
        1 - scenario.attrition_reduction_pct / 100
    )

    return {
        "projected_headcount": round(projected_headcount),
        "projected_payroll": round(projected_payroll, 2),
        "projected_avg_rating": round(projected_avg_rating, 2),
        "projected_high_risk_employees": round(projected_high_risk)
    }