import sqlite3, unittest
from database.build import SCHEMA
class DatabaseTests(unittest.TestCase):
    def test_schema(self):
        with sqlite3.connect(':memory:') as d:
            d.executescript(SCHEMA)
            self.assertEqual(d.execute('PRAGMA integrity_check').fetchone(),('ok',))
            self.assertEqual(d.execute('PRAGMA foreign_key_check').fetchall(),[])
            with self.assertRaises(sqlite3.IntegrityError):
                d.execute("INSERT INTO source_file VALUES (999,'x','sha',1)")
    def test_injection_constraints(self):
        with sqlite3.connect(':memory:') as d:
            d.executescript(SCHEMA)
            d.execute("INSERT INTO experiment VALUES (1,'example','SYNTHETIC',1,'sha','url')")
            with self.assertRaises(sqlite3.IntegrityError):
                d.execute('INSERT INTO injection VALUES (1,2,5,4,1,0,1)')
