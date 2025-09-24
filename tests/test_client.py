import json
from unittest.mock import Mock, patch
from django.test import TestCase, override_settings
import requests

from wagtail_muxvideos.client import MuxClient, MuxAPIError, get_mux_client


class MuxClientTestCase(TestCase):
    def setUp(self):
        self.token_id = 'test_token_id'
        self.token_secret = 'test_token_secret'

    def test_client_initialization(self):
        """Test client initialization with credentials"""
        client = MuxClient(self.token_id, self.token_secret)
        self.assertEqual(client.token_id, self.token_id)
        self.assertEqual(client.token_secret, self.token_secret)

    @override_settings(MUX_TOKEN_ID='test_id', MUX_TOKEN_SECRET='test_secret')
    def test_client_initialization_from_settings(self):
        """Test client initialization from Django settings"""
        client = MuxClient()
        self.assertEqual(client.token_id, 'test_id')
        self.assertEqual(client.token_secret, 'test_secret')

    def test_client_initialization_missing_credentials(self):
        """Test client initialization without credentials raises error"""
        with self.assertRaises(MuxAPIError):
            MuxClient()

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_successful_api_request(self, mock_request):
        """Test successful API request"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {'data': {'id': 'test-id'}}
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client._make_request('GET', '/test/endpoint')

        self.assertEqual(result, {'data': {'id': 'test-id'}})
        mock_request.assert_called_once()

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_api_request_with_http_error(self, mock_request):
        """Test API request with HTTP error"""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError()
        mock_response.json.return_value = {'error': {'message': 'Bad Request'}}
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)

        with self.assertRaises(MuxAPIError):
            client._make_request('GET', '/test/endpoint')

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_create_asset(self, mock_request):
        """Test creating an asset"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': {
                'id': 'test-asset-id',
                'status': 'waiting'
            }
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.create_asset('https://example.com/video.mp4', mp4_support='standard')

        expected_data = {
            'input': 'https://example.com/video.mp4',
            'mp4_support': 'standard'
        }

        mock_request.assert_called_once_with(
            'POST',
            'https://api.mux.com/video/v1/assets',
            json=expected_data
        )
        self.assertEqual(result['data']['id'], 'test-asset-id')

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_list_assets(self, mock_request):
        """Test listing assets"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': [
                {'id': 'asset-1', 'status': 'ready'},
                {'id': 'asset-2', 'status': 'preparing'}
            ]
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.list_assets(limit=10, page=2)

        mock_request.assert_called_once_with(
            'GET',
            'https://api.mux.com/video/v1/assets',
            params={'limit': 10, 'page': 2}
        )
        self.assertEqual(len(result['data']), 2)

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_get_asset(self, mock_request):
        """Test getting a specific asset"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': {
                'id': 'test-asset-id',
                'status': 'ready',
                'duration': 120.5
            }
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.get_asset('test-asset-id')

        mock_request.assert_called_once_with(
            'GET',
            'https://api.mux.com/video/v1/assets/test-asset-id'
        )
        self.assertEqual(result['data']['id'], 'test-asset-id')

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_update_asset(self, mock_request):
        """Test updating an asset"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': {
                'id': 'test-asset-id',
                'passthrough': 'updated-passthrough'
            }
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.update_asset('test-asset-id', passthrough='updated-passthrough')

        mock_request.assert_called_once_with(
            'PATCH',
            'https://api.mux.com/video/v1/assets/test-asset-id',
            json={'passthrough': 'updated-passthrough'}
        )

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_delete_asset(self, mock_request):
        """Test deleting an asset"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {}
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        client.delete_asset('test-asset-id')

        mock_request.assert_called_once_with(
            'DELETE',
            'https://api.mux.com/video/v1/assets/test-asset-id'
        )

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_create_playback_id(self, mock_request):
        """Test creating a playback ID"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': {
                'id': 'test-playback-id',
                'policy': 'public'
            }
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.create_playback_id('test-asset-id', policy='public')

        mock_request.assert_called_once_with(
            'POST',
            'https://api.mux.com/video/v1/assets/test-asset-id/playback-ids',
            json={'policy': 'public'}
        )
        self.assertEqual(result['data']['policy'], 'public')

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_create_asset_track(self, mock_request):
        """Test creating an asset track"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': {
                'id': 'test-track-id',
                'type': 'text'
            }
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.create_asset_track(
            'test-asset-id',
            'https://example.com/subtitles.vtt',
            'text',
            language_code='en'
        )

        expected_data = {
            'url': 'https://example.com/subtitles.vtt',
            'type': 'text',
            'language_code': 'en'
        }

        mock_request.assert_called_once_with(
            'POST',
            'https://api.mux.com/video/v1/assets/test-asset-id/tracks',
            json=expected_data
        )

    @patch('wagtail_muxvideos.client.requests.Session.request')
    def test_create_direct_upload(self, mock_request):
        """Test creating a direct upload"""
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            'data': {
                'id': 'test-upload-id',
                'url': 'https://storage.googleapis.com/mux-uploads/test-upload-id'
            }
        }
        mock_request.return_value = mock_response

        client = MuxClient(self.token_id, self.token_secret)
        result = client.create_direct_upload(
            timeout=3600,
            cors_origin='https://example.com'
        )

        expected_data = {
            'timeout': 3600,
            'cors_origin': 'https://example.com'
        }

        mock_request.assert_called_once_with(
            'POST',
            'https://api.mux.com/video/v1/uploads',
            json=expected_data
        )

    @override_settings(MUX_TOKEN_ID='test_id', MUX_TOKEN_SECRET='test_secret')
    def test_get_mux_client_function(self):
        """Test the get_mux_client helper function"""
        client = get_mux_client()
        self.assertIsInstance(client, MuxClient)
        self.assertEqual(client.token_id, 'test_id')
        self.assertEqual(client.token_secret, 'test_secret')