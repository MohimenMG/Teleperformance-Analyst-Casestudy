-- HR Analytics: attrition count and average monthly income by Department and JobRole
-- Star schema (see tools/build_model.py):
--   FactEmployee  (one row per employee; AttritionFlag = 1 for leavers)
--   DimDepartment (natural key Department)
--   DimJobRole    (natural key JobRole - one row per role)
-- AttritionCount sums to 237; AvgMonthlyIncome is over all employees in the group.

SELECT
    d.Department,
    jr.JobRole,
    SUM(f.AttritionFlag)             AS AttritionCount,
    ROUND(AVG(f.MonthlyIncome), 2)   AS AvgMonthlyIncome
FROM FactEmployee AS f
INNER JOIN DimDepartment AS d
    ON f.Department = d.Department
INNER JOIN DimJobRole AS jr
    ON f.JobRole = jr.JobRole
GROUP BY
    d.Department,
    jr.JobRole
ORDER BY
    AttritionCount DESC,
    d.Department,
    jr.JobRole;
