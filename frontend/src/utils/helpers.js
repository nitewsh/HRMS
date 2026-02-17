export const riskColor = (level) => {
    if (level === "High") return "red";
    if (level === "Medium") return "orange";
    return "green";
};

export const severityColor = (level) => {
    if (level === "Critical") return "red";
    if (level === "High") return "orange";
    if (level === "Medium") return "gold";
    return "gray";
};

export const formatCurrency = (value) => {
    return "₹" + value.toLocaleString();
};
