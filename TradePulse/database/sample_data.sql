
USE TradePulseDB;
GO

SET XACT_ABORT ON;

-- Prevent duplicate sample data
IF EXISTS (SELECT 1 FROM Trader)
OR EXISTS (SELECT 1 FROM Instrument)
OR EXISTS (SELECT 1 FROM [Order])
OR EXISTS (SELECT 1 FROM Trade)
OR EXISTS (SELECT 1 FROM PriceLevel)
BEGIN
    RAISERROR('Tables must be empty before seeding.', 16, 1);
    RETURN;
END;

BEGIN TRANSACTION;

-- 1. Insert 20 Traders
INSERT INTO Trader
(FirstName, LastName, AccountBalance)
VALUES
('Arun', 'Kumar', 500000),
('Priya', 'Sharma', 750000),
('Rahul', 'Verma', 600000),
('Sneha', 'Reddy', 450000),
('Karthik', 'Raj', 900000),
('Divya', 'Nair', 800000),
('Vijay', 'Singh', 650000),
('Ananya', 'Patel', 550000),
('Suresh', 'Babu', 700000),
('Meena', 'Devi', 400000),
('Ajay', 'Gupta', 850000),
('Kavya', 'Rao', 950000),
('Rohit', 'Das', 500000),
('Neha', 'Jain', 600000),
('Manoj', 'Kumar', 750000),
('Pooja', 'Shah', 800000),
('Deepak', 'Roy', 650000),
('Swathi', 'Rajan', 550000),
('Naveen', 'Kumar', 900000),
('Asha', 'Menon', 700000);

-- 2. Insert 20 Instruments
INSERT INTO Instrument (Symbol, CompanyName)
VALUES
('TCS', 'Tata Consultancy Services'),
('INFY', 'Infosys'),
('RELIANCE', 'Reliance Industries'),
('HDFCBANK', 'HDFC Bank'),
('WIPRO', 'Wipro'),
('ICICIBANK', 'ICICI Bank'),
('SBIN', 'State Bank of India'),
('ITC', 'ITC Limited'),
('LT', 'Larsen and Toubro'),
('AXISBANK', 'Axis Bank'),
('HCLTECH', 'HCL Technologies'),
('TECHM', 'Tech Mahindra'),
('TATAMOTORS', 'Tata Motors'),
('TATASTEEL', 'Tata Steel'),
('SUNPHARMA', 'Sun Pharmaceutical'),
('BHARTIARTL', 'Bharti Airtel'),
('NTPC', 'NTPC Limited'),
('POWERGRID', 'Power Grid Corporation'),
('ONGC', 'Oil and Natural Gas Corporation'),
('COALINDIA', 'Coal India');

-- 3. Generate 200 Orders and 50 Trades

DECLARE @i INT = 1;
DECLARE @InstrumentID INT;
DECLARE @BuyerID INT;
DECLARE @SellerID INT;
DECLARE @BuyOrderID BIGINT;
DECLARE @SellOrderID BIGINT;
DECLARE @Price DECIMAL(12,4);
DECLARE @Time DATETIME2(6) = SYSUTCDATETIME();

WHILE @i <= 100
BEGIN

    SELECT @InstrumentID = InstrumentID
    FROM Instrument
    ORDER BY InstrumentID
    OFFSET ((@i - 1) % 20) ROWS
    FETCH NEXT 1 ROWS ONLY;

    SELECT @BuyerID = TraderID
    FROM Trader
    ORDER BY TraderID
    OFFSET ((@i - 1) % 20) ROWS
    FETCH NEXT 1 ROWS ONLY;

    SELECT @SellerID = TraderID
    FROM Trader
    ORDER BY TraderID
    OFFSET (@i % 20) ROWS
    FETCH NEXT 1 ROWS ONLY;

    SET @Price = 100 + @i;

    IF @i <= 50
    BEGIN

        -- Completed BUY order
        INSERT INTO [Order]
        (TraderID, InstrumentID, Side, OrderType,
         Price, Quantity, RemainingQuantity,
         SubmittedAt, Status)
        VALUES
        (@BuyerID, @InstrumentID, 'BUY', 'Limit',
         @Price, 100, 0, @Time, 'Filled');

        SET @BuyOrderID = SCOPE_IDENTITY();

        -- Completed SELL order
        INSERT INTO [Order]
        (TraderID, InstrumentID, Side, OrderType,
         Price, Quantity, RemainingQuantity,
         SubmittedAt, Status)
        VALUES
        (@SellerID, @InstrumentID, 'SELL', 'Limit',
         @Price, 100, 0, @Time, 'Filled');

        SET @SellOrderID = SCOPE_IDENTITY();

        -- Record completed trade
        INSERT INTO Trade
        (BuyOrderID, SellOrderID, InstrumentID,
         Price, Quantity, ExecutedAt)
        VALUES
        (@BuyOrderID, @SellOrderID, @InstrumentID,
         @Price, 100, @Time);

    END
    ELSE
    BEGIN

        SET @Price = 100 + (@InstrumentID % 20);

        -- Insert unmatched BUY and SELL orders
        INSERT INTO [Order]
        (TraderID, InstrumentID, Side, OrderType,
         Price, Quantity, RemainingQuantity,
         SubmittedAt, Status)
        VALUES
        (@BuyerID, @InstrumentID, 'BUY', 'Limit',
         @Price, 100, 100, @Time, 'Open'),

        (@SellerID, @InstrumentID, 'SELL', 'Limit',
         @Price + 5, 100, 100, @Time, 'Open');

    END;

    SET @i = @i + 1;

END;

-- 4. Generate Price Levels
INSERT INTO PriceLevel
(InstrumentID, Side, Price, TotalQuantity)
SELECT
    InstrumentID,
    Side,
    Price,
    SUM(RemainingQuantity)
FROM [Order]
WHERE Status IN ('Open', 'PartiallyFilled')
AND OrderType = 'Limit'
AND RemainingQuantity > 0
GROUP BY InstrumentID, Side, Price;

COMMIT TRANSACTION;

PRINT 'Sample data inserted successfully!';
GO
