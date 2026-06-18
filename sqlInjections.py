from enum import StrEnum

class SQLINJECTION(StrEnum):
    SELECT = "select"
    UNION  = "union"   
    DROP   = "drop"
    DELETE = "delete"
    UPDATE = "update"
    ONEEQUAL = "1=1"
    SLEEP = "sleep()"
