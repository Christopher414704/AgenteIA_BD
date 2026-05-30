# -*- coding: utf-8 -*-

import pyodbc

print("Drivers ODBC instalados:")
for driver in pyodbc.drivers():
    print("-", driver)
