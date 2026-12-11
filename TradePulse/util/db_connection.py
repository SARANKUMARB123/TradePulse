import pyodbc

from contextlib import contextmanager

from util.property_util import PropertyUtil
from exception import DatabaseError


class DBConnection:

    connection = None

    @staticmethod
    def get_connection():

        try:

            DBConnection.connection = pyodbc.connect(
                PropertyUtil.get_property_string(),
                autocommit=False,
                timeout=5
            )

            return DBConnection.connection

        except pyodbc.Error as error:

            raise DatabaseError(
                "Unable to connect to SQL Server"
            ) from error

    @staticmethod
    @contextmanager
    def transaction():

        connection = DBConnection.get_connection()

        try:

            yield connection

            connection.commit()

        except Exception:

            connection.rollback()
            raise

        finally:

            connection.close()