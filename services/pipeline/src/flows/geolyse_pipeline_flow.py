from prefect import flow

from flows.domain_sample_classification_flow import domain_sample_classification_flow
from flows.sitemap_flow import sitemap_flow


DEFAULT_SITEMAP_URL = "https://www.uni-wuerzburg.de/sitemap.xml"
DEFAULT_DOMAIN = "www.uni-wuerzburg.de"
DEFAULT_CLASSIFICATION_LIMIT = 200


@flow(name="geolyse-pipeline-flow")
def geolyse_pipeline_flow(
    sitemap_url: str = DEFAULT_SITEMAP_URL,
    domain: str = DEFAULT_DOMAIN,
    classification_limit: int = DEFAULT_CLASSIFICATION_LIMIT,
) -> None:
    sitemap_flow(sitemap_url=sitemap_url)

    domain_sample_classification_flow(
        domain=domain,
        limit=classification_limit,
    )


if __name__ == "__main__":
    geolyse_pipeline_flow()