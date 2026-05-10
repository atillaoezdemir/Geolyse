from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ParsedPage:
    url: str
    title: str | None
    text_content: str

    h1_count: int
    h2_count: int
    h3_count: int
    word_count: int

    og_type: str | None
    jsonld_types: list[str]

    has_article_tag: bool
    has_time_tag: bool
    has_publish_date: bool
    has_author_meta: bool
    has_article_class_hint: bool
    has_breadcrumb_blog_hint: bool
    has_jsonld_article_fields: bool

    has_faq_schema: bool
    has_event_schema: bool
    has_person_schema: bool
    has_product_schema: bool
    has_local_business_schema: bool
    has_organization_schema: bool
    has_breadcrumb_schema: bool
    has_course_schema: bool

    has_contact_terms: bool
    has_about_terms: bool
    has_faq_terms: bool
    has_legal_terms: bool

    has_service_terms: bool
    has_product_terms: bool
    has_location_terms: bool

    has_career_terms: bool
    has_profile_terms: bool
    has_event_terms: bool
    has_program_terms: bool
    has_document_terms: bool