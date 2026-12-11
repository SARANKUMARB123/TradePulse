from util.db_connection import DBConnection


def main():

    try:

        with DBConnection.transaction() as connection:

            cursor = connection.cursor()

            cursor.execute("SELECT DB_NAME()")

            print("SQL Server connection successful!")
            print("Database:", cursor.fetchone()[0])

            tables = [
                "Trader",
                "Instrument",
                "Order",
                "Trade",
                "PriceLevel"
            ]

            for table in tables:

                cursor.execute(
                    f"SELECT COUNT(*) FROM dbo.[{table}]"
                )

                print(
                    table,
                    "records:",
                    cursor.fetchone()[0]
                )

    except Exception as error:

        print("Connection failed:", error)

        if error.__cause__:

            print("Details:", error.__cause__)


if __name__ == "__main__":

    main()