"""Regression coverage for short-lived hosted database connections."""
import ast
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import mysql.connector


def load_database_functions():
    tree = ast.parse((Path(__file__).resolve().parents[1] / "app.py").read_text())
    names = {"get_db_connection", "query", "execute_transaction"}
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
    for node in functions:
        node.decorator_list = []
    module = ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    namespace = {"mysql": mysql, "pd": Mock()}
    exec(compile(module, "app.py", "exec"), namespace)
    return namespace


class DatabaseConnectionTest(unittest.TestCase):
    def setUp(self):
        self.namespace = load_database_functions()

    def test_long_hosted_settings_open_one_direct_connection(self):
        config = {"host": "a" * 80 + ".example.com", "user": "b" * 40,
                  "database": "c" * 40, "port": 3306}
        self.namespace["db_config"] = lambda: config.copy()
        with patch("mysql.connector.connect") as connect:
            connection = self.namespace["get_db_connection"]()
        connect.assert_called_once_with(**config)
        self.assertIs(connection, connect.return_value)

    def test_read_failure_closes_connection(self):
        connection = Mock()
        self.namespace["get_db_connection"] = lambda: connection
        self.namespace["pd"].read_sql.side_effect = mysql.connector.Error("read failed")
        with self.assertRaises(mysql.connector.Error):
            self.namespace["query"]("SELECT 1")
        connection.close.assert_called_once()

    def test_cursor_creation_failure_closes_connection(self):
        connection = Mock()
        connection.cursor.side_effect = mysql.connector.Error("cursor failed")
        self.namespace["get_db_connection"] = lambda: connection
        with self.assertRaises(mysql.connector.Error):
            self.namespace["execute_transaction"](Mock())
        connection.rollback.assert_called_once()
        connection.close.assert_called_once()

    def test_commit_invalidates_reads_and_closes_connection(self):
        connection = Mock()
        self.namespace["get_db_connection"] = lambda: connection
        self.namespace["query"] = Mock()
        result = self.namespace["execute_transaction"](lambda cursor: 42)
        self.assertEqual(result, 42)
        connection.commit.assert_called_once()
        self.namespace["query"].clear.assert_called_once()
        connection.cursor.return_value.close.assert_called_once()
        connection.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
