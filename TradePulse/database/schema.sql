
USE TradePulseDB;
GO

-- 1. Trader Table
CREATE TABLE Trader (
    TraderID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    AccountBalance DECIMAL(15,2) NOT NULL
        CHECK (AccountBalance >= 0)
);

-- 2. Instrument Table
CREATE TABLE Instrument (
    InstrumentID INT IDENTITY(1,1) PRIMARY KEY,
    Symbol NVARCHAR(10) NOT NULL UNIQUE,
    CompanyName NVARCHAR(100) NOT NULL,
    TradingStatus NVARCHAR(20) NOT NULL DEFAULT 'Open',

    CHECK (TradingStatus IN ('Open', 'Suspended'))
);

-- 3. Order Table
CREATE TABLE [Order] (
    OrderID BIGINT IDENTITY(1,1) PRIMARY KEY,
    TraderID INT NOT NULL,
    InstrumentID INT NOT NULL,
    Side NVARCHAR(4) NOT NULL,
    OrderType NVARCHAR(10) NOT NULL,
    Price DECIMAL(12,4),
    Quantity INT NOT NULL,
    RemainingQuantity INT NOT NULL,
    SubmittedAt DATETIME2(6) NOT NULL
        DEFAULT SYSUTCDATETIME(),
    Status NVARCHAR(20) NOT NULL DEFAULT 'Open',

    FOREIGN KEY (TraderID)
        REFERENCES Trader(TraderID),

    FOREIGN KEY (InstrumentID)
        REFERENCES Instrument(InstrumentID),

    CHECK (Side IN ('BUY', 'SELL')),
    CHECK (OrderType IN ('Limit', 'Market')),
    CHECK (Quantity > 0),

    CHECK (
        RemainingQuantity >= 0
        AND RemainingQuantity <= Quantity
    ),

    CHECK (
        (OrderType = 'Limit'
         AND Price IS NOT NULL AND Price > 0)
        OR
        (OrderType = 'Market' AND Price IS NULL)
    ),

    CHECK (
        (Status = 'Open'
         AND RemainingQuantity = Quantity)
        OR
        (Status = 'PartiallyFilled'
         AND RemainingQuantity > 0
         AND RemainingQuantity < Quantity)
        OR
        (Status = 'Filled'
         AND RemainingQuantity = 0)
        OR
        (Status = 'Cancelled'
         AND RemainingQuantity > 0)
    )
);

-- Index for faster order matching
CREATE INDEX IX_Order_Instrument_Side_Price
ON [Order](InstrumentID, Side, Price);

-- 4. Trade Table
CREATE TABLE Trade (
    TradeID BIGINT IDENTITY(1,1) PRIMARY KEY,
    BuyOrderID BIGINT NOT NULL,
    SellOrderID BIGINT NOT NULL,
    InstrumentID INT NOT NULL,
    Price DECIMAL(12,4) NOT NULL CHECK (Price > 0),
    Quantity INT NOT NULL CHECK (Quantity > 0),
    ExecutedAt DATETIME2(6) NOT NULL
        DEFAULT SYSUTCDATETIME(),

    FOREIGN KEY (BuyOrderID)
        REFERENCES [Order](OrderID),

    FOREIGN KEY (SellOrderID)
        REFERENCES [Order](OrderID),

    FOREIGN KEY (InstrumentID)
        REFERENCES Instrument(InstrumentID),

    CHECK (BuyOrderID <> SellOrderID)
);

-- 5. PriceLevel Table
CREATE TABLE PriceLevel (
    LevelID INT IDENTITY(1,1) PRIMARY KEY,
    InstrumentID INT NOT NULL,
    Side NVARCHAR(4) NOT NULL,
    Price DECIMAL(12,4) NOT NULL CHECK (Price > 0),
    TotalQuantity INT NOT NULL CHECK (TotalQuantity > 0),

    FOREIGN KEY (InstrumentID)
        REFERENCES Instrument(InstrumentID),

    CHECK (Side IN ('BUY', 'SELL')),
    UNIQUE (InstrumentID, Side, Price)
);

PRINT 'All five tables created successfully!';
GO
