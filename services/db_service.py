from datetime import datetime
import pyodbc
import config
from services.auth_service import hash_password, verify_password


class DatabaseService:
    mode = "SQL Server"

    def __init__(self):
        self.connection = None
        self.driver = self._detect_driver()

    def _detect_driver(self) -> str:
        try:
            available_drivers = pyodbc.drivers()
            for pref in config.PREFERRED_DRIVERS:
                if pref in available_drivers:
                    return pref
            for d in available_drivers:
                if "SQL Server" in d:
                    return d
        except Exception:
            pass
        return "ODBC Driver 17 for SQL Server"

    def get_connection_string(self, include_db: bool = True) -> str:
        conn_str = f"DRIVER={{{self.driver}}};SERVER={config.DB_SERVER};"
        if include_db:
            conn_str += f"DATABASE={config.DB_NAME};"

        if config.USE_WINDOWS_AUTH:
            conn_str += "Trusted_Connection=yes;TrustServerCertificate=yes;"
        else:
            conn_str += (
                f"UID={config.DB_USER};PWD={config.DB_PASSWORD};"
                "TrustServerCertificate=yes;"
            )
        return conn_str

    def open_connection(
        self,
        include_db: bool = True,
        autocommit: bool = False,
        timeout: int = 0,
    ):
        conn_str = self.get_connection_string(include_db=include_db)
        kwargs = {"autocommit": autocommit}
        if timeout:
            kwargs["timeout"] = timeout
        return pyodbc.connect(conn_str, **kwargs)

    def connect(self):
        try:
            self.connection = self.open_connection(include_db=True, autocommit=True)
            return True, "Kết nối thành công!"
        except Exception as e:
            return False, str(e)

    def test_connection(self):
        try:
            conn = self.open_connection(include_db=False, timeout=5)
            conn.close()
            return True, "Kết nối tới SQL Server thành công!"
        except Exception as e:
            return False, f"Lỗi kết nối SQL Server: {e}"

    def ensure_database_and_tables(self, schema_file_path=None):
        try:
            with self.open_connection(include_db=False, autocommit=True) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        f"""
                        IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = '{config.DB_NAME}')
                        BEGIN
                            CREATE DATABASE [{config.DB_NAME}];
                        END
                        """
                    )

            with self.open_connection(include_db=True, autocommit=True) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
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
                        """
                    )
                    cur.execute(
                        """
                        IF NOT EXISTS (
                            SELECT * FROM sys.columns
                            WHERE object_id = OBJECT_ID('Users') AND name = 'SessionToken'
                        )
                        BEGIN
                            ALTER TABLE Users ADD SessionToken NVARCHAR(128) NULL;
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF EXISTS (
                            SELECT * FROM sys.columns
                            WHERE object_id = OBJECT_ID('Users') AND name = 'Username'
                        )
                        BEGIN
                            DECLARE @dropSql NVARCHAR(MAX) = N'';
                            SELECT @dropSql = @dropSql + N'ALTER TABLE Users DROP CONSTRAINT [' + kc.name + N'];'
                            FROM sys.key_constraints kc
                            JOIN sys.index_columns ic ON kc.parent_object_id = ic.object_id AND kc.unique_index_id = ic.index_id
                            JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                            WHERE kc.parent_object_id = OBJECT_ID('Users') AND c.name = 'Username';
                            IF LEN(@dropSql) > 0 EXEC sp_executesql @dropSql;

                            DECLARE @dropIdx NVARCHAR(MAX) = N'';
                            SELECT @dropIdx = @dropIdx + N'DROP INDEX [' + i.name + N'] ON Users;'
                            FROM sys.indexes i
                            JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                            JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                            WHERE i.object_id = OBJECT_ID('Users') AND c.name = 'Username' AND i.is_primary_key = 0;
                            IF LEN(@dropIdx) > 0 EXEC sp_executesql @dropIdx;

                            ALTER TABLE Users DROP COLUMN Username;
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF NOT EXISTS (
                            SELECT * FROM sys.indexes i
                            JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                            JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                            WHERE i.object_id = OBJECT_ID('Users') AND c.name = 'Email' AND i.is_unique = 1
                        )
                        BEGIN
                            CREATE UNIQUE INDEX UQ_Users_Email
                            ON Users (Email)
                            WHERE Email IS NOT NULL AND Email <> N'';
                        END
                        """
                    )
                    cur.execute(
                        """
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
                        """
                    )
                    cur.execute(
                        """
                        IF NOT EXISTS (
                            SELECT * FROM sys.columns
                            WHERE object_id = OBJECT_ID('Transactions') AND name = 'UserID'
                        )
                        BEGIN
                            ALTER TABLE Transactions ADD UserID INT NULL
                                CONSTRAINT FK_Transactions_Users FOREIGN KEY (UserID)
                                    REFERENCES Users(UserID) ON DELETE CASCADE;
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF NOT EXISTS (
                            SELECT * FROM sys.columns
                            WHERE object_id = OBJECT_ID('Transactions') AND name = 'TransactionType'
                        )
                        BEGIN
                            ALTER TABLE Transactions ADD TransactionType NVARCHAR(20) NULL;
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF COL_LENGTH('Transactions', 'CategoryID') IS NOT NULL
                           AND OBJECT_ID('Categories') IS NOT NULL
                        BEGIN
                            EXEC sp_executesql N'
                                UPDATE t
                                SET t.TransactionType = c.CategoryType
                                FROM Transactions t
                                JOIN Categories c ON t.CategoryID = c.CategoryID
                                WHERE t.TransactionType IS NULL;
                            ';
                        END

                        UPDATE Transactions
                        SET TransactionType = N'EXPENSE'
                        WHERE TransactionType IS NULL
                           OR TransactionType NOT IN (N'EXPENSE', N'INCOME');

                        IF EXISTS (
                            SELECT * FROM sys.columns
                            WHERE object_id = OBJECT_ID('Transactions')
                              AND name = 'TransactionType'
                              AND is_nullable = 1
                        )
                        BEGIN
                            ALTER TABLE Transactions ALTER COLUMN TransactionType NVARCHAR(20) NOT NULL;
                        END

                        IF NOT EXISTS (
                            SELECT * FROM sys.check_constraints cc
                            JOIN sys.columns c ON cc.parent_object_id = c.object_id AND cc.parent_column_id = c.column_id
                            WHERE cc.parent_object_id = OBJECT_ID('Transactions') AND c.name = 'TransactionType'
                        )
                        AND NOT EXISTS (
                            SELECT * FROM sys.check_constraints
                            WHERE parent_object_id = OBJECT_ID('Transactions') AND definition LIKE '%TransactionType%'
                        )
                        BEGIN
                            ALTER TABLE Transactions
                            ADD CONSTRAINT CK_Transactions_Type CHECK (TransactionType IN (N'EXPENSE', N'INCOME'));
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF COL_LENGTH('Transactions', 'CategoryID') IS NOT NULL
                        BEGIN
                            DECLARE @dropTxFk NVARCHAR(MAX) = N'';
                            SELECT @dropTxFk = @dropTxFk + N'ALTER TABLE Transactions DROP CONSTRAINT [' + fk.name + N'];'
                            FROM sys.foreign_keys fk
                            JOIN sys.foreign_key_columns fkc ON fk.object_id = fkc.constraint_object_id
                            JOIN sys.columns c ON fkc.parent_object_id = c.object_id AND fkc.parent_column_id = c.column_id
                            WHERE fk.parent_object_id = OBJECT_ID('Transactions') AND c.name = 'CategoryID';
                            IF LEN(@dropTxFk) > 0 EXEC sp_executesql @dropTxFk;

                            DECLARE @dropTxDf NVARCHAR(MAX) = N'';
                            SELECT @dropTxDf = @dropTxDf + N'ALTER TABLE Transactions DROP CONSTRAINT [' + dc.name + N'];'
                            FROM sys.default_constraints dc
                            JOIN sys.columns c ON dc.parent_object_id = c.object_id AND dc.parent_column_id = c.column_id
                            WHERE dc.parent_object_id = OBJECT_ID('Transactions') AND c.name = 'CategoryID';
                            IF LEN(@dropTxDf) > 0 EXEC sp_executesql @dropTxDf;

                            DECLARE @dropTxIdx NVARCHAR(MAX) = N'';
                            SELECT @dropTxIdx = @dropTxIdx + N'DROP INDEX [' + i.name + N'] ON Transactions;'
                            FROM sys.indexes i
                            JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                            JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                            WHERE i.object_id = OBJECT_ID('Transactions') AND c.name = 'CategoryID' AND i.is_primary_key = 0;
                            IF LEN(@dropTxIdx) > 0 EXEC sp_executesql @dropTxIdx;

                            ALTER TABLE Transactions DROP COLUMN CategoryID;
                        END
                        """
                    )
                    cur.execute(
                        """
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
                        """
                    )
                    cur.execute(
                        """
                        IF NOT EXISTS (
                            SELECT * FROM sys.columns
                            WHERE object_id = OBJECT_ID('Budgets') AND name = 'UserID'
                        )
                        BEGIN
                            IF EXISTS (
                                SELECT * FROM sys.key_constraints
                                WHERE name = 'UQ_Category_Month_Year'
                                  AND parent_object_id = OBJECT_ID('Budgets')
                            )
                            BEGIN
                                ALTER TABLE Budgets DROP CONSTRAINT UQ_Category_Month_Year;
                            END
                            ALTER TABLE Budgets ADD UserID INT NULL
                                CONSTRAINT FK_Budgets_Users FOREIGN KEY (UserID)
                                    REFERENCES Users(UserID) ON DELETE CASCADE;
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF COL_LENGTH('Budgets', 'CategoryID') IS NOT NULL
                        BEGIN
                            DECLARE @dropBgFk NVARCHAR(MAX) = N'';
                            SELECT @dropBgFk = @dropBgFk + N'ALTER TABLE Budgets DROP CONSTRAINT [' + fk.name + N'];'
                            FROM sys.foreign_keys fk
                            JOIN sys.foreign_key_columns fkc ON fk.object_id = fkc.constraint_object_id
                            JOIN sys.columns c ON fkc.parent_object_id = c.object_id AND fkc.parent_column_id = c.column_id
                            WHERE fk.parent_object_id = OBJECT_ID('Budgets') AND c.name = 'CategoryID';
                            IF LEN(@dropBgFk) > 0 EXEC sp_executesql @dropBgFk;

                            DECLARE @dropBgKc NVARCHAR(MAX) = N'';
                            SELECT @dropBgKc = @dropBgKc + N'ALTER TABLE Budgets DROP CONSTRAINT [' + kc.name + N'];'
                            FROM sys.key_constraints kc
                            JOIN sys.index_columns ic ON kc.parent_object_id = ic.object_id AND kc.unique_index_id = ic.index_id
                            JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                            WHERE kc.parent_object_id = OBJECT_ID('Budgets') AND c.name = 'CategoryID';
                            IF LEN(@dropBgKc) > 0 EXEC sp_executesql @dropBgKc;

                            DECLARE @dropBgDf NVARCHAR(MAX) = N'';
                            SELECT @dropBgDf = @dropBgDf + N'ALTER TABLE Budgets DROP CONSTRAINT [' + dc.name + N'];'
                            FROM sys.default_constraints dc
                            JOIN sys.columns c ON dc.parent_object_id = c.object_id AND dc.parent_column_id = c.column_id
                            WHERE dc.parent_object_id = OBJECT_ID('Budgets') AND c.name = 'CategoryID';
                            IF LEN(@dropBgDf) > 0 EXEC sp_executesql @dropBgDf;

                            DECLARE @dropBgIdx NVARCHAR(MAX) = N'';
                            SELECT @dropBgIdx = @dropBgIdx + N'DROP INDEX [' + i.name + N'] ON Budgets;'
                            FROM sys.indexes i
                            JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
                            JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
                            WHERE i.object_id = OBJECT_ID('Budgets') AND c.name = 'CategoryID' AND i.is_primary_key = 0;
                            IF LEN(@dropBgIdx) > 0 EXEC sp_executesql @dropBgIdx;

                            ALTER TABLE Budgets DROP COLUMN CategoryID;
                        END
                        """
                    )
                    cur.execute(
                        """
                        ;WITH RankedBudgets AS (
                            SELECT BudgetID,
                                   ROW_NUMBER() OVER (PARTITION BY UserID, Month, Year ORDER BY BudgetID ASC) AS rn
                            FROM Budgets
                            WHERE UserID IS NOT NULL
                        )
                        DELETE FROM RankedBudgets WHERE rn > 1;

                        IF NOT EXISTS (
                            SELECT * FROM sys.indexes
                            WHERE name = 'UQ_User_Month_Year'
                              AND object_id = OBJECT_ID('Budgets')
                        )
                        AND NOT EXISTS (
                            SELECT * FROM sys.key_constraints
                            WHERE name = 'UQ_User_Month_Year'
                              AND parent_object_id = OBJECT_ID('Budgets')
                        )
                        BEGIN
                            CREATE UNIQUE INDEX UQ_User_Month_Year
                            ON Budgets (UserID, Month, Year)
                            WHERE UserID IS NOT NULL;
                        END
                        """
                    )
                    cur.execute(
                        """
                        IF OBJECT_ID('Categories') IS NOT NULL
                        BEGIN
                            DECLARE @dropRefFk NVARCHAR(MAX) = N'';
                            SELECT @dropRefFk = @dropRefFk + N'ALTER TABLE [' + OBJECT_SCHEMA_NAME(fk.parent_object_id) + N'].[' + OBJECT_NAME(fk.parent_object_id) + N'] DROP CONSTRAINT [' + fk.name + N'];'
                            FROM sys.foreign_keys fk
                            WHERE fk.referenced_object_id = OBJECT_ID('Categories');
                            IF LEN(@dropRefFk) > 0 EXEC sp_executesql @dropRefFk;

                            DROP TABLE Categories;
                        END
                        """
                    )
            return True, "Khởi tạo CSDL hoàn tất!"
        except Exception as e:
            return False, f"Lỗi khởi tạo CSDL: {e}"

    def register_user(self, full_name: str, email: str, password: str) -> tuple:
        clean_name = full_name.strip()
        clean_email = email.strip()
        pwd_hash = hash_password(password)

        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM Users WHERE LOWER(Email) = LOWER(?)",
                    clean_email,
                )
                if cur.fetchone() is not None:
                    return False, "Email này đã được đăng ký."

                cur.execute(
                    """
                    INSERT INTO Users (FullName, Email, PasswordHash)
                    OUTPUT INSERTED.UserID
                    VALUES (?, ?, ?)
                    """,
                    clean_name,
                    clean_email,
                    pwd_hash,
                )
                row = cur.fetchone()
                user_id = int(row[0])
                return True, {
                    "UserID": user_id,
                    "FullName": clean_name,
                    "Email": clean_email,
                }

    def authenticate_user(self, email: str, password: str) -> tuple:
        clean_email = (email or "").strip()
        if not clean_email or not password:
            return False, "Vui lòng nhập email và mật khẩu."

        with self.open_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT UserID, FullName, Email, PasswordHash
                    FROM Users
                    WHERE LOWER(Email) = LOWER(?)
                    """,
                    clean_email,
                )
                row = cur.fetchone()
                if row is None or not verify_password(password, row[3]):
                    return False, "Email hoặc mật khẩu không chính xác."

                return True, {
                    "UserID": int(row[0]),
                    "FullName": row[1],
                    "Email": row[2] or "",
                }

    def save_user_session(self, user_id: int, token: str) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE Users SET SessionToken = ? WHERE UserID = ?",
                    token,
                    user_id,
                )

    def clear_user_session(self, user_id: int) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE Users SET SessionToken = NULL WHERE UserID = ?",
                    user_id,
                )

    def get_user_by_session_token(self, token: str):
        clean_token = (token or "").strip()
        if not clean_token:
            return None
        with self.open_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT UserID, FullName, Email
                    FROM Users
                    WHERE SessionToken = ?
                    """,
                    clean_token,
                )
                row = cur.fetchone()
                if row is None:
                    return None
                return {
                    "UserID": int(row[0]),
                    "FullName": row[1],
                    "Email": row[2] or "",
                }

    def add_transaction(
        self,
        user_id: int,
        title: str,
        amount: float,
        trans_type: str,
        trans_date: str,
        note: str = "",
    ) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO Transactions (UserID, Title, Amount, TransactionType, TransactionDate, Note)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    user_id,
                    title,
                    amount,
                    trans_type,
                    trans_date,
                    note,
                )

    def update_transaction(
        self,
        user_id: int,
        trans_id: int,
        title: str,
        amount: float,
        trans_type: str,
        trans_date: str,
        note: str = "",
    ) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE Transactions
                    SET Title = ?, Amount = ?, TransactionType = ?, TransactionDate = ?, Note = ?
                    WHERE TransactionID = ? AND UserID = ?
                    """,
                    title,
                    amount,
                    trans_type,
                    trans_date,
                    note,
                    trans_id,
                    user_id,
                )

    def delete_transaction(self, user_id: int, trans_id: int) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM Transactions WHERE TransactionID = ? AND UserID = ?",
                    trans_id,
                    user_id,
                )

    def get_transactions(
        self,
        user_id: int,
        month=None,
        year=None,
        trans_type=None,
        search_keyword=None,
    ) -> list:
        query = """
            SELECT
                TransactionID,
                TransactionDate,
                Title,
                TransactionType,
                Amount,
                Note
            FROM Transactions
            WHERE UserID = ?
        """
        params = [user_id]

        if month is not None and month != 0:
            query += " AND MONTH(TransactionDate) = ?"
            params.append(month)

        if year is not None and year != 0:
            query += " AND YEAR(TransactionDate) = ?"
            params.append(year)

        if trans_type:
            query += " AND TransactionType = ?"
            params.append(trans_type)

        if search_keyword:
            query += " AND (Title LIKE ? OR Note LIKE ?)"
            params.extend([f"%{search_keyword}%", f"%{search_keyword}%"])

        query += " ORDER BY TransactionDate DESC, TransactionID DESC"

        with self.open_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return [
                    {
                        "TransactionID": row[0],
                        "TransactionDate": (
                            row[1].strftime("%Y-%m-%d")
                            if hasattr(row[1], "strftime")
                            else str(row[1])
                        ),
                        "Title": row[2],
                        "TransactionType": row[3],
                        "Amount": float(row[4]),
                        "Note": row[5] or "",
                    }
                    for row in cur.fetchall()
                ]

    def get_summary_stats(self, user_id: int, month=None, year=None) -> dict:
        query = """
            SELECT
                ISNULL(SUM(CASE WHEN TransactionType = N'INCOME' THEN Amount ELSE 0 END), 0) AS TotalIncome,
                ISNULL(SUM(CASE WHEN TransactionType = N'EXPENSE' THEN Amount ELSE 0 END), 0) AS TotalExpense
            FROM Transactions
            WHERE UserID = ?
        """
        params = [user_id]
        if month is not None and month != 0:
            query += " AND MONTH(TransactionDate) = ?"
            params.append(month)
        if year is not None and year != 0:
            query += " AND YEAR(TransactionDate) = ?"
            params.append(year)

        with self.open_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                row = cur.fetchone()
                total_income = float(row[0]) if row else 0.0
                total_expense = float(row[1]) if row else 0.0
                return {
                    "TotalIncome": total_income,
                    "TotalExpense": total_expense,
                    "Balance": total_income - total_expense,
                }

    def get_budget_overview(self, user_id: int, month=None, year=None) -> list:
        now = datetime.now()
        is_all_periods = month == 0 or year == 0
        target_month = month if month is not None else now.month
        target_year = year if year is not None else now.year

        query = """
            SELECT
                b.BudgetID,
                b.LimitAmount,
                ISNULL((
                    SELECT SUM(t.Amount)
                    FROM Transactions t
                    WHERE t.UserID = b.UserID
                      AND t.TransactionType = N'EXPENSE'
                      AND MONTH(t.TransactionDate) = b.Month
                      AND YEAR(t.TransactionDate) = b.Year
                ), 0) AS SpentAmount,
                b.Month,
                b.Year
            FROM Budgets b
            WHERE b.UserID = ?
        """
        params = [user_id]
        if not is_all_periods:
            query += " AND b.Month = ? AND b.Year = ?"
            params.extend([target_month, target_year])
        query += " ORDER BY b.Year DESC, b.Month DESC, b.BudgetID ASC"

        with self.open_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                results = []
                for row in cur.fetchall():
                    limit_amt = float(row[1])
                    spent_amt = float(row[2])
                    percent = (spent_amt / limit_amt * 100) if limit_amt > 0 else 0.0
                    results.append(
                        {
                            "BudgetID": row[0],
                            "AmountLimit": limit_amt,
                            "Spent": spent_amt,
                            "Remaining": limit_amt - spent_amt,
                            "Percentage": percent,
                            "Month": row[3],
                            "Year": row[4],
                        }
                    )
                return results

    def get_budgets_with_spent(self, user_id: int, month: int, year: int) -> list:
        items = self.get_budget_overview(user_id=user_id, month=month, year=year)
        return [
            {
                **item,
                "budget_id": item["BudgetID"],
                "limit_amount": item["AmountLimit"],
                "spent_amount": item["Spent"],
                "remaining": item["Remaining"],
                "percentage": item["Percentage"],
            }
            for item in items
        ]

    def set_budget(
        self,
        user_id: int,
        month: int,
        year: int,
        limit_amount: float,
    ) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    IF EXISTS (
                        SELECT 1 FROM Budgets
                        WHERE UserID = ? AND Month = ? AND Year = ?
                    )
                    BEGIN
                        UPDATE Budgets
                        SET LimitAmount = ?
                        WHERE UserID = ? AND Month = ? AND Year = ?
                    END
                    ELSE
                    BEGIN
                        INSERT INTO Budgets (UserID, Month, Year, LimitAmount)
                        VALUES (?, ?, ?, ?)
                    END
                    """,
                    user_id,
                    month,
                    year,
                    limit_amount,
                    user_id,
                    month,
                    year,
                    user_id,
                    month,
                    year,
                    limit_amount,
                )

    def delete_budget(self, user_id: int, budget_id: int) -> None:
        with self.open_connection(autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM Budgets WHERE BudgetID = ? AND UserID = ?",
                    budget_id,
                    user_id,
                )
