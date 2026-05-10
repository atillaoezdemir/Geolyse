import os
import re
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

import requests

from services.pipeline.src.flows.google_maps.data import GoogleMapsBusinessData

class GoogleMapsClientError(RuntimeError):
    pass


class GoogleMapsClient:
    """
    Fetches Google Maps business data using the official Google Places API.

    Flow:
    1. Try to extract a place_id from the Google Maps URL.
    2. If no place_id exists, extract a text query from the URL.
    3. Use Places Text Search to resolve the query to a place_id.
    4. Use Places Details to fetch rating, review count, address, website, phone.
    """

    BASE_URL = "https://places.googleapis.com/v1"

    DETAILS_FIELD_MASK = ",".join(
        [
            "id",
            "displayName",
            "formattedAddress",
            "rating",
            "userRatingCount",
            "websiteUri",
            "nationalPhoneNumber",
            "googleMapsUri",
            "businessStatus",
        ]
    )

    TEXT_SEARCH_FIELD_MASK = ",".join(
        [
            "places.id",
            "places.displayName",
            "places.formattedAddress",
            "places.rating",
            "places.userRatingCount",
            "places.websiteUri",
            "places.nationalPhoneNumber",
            "places.googleMapsUri",
            "places.businessStatus",
        ]
    )

    def __init__(
        self,
        api_key: str | None = None,
        timeout_seconds: int = 20,
    ) -> None:
        self.api_key = api_key or os.getenv("GOOGLE_MAPS_API_KEY")
        self.timeout_seconds = timeout_seconds

        if not self.api_key:
            raise GoogleMapsClientError(
                "Missing GOOGLE_MAPS_API_KEY environment variable."
            )

    def fetch_business_data(
        self,
        google_maps_url: str,
    ) -> GoogleMapsBusinessData:
        resolved_url = self._resolve_redirect_url(google_maps_url)

        place_id = (
            self._extract_place_id(resolved_url)
            or self._extract_place_id(google_maps_url)
        )

        if place_id is not None:
            place = self._fetch_place_details(place_id)

            return self._map_place_to_business_data(
                place=place,
                source_url=google_maps_url,
                resolved_url=resolved_url,
            )

        query = (
            self._extract_search_query(resolved_url)
            or self._extract_search_query(google_maps_url)
        )

        if query is None:
            raise GoogleMapsClientError(
                "Could not extract place_id or search query from Google Maps URL. "
                f"source_url={google_maps_url}, resolved_url={resolved_url}"
            )

        place = self._search_place_by_text(query)

        return self._map_place_to_business_data(
            place=place,
            source_url=google_maps_url,
            resolved_url=resolved_url,
        )

    def _resolve_redirect_url(
        self,
        google_maps_url: str,
    ) -> str:
        """
        Resolves shortened Google Maps URLs like:
        - https://maps.app.goo.gl/...
        - https://goo.gl/maps/...

        If resolving fails, returns the original URL.
        """
        try:
            response = requests.get(
                google_maps_url,
                timeout=self.timeout_seconds,
                allow_redirects=True,
            )
            return response.url
        except requests.RequestException:
            return google_maps_url

    def _extract_place_id(
        self,
        google_maps_url: str,
    ) -> str | None:
        """
        Extracts a Google place_id if it is directly available.

        Supported examples:
        - ?place_id=ChIJ...
        - URLs containing ChIJ...
        """
        parsed_url = urlparse(google_maps_url)
        query_params = parse_qs(parsed_url.query)

        place_id_values = query_params.get("place_id")
        if place_id_values and place_id_values[0].strip():
            return place_id_values[0].strip()

        match = re.search(r"(ChI[a-zA-Z0-9_-]+)", google_maps_url)
        if match:
            return match.group(1)

        return None

    def _extract_search_query(
        self,
        google_maps_url: str,
    ) -> str | None:
        """
        Extracts a usable text query from common Google Maps URL formats.

        Supported examples:
        - https://www.google.com/maps/search/?api=1&query=Some+Business
        - https://www.google.com/maps/place/Some+Business/@...
        - https://www.google.com/maps?q=Some+Business
        """
        parsed_url = urlparse(google_maps_url)
        query_params = parse_qs(parsed_url.query)

        for key in ("query", "q"):
            values = query_params.get(key)
            if values and values[0].strip():
                return values[0].strip()

        path = unquote(parsed_url.path)

        if "/maps/place/" in path:
            raw_place_name = path.split("/maps/place/", 1)[1].split("/", 1)[0]
            cleaned_place_name = self._clean_query(raw_place_name)

            if cleaned_place_name:
                return cleaned_place_name

        if "/maps/search/" in path:
            raw_search_query = path.split("/maps/search/", 1)[1].split("/", 1)[0]
            cleaned_search_query = self._clean_query(raw_search_query)

            if cleaned_search_query:
                return cleaned_search_query

        return None

    def _clean_query(
        self,
        raw_query: str,
    ) -> str:
        cleaned_query = raw_query.replace("+", " ").strip()
        cleaned_query = re.sub(r"\s+", " ", cleaned_query)
        return cleaned_query

    def _search_place_by_text(
        self,
        text_query: str,
    ) -> dict[str, Any]:
        url = f"{self.BASE_URL}/places:searchText"

        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": self.TEXT_SEARCH_FIELD_MASK,
        }

        payload = {
            "textQuery": text_query,
            "maxResultCount": 1,
        }

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=self.timeout_seconds,
        )

        self._raise_for_google_error(response)

        data = response.json()
        places = data.get("places", [])

        if not places:
            raise GoogleMapsClientError(
                f"No Google Places result found for query: {text_query}"
            )

        place = places[0]
        place_id = place.get("id")

        if not place_id:
            raise GoogleMapsClientError(
                f"Google Places Text Search result does not contain an id: {data}"
            )

        return self._fetch_place_details(place_id)

    def _fetch_place_details(
        self,
        place_id: str,
    ) -> dict[str, Any]:
        url = f"{self.BASE_URL}/places/{place_id}"

        headers = {
            "X-Goog-Api-Key": self.api_key,
            "X-Goog-FieldMask": self.DETAILS_FIELD_MASK,
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=self.timeout_seconds,
        )

        self._raise_for_google_error(response)

        return response.json()

    def _raise_for_google_error(
        self,
        response: requests.Response,
    ) -> None:
        if response.ok:
            return

        try:
            error_body = response.json()
        except ValueError:
            error_body = response.text

        raise GoogleMapsClientError(
            "Google Places API request failed. "
            f"status_code={response.status_code}, body={error_body}"
        )

    def _map_place_to_business_data(
        self,
        place: dict[str, Any],
        source_url: str,
        resolved_url: str,
    ) -> GoogleMapsBusinessData:
        display_name = place.get("displayName") or {}

        return GoogleMapsBusinessData(
            name=display_name.get("text"),
            address=place.get("formattedAddress"),
            rating=place.get("rating"),
            review_count=place.get("userRatingCount"),
            website_url=place.get("websiteUri"),
            phone_number=place.get("nationalPhoneNumber"),
            place_id=place.get("id"),
            raw_data={
                "provider": "google_places_api",
                "source_url": source_url,
                "resolved_url": resolved_url,
                "place_id": place.get("id"),
                "google_maps_uri": place.get("googleMapsUri"),
                "business_status": place.get("businessStatus"),
                "place": place,
            },
        )