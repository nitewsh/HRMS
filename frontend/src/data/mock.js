/* ======================================================
   MOCK DATA (DEV FALLBACK ONLY)
   Not business logic – only UI fallback
====================================================== */

/* ---------------- Overview ---------------- */
export const mockOverview = {
    total_headcount: 150,
    active_employees: 138,
    average_rating: 3.9,
    high_risk_employees: 11,
    monthly_payroll: 5200000
};

/* ---------------- Workforce ---------------- */
export const mockEmployees = [
    {
        id: 1,
        name: "John Doe",
        role: "Employee",
        designation: "Software Engineer",
        team: "Engineering",
        region: "India",
        manager_id: 5,
        status: "active",
        joining_date: "2023-01-15"
    },
    {
        id: 2,
        name: "Priya Sharma",
        role: "Manager",
        designation: "Engineering Manager",
        team: "Engineering",
        region: "India",
        manager_id: null,
        status: "active",
        joining_date: "2021-03-10"
    }
];

/* ---------------- Performance ---------------- */
export const mockPerformanceSummary = {
    total_reviews: 45,
    average_rating: 3.8,
    employees_reviewed: 30
};

/* ---------------- Hiring ---------------- */
export const mockHiringSummary = {
    open_positions: 6,
    candidates_in_pipeline: 24,
    offers_released: 4
};

/* ---------------- Attrition ---------------- */
export const mockAttritionDistribution = {
    High: 10,
    Medium: 25,
    Low: 115
};

/* ---------------- HR Ops ---------------- */
export const mockAttendanceRate = {
    absenteeism_rate: 4.8
};
