"""Exercise the app's pool factory without running Streamlit's page body."""
import ast
import unittest
from pathlib import Path
from unittest.mock import patch

import mysql.connector.pooling


class PoolNameTest(unittest.TestCase):
    def test_long_hosted_identifiers_use_short_explicit_pool_name(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / "app.py").read_text())
        factory = next(node for node in tree.body
                       if isinstance(node, ast.FunctionDef) and node.name == "get_db_pool")
        factory.decorator_list = []
        module = ast.fix_missing_locations(ast.Module(body=[factory], type_ignores=[]))
        settings = {
            "host": "long-hosted-database-" + "a" * 60 + ".example.com",
            "port": 3306,
            "user": "library_user_" + "b" * 40,
            "database": "library_database_" + "c" * 40,
        }
        self.assertGreater(
            len(mysql.connector.pooling.generate_pool_name(**settings)),
            mysql.connector.pooling.CNX_POOL_MAXNAMESIZE,
        )
        namespace = {"mysql": mysql, "db_config": lambda: settings.copy()}
        exec(compile(module, "app.py", "exec"), namespace)

        # Preserve the real constructor's name validation. Stub only configuration
        # and socket creation, so the test needs no hosted credentials or network.
        pool_class = mysql.connector.pooling.MySQLConnectionPool
        with patch.object(pool_class, "set_config") as configure:
            with patch.object(pool_class, "add_connection"):
                pool = namespace["get_db_pool"]()
        self.assertEqual(pool.pool_name, "library_os")
        self.assertEqual(pool.pool_size, 8)
        configure.assert_called_once_with(**settings)


if __name__ == "__main__":
    unittest.main()
