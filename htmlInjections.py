from enum import StrEnum

class HTMLINJECTION(StrEnum):
    SCRIPT_TAG = "<script"
    IFRAME_TAG = "<iframe"
    ON_ERROR = "onerror="
    ON_CLICK = "onclick="
    JAVASCRIPT_URI = "javascript:"