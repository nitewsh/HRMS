def assign_9box(performance_score, potential_score):
    if performance_score >= 4 and potential_score >= 4:
        return "High Performance / High Potential"
    if performance_score >= 4:
        return "High Performance"
    if potential_score >= 4:
        return "High Potential"
    return "Core Contributor"