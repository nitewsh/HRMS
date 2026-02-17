import React, { createContext, useContext, useState, useMemo } from "react";

const AppContext = createContext();

export const AppProvider = ({ children }) => {

    /* ================= GLOBAL STATE ================= */

    const [role, setRole] = useState("HR");
    const [globalRegion, setGlobalRegion] = useState("Global");
    const [selectedMonth, setSelectedMonth] = useState(""); // format YYYY-MM
    const [darkMode, setDarkMode] = useState(false);

    // Enterprise badge state
    const [dataHealth, setDataHealth] = useState(98); // mock for now
    const [lastRefresh, setLastRefresh] = useState(
        new Date().toLocaleString()
    );

    /* ================= PERMISSIONS ================= */

    const rolePermissions = {
        HR: {
            readOnly: false,
            canEdit: true,
            canViewGovernance: true,
            canApprove: true
        },
        Manager: {
            readOnly: false,
            canEdit: true,
            canViewGovernance: false,
            canApprove: false
        },
        Employee: {
            readOnly: true,
            canEdit: false,
            canViewGovernance: false,
            canApprove: false
        },
        Leadership: {
            readOnly: true,
            canEdit: false,
            canViewGovernance: true,
            canApprove: false
        }
    };

    /* ================= MEMOIZED VALUE ================= */

    const value = useMemo(() => ({
        role,
        setRole,

        globalRegion,
        setGlobalRegion,

        selectedMonth,
        setSelectedMonth,

        darkMode,
        setDarkMode,

        dataHealth,
        setDataHealth,

        lastRefresh,
        setLastRefresh,

        permissions: rolePermissions[role]
    }), [
        role,
        globalRegion,
        selectedMonth,
        darkMode,
        dataHealth,
        lastRefresh
    ]);

    return (
        <AppContext.Provider value={value}>
            {children}
        </AppContext.Provider>
    );
};

export const useApp = () => useContext(AppContext);
