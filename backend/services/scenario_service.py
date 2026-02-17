def calculate_projection(current_headcount, scenario):
    projected_headcount = current_headcount * (1 + scenario.headcount_growth)
    projected_attrition = projected_headcount * scenario.attrition_rate
    return {
        "projected_headcount": projected_headcount,
        "projected_attrition": projected_attrition
    }