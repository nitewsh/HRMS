def generate_actions(attrition_risk, performance_score):
    actions = []

    if attrition_risk > 0.7:
        actions.append("Schedule Retention Discussion")

    if performance_score < 2:
        actions.append("Assign Performance Improvement Plan")

    return actions