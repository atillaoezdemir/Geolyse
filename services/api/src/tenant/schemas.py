from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from packages.core.db.models.Tenant import Tenant


class TenantCreateRequestDto(BaseModel):
    name: str = Field(min_length=1, examples=["Zahnarzt Müller"])
    slug: str = Field(min_length=1, examples=["zahnarzt-mueller"])

    company_name: str | None = Field(default=None, examples=["Zahnarzt Müller GmbH"])
    first_name: str | None = Field(default=None, examples=["Max"])
    last_name: str | None = Field(default=None, examples=["Müller"])
    email: str | None = Field(default=None, examples=["info@zahnarzt-mueller.de"])
    phone: str | None = Field(default=None, examples=["+49 931 123456"])
    website_url: str | None = Field(default=None, examples=["https://www.zahnarzt-mueller.de"])

    street: str | None = Field(default=None, examples=["Musterstraße"])
    house_number: str | None = Field(default=None, examples=["12"])
    postal_code: str | None = Field(default=None, examples=["97070"])
    city: str | None = Field(default=None, examples=["Würzburg"])
    state: str | None = Field(default=None, examples=["Bayern"])
    country: str | None = Field(default="Germany", examples=["Germany"])

    language: str | None = Field(default="de", examples=["de"])
    industry: str | None = Field(default=None, examples=["Healthcare"])
    business_category: str | None = Field(default=None, examples=["Dentist"])


class TenantResponseDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str

    company_name: str | None
    first_name: str | None
    last_name: str | None
    email: str | None
    phone: str | None
    website_url: str | None

    street: str | None
    house_number: str | None
    postal_code: str | None
    city: str | None
    state: str | None
    country: str | None

    language: str | None
    industry: str | None
    business_category: str | None
    is_active: bool

    @classmethod
    def from_entity(cls, tenant: Tenant) -> "TenantResponseDto":
        return cls(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            company_name=tenant.company_name,
            first_name=tenant.first_name,
            last_name=tenant.last_name,
            email=tenant.email,
            phone=tenant.phone,
            website_url=tenant.website_url,
            street=tenant.street,
            house_number=tenant.house_number,
            postal_code=tenant.postal_code,
            city=tenant.city,
            state=tenant.state,
            country=tenant.country,
            language=tenant.language,
            industry=tenant.industry,
            business_category=tenant.business_category,
            is_active=tenant.is_active,
        )


class TenantDeleteResponseDto(BaseModel):
    id: UUID
    deleted: bool