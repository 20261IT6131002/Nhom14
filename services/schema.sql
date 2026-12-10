IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'BudgetBuddyDB')
BEGIN
    CREATE DATABASE BudgetBuddyDB;
END
GO

USE BudgetBuddyDB;
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Users')
BEGIN
    CREATE TABLE Users (
        UserID INT IDENTITY(1,1) PRIMARY KEY,
        FullName NVARCHAR(100) NOT NULL,
        Email NVARCHAR(150) NOT NULL UNIQUE,
        PasswordHash NVARCHAR(255) NOT NULL,
        SessionToken NVARCHAR(128) NULL,
        CreatedAt DATETIME NOT NULL DEFAULT GETDATE()
    );
END
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Transactions')
BEGIN
    CREATE TABLE Transactions (
        TransactionID INT IDENTITY(1,1) PRIMARY KEY,
        UserID INT NOT NULL,
        Title NVARCHAR(200) NOT NULL,
        Amount DECIMAL(18, 2) NOT NULL CHECK (Amount > 0),
        TransactionType NVARCHAR(20) NOT NULL CHECK (TransactionType IN (N'EXPENSE', N'INCOME')),
        TransactionDate DATE NOT NULL DEFAULT GETDATE(),
        Note NVARCHAR(500) NULL,
        CreatedAt DATETIME NOT NULL DEFAULT GETDATE(),
        CONSTRAINT FK_Transactions_Users FOREIGN KEY (UserID)
            REFERENCES Users(UserID) ON DELETE CASCADE
    );
END
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Budgets')
BEGIN
    CREATE TABLE Budgets (
        BudgetID INT IDENTITY(1,1) PRIMARY KEY,
        UserID INT NOT NULL,
        Month INT NOT NULL CHECK (Month BETWEEN 1 AND 12),
        Year INT NOT NULL CHECK (Year >= 2000),
        LimitAmount DECIMAL(18, 2) NOT NULL CHECK (LimitAmount > 0),
        CreatedAt DATETIME NOT NULL DEFAULT GETDATE(),
        CONSTRAINT UQ_User_Month_Year UNIQUE (UserID, Month, Year),
        CONSTRAINT FK_Budgets_Users FOREIGN KEY (UserID)
            REFERENCES Users(UserID) ON DELETE CASCADE
    );
END
GO
