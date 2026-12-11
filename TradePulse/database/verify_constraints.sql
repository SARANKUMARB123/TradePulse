USE TradePulseDB;
GO

SET NOCOUNT ON;

DECLARE @TraderID INT;
DECLARE @InstrumentID INT;

SELECT @TraderID = MIN(TraderID) FROM Trader;
SELECT @InstrumentID = MIN(InstrumentID) FROM Instrument;

-- TEST 1: Valid trader
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO Trader
    (FirstName, LastName, AccountBalance)
    VALUES ('Test', 'Trader', 50000);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 1 PASSED: Valid trader accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'TEST 1 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 2: Negative account balance
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO Trader
    (FirstName, LastName, AccountBalance)
    VALUES ('Invalid', 'Trader', -5000);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 2 FAILED: Negative balance accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() = 547
        PRINT 'TEST 2 PASSED: Negative balance rejected';
    ELSE
        PRINT 'TEST 2 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 3: Duplicate instrument symbol
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO Instrument (Symbol, CompanyName)
    VALUES ('TCS', 'Duplicate Company');

    ROLLBACK TRANSACTION;

    PRINT 'TEST 3 FAILED: Duplicate symbol accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() IN (2601, 2627)
        PRINT 'TEST 3 PASSED: Duplicate symbol rejected';
    ELSE
        PRINT 'TEST 3 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 4: Default trading status
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO Instrument (Symbol, CompanyName)
    VALUES ('TEST', 'Test Company');

    IF EXISTS (
        SELECT 1 FROM Instrument
        WHERE Symbol = 'TEST'
        AND TradingStatus = 'Open'
    )
        PRINT 'TEST 4 PASSED: Default status is Open';
    ELSE
        PRINT 'TEST 4 FAILED: Incorrect default status';

    ROLLBACK TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'TEST 4 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 5: Invalid foreign key
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO [Order]
    (TraderID, InstrumentID, Side, OrderType,
     Price, Quantity, RemainingQuantity)
    VALUES
    (-1, @InstrumentID, 'BUY', 'Limit',
     100, 10, 10);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 5 FAILED: Invalid trader accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() = 547
        PRINT 'TEST 5 PASSED: Invalid foreign key rejected';
    ELSE
        PRINT 'TEST 5 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 6: Invalid order side
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO [Order]
    (TraderID, InstrumentID, Side, OrderType,
     Price, Quantity, RemainingQuantity)
    VALUES
    (@TraderID, @InstrumentID, 'HOLD', 'Limit',
     100, 10, 10);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 6 FAILED: Invalid side accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() = 547
        PRINT 'TEST 6 PASSED: Invalid side rejected';
    ELSE
        PRINT 'TEST 6 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 7: Invalid quantity
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO [Order]
    (TraderID, InstrumentID, Side, OrderType,
     Price, Quantity, RemainingQuantity)
    VALUES
    (@TraderID, @InstrumentID, 'BUY', 'Limit',
     100, 0, 0);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 7 FAILED: Zero quantity accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() = 547
        PRINT 'TEST 7 PASSED: Zero quantity rejected';
    ELSE
        PRINT 'TEST 7 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 8: Invalid remaining quantity
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO [Order]
    (TraderID, InstrumentID, Side, OrderType,
     Price, Quantity, RemainingQuantity)
    VALUES
    (@TraderID, @InstrumentID, 'BUY', 'Limit',
     100, 10, 20);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 8 FAILED: Invalid remaining quantity accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() = 547
        PRINT 'TEST 8 PASSED: Invalid remaining quantity rejected';
    ELSE
        PRINT 'TEST 8 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 9: Negative limit price
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO [Order]
    (TraderID, InstrumentID, Side, OrderType,
     Price, Quantity, RemainingQuantity)
    VALUES
    (@TraderID, @InstrumentID, 'BUY', 'Limit',
     -100, 10, 10);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 9 FAILED: Negative price accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

    IF ERROR_NUMBER() = 547
        PRINT 'TEST 9 PASSED: Negative price rejected';
    ELSE
        PRINT 'TEST 9 FAILED: ' + ERROR_MESSAGE();
END CATCH;


-- TEST 10: Valid limit order
BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO [Order]
    (TraderID, InstrumentID, Side, OrderType,
     Price, Quantity, RemainingQuantity)
    VALUES
    (@TraderID, @InstrumentID, 'BUY', 'Limit',
     100, 10, 10);

    ROLLBACK TRANSACTION;

    PRINT 'TEST 10 PASSED: Valid limit order accepted';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'TEST 10 FAILED: ' + ERROR_MESSAGE();
END CATCH;

PRINT 'Database constraint verification completed.';
GO