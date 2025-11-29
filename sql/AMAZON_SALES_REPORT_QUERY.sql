USE AMAZON_SALES_REPORT;
GO

-- Total revenue from all products
SELECT SUM(Amount) AS TotalRevenue
FROM Products;

--  Average revenue per order
SELECT AVG(OrderTotal) AS AvgOrderValue
FROM (
    SELECT o.OrderID, SUM(p.Amount) AS OrderTotal
    FROM Orders o
    JOIN Products p ON o.OrderID = p.OrderID
    GROUP BY o.OrderID
) AS Sub;

-- Top 10 highest-value orders
SELECT TOP 10 o.OrderID, SUM(p.Amount) AS OrderTotal
FROM Orders o
JOIN Products p ON o.OrderID = p.OrderID
GROUP BY o.OrderID
ORDER BY OrderTotal DESC;

-- Count of total unique orders and total product lines
SELECT COUNT(DISTINCT OrderID) AS TotalOrders,
       COUNT(*) AS TotalProducts
FROM Products;

-- Revenue and items sold by product category
SELECT Category, SUM(Amount) AS Revenue, COUNT(*) AS ItemsSold
FROM Products
GROUP BY Category
ORDER BY Revenue DESC;

-- Revenue distribution across shipping cities
SELECT ShipCity, SUM(p.Amount) AS Revenue
FROM Shipping s
JOIN Products p ON s.OrderID = p.OrderID
GROUP BY ShipCity
ORDER BY Revenue DESC;

-- Monthly revenue trend (year/month breakdown)
SELECT YEAR(Date) AS Year, MONTH(Date) AS Month, SUM(p.Amount) AS Revenue
FROM Orders o
JOIN Products p ON o.OrderID = p.OrderID
GROUP BY YEAR(Date), MONTH(Date)
ORDER BY Year, Month;

-- B2B vs Regular orders: count and revenue
SELECT 
    CASE WHEN o.B2B = 1 THEN 'B2B' ELSE 'Regular' END AS OrderType,
    COUNT(DISTINCT o.OrderID) AS OrdersCount,
    SUM(p.Amount) AS Revenue
FROM Orders o
JOIN Products p ON o.OrderID = p.OrderID
GROUP BY CASE WHEN o.B2B = 1 THEN 'B2B' ELSE 'Regular' END;