import base64
import json
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin

import requests
from django.conf import settings


class MuxAPIError(Exception):
    pass


class MuxClient:
    BASE_URL = "https://api.mux.com"

    def __init__(self, token_id: Optional[str] = None, token_secret: Optional[str] = None):
        self.token_id = token_id or getattr(settings, 'MUX_TOKEN_ID', None)
        self.token_secret = token_secret or getattr(settings, 'MUX_TOKEN_SECRET', None)

        if not self.token_id or not self.token_secret:
            raise MuxAPIError("Mux token ID and secret are required")

        self.session = requests.Session()
        self._setup_auth()

    def _setup_auth(self):
        credentials = f"{self.token_id}:{self.token_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        self.session.headers.update({
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        })

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        url = urljoin(self.BASE_URL, endpoint)

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    raise MuxAPIError(f"Mux API error: {error_data}")
                except (ValueError, KeyError):
                    raise MuxAPIError(f"Mux API error: {e.response.text}")
            raise MuxAPIError(f"Request failed: {str(e)}")

    # Asset CRUD operations
    def create_asset(self, input_url: str, **kwargs) -> Dict[str, Any]:
        data = {
            "input": input_url,
            **kwargs
        }
        return self._make_request('POST', '/video/v1/assets', json=data)

    def list_assets(self, limit: int = 25, page: int = 1, **kwargs) -> Dict[str, Any]:
        params = {
            'limit': limit,
            'page': page,
            **kwargs
        }
        return self._make_request('GET', '/video/v1/assets', params=params)

    def get_asset(self, asset_id: str) -> Dict[str, Any]:
        return self._make_request('GET', f'/video/v1/assets/{asset_id}')

    def update_asset(self, asset_id: str, **kwargs) -> Dict[str, Any]:
        return self._make_request('PATCH', f'/video/v1/assets/{asset_id}', json=kwargs)

    def delete_asset(self, asset_id: str) -> None:
        self._make_request('DELETE', f'/video/v1/assets/{asset_id}')

    # Asset input info
    def get_asset_input_info(self, asset_id: str) -> Dict[str, Any]:
        return self._make_request('GET', f'/video/v1/assets/{asset_id}/input-info')

    # Playback ID operations
    def create_playback_id(self, asset_id: str, policy: str = "public", **kwargs) -> Dict[str, Any]:
        data = {
            "policy": policy,
            **kwargs
        }
        return self._make_request('POST', f'/video/v1/assets/{asset_id}/playback-ids', json=data)

    def get_playback_id(self, asset_id: str, playback_id: str) -> Dict[str, Any]:
        return self._make_request('GET', f'/video/v1/assets/{asset_id}/playback-ids/{playback_id}')

    def delete_playback_id(self, asset_id: str, playback_id: str) -> None:
        self._make_request('DELETE', f'/video/v1/assets/{asset_id}/playback-ids/{playback_id}')

    # Asset track operations
    def create_asset_track(self, asset_id: str, url: str, type_: str, **kwargs) -> Dict[str, Any]:
        data = {
            "url": url,
            "type": type_,
            **kwargs
        }
        return self._make_request('POST', f'/video/v1/assets/{asset_id}/tracks', json=data)

    def delete_asset_track(self, asset_id: str, track_id: str) -> None:
        self._make_request('DELETE', f'/video/v1/assets/{asset_id}/tracks/{track_id}')

    # MP4 support operations
    def update_mp4_support(self, asset_id: str, mp4_support: str) -> Dict[str, Any]:
        data = {"mp4_support": mp4_support}
        return self._make_request('PUT', f'/video/v1/assets/{asset_id}/mp4-support', json=data)

    # Master access operations
    def update_master_access(self, asset_id: str, master_access: str) -> Dict[str, Any]:
        data = {"master_access": master_access}
        return self._make_request('PUT', f'/video/v1/assets/{asset_id}/master-access', json=data)

    # Direct upload operations
    def create_direct_upload(self, **kwargs) -> Dict[str, Any]:
        return self._make_request('POST', '/video/v1/uploads', json=kwargs)

    def get_direct_upload(self, upload_id: str) -> Dict[str, Any]:
        return self._make_request('GET', f'/video/v1/uploads/{upload_id}')

    def cancel_direct_upload(self, upload_id: str) -> Dict[str, Any]:
        return self._make_request('PUT', f'/video/v1/uploads/{upload_id}/cancel')


def get_mux_client() -> MuxClient:
    return MuxClient()