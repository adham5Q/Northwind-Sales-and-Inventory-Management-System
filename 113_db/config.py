# ==========================================
# NORTHWIND PROJECT CONFIGURATION
# ==========================================

APP_NAME = "NORTHWIND SALES AND INVENTORY MANAGEMENT SYSTEM"

APP_VERSION = "1.0.0"

DATABASE_NAME = "instnwnd_131"

SERVER_NAME = r".\SQLEXPRESS"

DRIVER_NAME = "ODBC Driver 17 for SQL Server"


# Database Connection Settings

CONNECTION_STRING = (
    f"DRIVER={{{DRIVER_NAME}}};"
    f"SERVER={SERVER_NAME};"
    f"DATABASE={DATABASE_NAME};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)


# Application Settings

LOW_STOCK_LIMIT = 10

DEFAULT_CURRENCY = "USD"

DATE_FORMAT = "%Y-%m-%d"

DEBUG_MODE = True