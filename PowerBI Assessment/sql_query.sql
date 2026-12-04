-- HR Analytics: Attrition count and average monthly income by Department and JobRole
-- Based on the star schema: FactEmployeeAttrition joined to DimDepartment and DimJobRole
-- Attrition count = number of leavers (Attrition = 'Yes'), sums to 237
-- Average Monthly Income = average across all employees in each group
-- Sorted by attrition count descending

SELECT
    d.Department,
    jr.JobRole,
    COUNT(CASE WHEN f.Attrition = 'Yes' THEN 1 END) AS AttritionCount,
    AVG(f.MonthlyIncome) AS AvgMonthlyIncome
FROM FactEmployeeAttrition f
INNER JOIN DimDepartment d
    ON f.DepartmentID = d.DepartmentID
INNER JOIN DimJobRole jr
    ON f.JobRoleID = jr.JobRoleID
GROUP BY
    d.Department,
    jr.JobRole
ORDER BY
    AttritionCount DESC;