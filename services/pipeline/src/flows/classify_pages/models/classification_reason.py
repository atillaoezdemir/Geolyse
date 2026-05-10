from enum import StrEnum


class ClassificationReason(StrEnum):
    # URL-based positive hints
    URL_BLOG_HINT = "url_blog_hint"
    URL_NEWS_HINT = "url_news_hint"
    URL_GUIDE_HINT = "url_guide_hint"

    URL_SERVICE_HINT = "url_service_hint"
    URL_PRODUCT_HINT = "url_product_hint"
    URL_LOCATION_HINT = "url_location_hint"

    URL_CONTACT_HINT = "url_contact_hint"
    URL_ABOUT_HINT = "url_about_hint"
    URL_FAQ_HINT = "url_faq_hint"
    URL_LEGAL_HINT = "url_legal_hint"

    URL_CAREER_HINT = "url_career_hint"
    URL_PROFILE_HINT = "url_profile_hint"
    URL_EVENT_HINT = "url_event_hint"
    URL_PROGRAM_HINT = "url_program_hint"
    URL_DOCUMENT_HINT = "url_document_hint"

    URL_LISTING_HINT = "url_listing_hint"
    URL_SEARCH_HINT = "url_search_hint"
    URL_AUTH_HINT = "url_auth_hint"
    URL_CHECKOUT_HINT = "url_checkout_hint"
    URL_TECHNICAL_HINT = "url_technical_hint"
    URL_HOMEPAGE_HINT = "url_homepage_hint"

    # Article / editorial structure
    OG_TYPE_ARTICLE = "og_type_article"

    HAS_ARTICLE_TAG = "has_article_tag"
    HAS_TIME_TAG = "has_time_tag"
    HAS_PUBLISH_DATE = "has_publish_date"
    HAS_AUTHOR_META = "has_author_meta"
    HAS_ARTICLE_CLASS_HINT = "has_article_class_hint"
    HAS_BREADCRUMB_BLOG_HINT = "has_breadcrumb_blog_hint"
    HAS_URL_DATE_PATTERN = "has_url_date_pattern"

    LONG_FORM_CONTENT = "long_form_content"
    MANY_HEADINGS = "many_headings"
    LOW_WORD_COUNT = "low_word_count"

    # JSON-LD / structured data
    HAS_JSONLD_BLOGPOSTING = "has_jsonld_blogposting"
    HAS_JSONLD_ARTICLE = "has_jsonld_article"
    HAS_JSONLD_NEWSARTICLE = "has_jsonld_newsarticle"
    HAS_JSONLD_ARTICLE_FIELDS = "has_jsonld_article_fields"

    HAS_FAQ_SCHEMA = "has_faq_schema"
    HAS_EVENT_SCHEMA = "has_event_schema"
    HAS_PERSON_SCHEMA = "has_person_schema"
    HAS_PRODUCT_SCHEMA = "has_product_schema"
    HAS_LOCAL_BUSINESS_SCHEMA = "has_local_business_schema"
    HAS_ORGANIZATION_SCHEMA = "has_organization_schema"
    HAS_BREADCRUMB_SCHEMA = "has_breadcrumb_schema"
    HAS_COURSE_SCHEMA = "has_course_schema"

    # Content-term based hints
    CONTENT_CONTACT_TERMS = "content_contact_terms"
    CONTENT_ABOUT_TERMS = "content_about_terms"
    CONTENT_FAQ_TERMS = "content_faq_terms"
    CONTENT_LEGAL_TERMS = "content_legal_terms"

    CONTENT_SERVICE_TERMS = "content_service_terms"
    CONTENT_PRODUCT_TERMS = "content_product_terms"
    CONTENT_LOCATION_TERMS = "content_location_terms"

    CONTENT_CAREER_TERMS = "content_career_terms"
    CONTENT_PROFILE_TERMS = "content_profile_terms"
    CONTENT_EVENT_TERMS = "content_event_terms"
    CONTENT_PROGRAM_TERMS = "content_program_terms"
    CONTENT_DOCUMENT_TERMS = "content_document_terms"

    # Negative / quality-control hints
    NEGATIVE_CONTENT_URL_HINT = "negative_content_url_hint"
    NEGATIVE_ARTICLE_URL_HINT = "negative_article_url_hint"
    TECHNICAL_FILE_EXTENSION = "technical_file_extension"
    INDEX_OR_LISTING_PAGE = "index_or_listing_page"