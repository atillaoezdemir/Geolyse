from enum import StrEnum


class PageType(StrEnum):
    BLOG = "blog"
    NEWS = "news"
    GUIDE = "guide"

    SERVICE = "service"
    PRODUCT = "product"
    LOCATION = "location"

    CONTACT = "contact"
    ABOUT = "about"
    FAQ = "faq"
    LEGAL = "legal"

    CAREER = "career"
    PROFILE = "profile"
    EVENT = "event"
    PROGRAM = "program"
    DOCUMENT = "document"

    LISTING = "listing"
    SEARCH = "search"
    AUTH = "auth"
    CHECKOUT = "checkout"
    TECHNICAL = "technical"

    HOMEPAGE = "homepage"
    UNKNOWN = "unknown"