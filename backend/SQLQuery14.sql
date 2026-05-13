CREATE DATABASE TallyWindowAppDB;
GO

USE TallyWindowAppDB;
GO

IF OBJECT_ID('dbo.ReceivableBillsSync', 'U') IS NOT NULL
BEGIN
    DROP TABLE dbo.ReceivableBillsSync;
END
GO

CREATE TABLE dbo.ReceivableBillsSync
(
    ID INT IDENTITY(1,1) PRIMARY KEY,
    BillDate DATE NOT NULL,
    RefNo NVARCHAR(100) NOT NULL,
    PartyName NVARCHAR(255) NOT NULL,
    PendingAmount DECIMAL(18,2) NOT NULL,
    DueDate DATE NOT NULL,
    VoucherType NVARCHAR(50) DEFAULT 'Sales',
    Narration NVARCHAR(500),
    SyncStatus NVARCHAR(20) DEFAULT 'Pending',
    SyncedAt DATETIME NULL,
    CreatedAt DATETIME DEFAULT GETDATE()
);
GO
USE TallyWindowAppDB;
GO

SELECT *
FROM dbo.ReceivableBillsSync
ORDER BY ID DESC;