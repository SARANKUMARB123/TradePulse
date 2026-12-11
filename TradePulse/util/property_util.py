from configparser import ConfigParser
from pathlib import Path


class PropertyUtil:

    @staticmethod
    def get_property_string():

        path = (
            Path(__file__).resolve().parent.parent
            / "config.ini"
        )

        config = ConfigParser(interpolation=None)

        if not config.read(path):
            raise FileNotFoundError(
                "config.ini not found"
            )

        db = config["database"]

        def escape(value):
            return "{" + value.replace("}", "}}") + "}"

        server = db["hostname"]

        if db.get("port"):
            server += "," + db["port"]

        parts = [
            "DRIVER=" + escape(db["driver"]),
            "SERVER=" + escape(server),
            "DATABASE=" + escape(db["database"]),
            "Encrypt=yes",
            "TrustServerCertificate="
            + db.get("trust_server_certificate", "no")
        ]

        if db.getboolean("trusted_connection"):

            parts.append("Trusted_Connection=yes")

        else:

            parts.append(
                "UID=" + escape(db["username"])
            )

            parts.append(
                "PWD=" + escape(db["password"])
            )

        return ";".join(parts) + ";"