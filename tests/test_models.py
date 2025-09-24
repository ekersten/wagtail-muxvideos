import json
from unittest.mock import patch, Mock
from django.test import TestCase, override_settings
from django.core.exceptions import ValidationError

from wagtail_muxvideos.models import MuxAsset, MuxPlaybackId, MuxAssetTrack, MuxDirectUpload
from wagtail_muxvideos.client import MuxAPIError


class MuxAssetTestCase(TestCase):
    def setUp(self):
        self.asset_data = {
            'title': 'Test Video',
            'description': 'A test video',
            'input_url': 'https://example.com/video.mp4',
        }

    def test_asset_creation(self):
        """Test basic asset creation"""
        asset = MuxAsset.objects.create(**self.asset_data)
        self.assertEqual(asset.title, 'Test Video')
        self.assertEqual(asset.status, 'waiting')
        self.assertEqual(asset.mp4_support, 'none')
        self.assertEqual(asset.master_access, 'none')
        self.assertFalse(asset.normalize_audio)

    def test_asset_str_representation(self):
        """Test string representation of asset"""
        asset = MuxAsset.objects.create(**self.asset_data)
        self.assertEqual(str(asset), 'Test Video')

        # Test with mux_asset_id but no title
        asset.title = ''
        asset.mux_asset_id = 'test-asset-id'
        self.assertEqual(str(asset), 'Mux Asset test-asset-id')

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_create_mux_asset_success(self, mock_get_client):
        """Test successful Mux asset creation"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.create_asset.return_value = {
            'data': {
                'id': 'test-asset-id',
                'status': 'waiting',
                'duration': 120.5,
                'aspect_ratio': '16:9',
            }
        }

        asset = MuxAsset(**self.asset_data)
        asset.save()

        self.assertEqual(asset.mux_asset_id, 'test-asset-id')
        self.assertEqual(asset.status, 'waiting')
        self.assertEqual(asset.duration, 120.5)
        self.assertEqual(asset.aspect_ratio, '16:9')

        mock_client.create_asset.assert_called_once_with(
            input='https://example.com/video.mp4',
            mp4_support='none',
            normalize_audio=False
        )

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_create_mux_asset_error(self, mock_get_client):
        """Test Mux asset creation with API error"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.create_asset.side_effect = MuxAPIError("API Error")

        asset = MuxAsset(**self.asset_data)
        asset.save()

        self.assertEqual(asset.status, 'errored')
        self.assertEqual(asset.mux_data, {'error': 'API Error'})

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_sync_with_mux(self, mock_get_client):
        """Test syncing asset data with Mux"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.get_asset.return_value = {
            'data': {
                'id': 'test-asset-id',
                'status': 'ready',
                'duration': 125.0,
                'aspect_ratio': '16:9',
            }
        }

        asset = MuxAsset.objects.create(
            mux_asset_id='test-asset-id',
            **self.asset_data
        )
        asset.sync_with_mux()

        self.assertEqual(asset.status, 'ready')
        self.assertEqual(asset.duration, 125.0)
        self.assertEqual(asset.aspect_ratio, '16:9')

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_delete_from_mux(self, mock_get_client):
        """Test deleting asset from Mux"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        asset = MuxAsset.objects.create(
            mux_asset_id='test-asset-id',
            **self.asset_data
        )

        result = asset.delete_from_mux()
        self.assertTrue(result)
        mock_client.delete_asset.assert_called_once_with('test-asset-id')

    def test_get_playback_ids(self):
        """Test getting playback IDs from mux_data"""
        asset = MuxAsset.objects.create(**self.asset_data)
        asset.mux_data = {
            'playback_ids': [
                {'id': 'public-id', 'policy': 'public'},
                {'id': 'signed-id', 'policy': 'signed'},
            ]
        }

        playback_ids = asset.get_playback_ids()
        self.assertEqual(len(playback_ids), 2)
        self.assertEqual(asset.get_public_playback_id(), 'public-id')
        self.assertEqual(asset.get_signed_playback_id(), 'signed-id')


class MuxPlaybackIdTestCase(TestCase):
    def setUp(self):
        self.asset = MuxAsset.objects.create(
            title='Test Video',
            mux_asset_id='test-asset-id'
        )

    def test_playback_id_creation(self):
        """Test basic playback ID creation"""
        playback_id = MuxPlaybackId.objects.create(
            asset=self.asset,
            mux_playback_id='test-playback-id',
            policy='public'
        )

        self.assertEqual(playback_id.asset, self.asset)
        self.assertEqual(playback_id.mux_playback_id, 'test-playback-id')
        self.assertEqual(playback_id.policy, 'public')

    def test_playback_id_str_representation(self):
        """Test string representation of playback ID"""
        playback_id = MuxPlaybackId.objects.create(
            asset=self.asset,
            mux_playback_id='test-playback-id',
            policy='public'
        )

        expected = 'Test Video - public (test-playback-id)'
        self.assertEqual(str(playback_id), expected)

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_delete_from_mux(self, mock_get_client):
        """Test deleting playback ID from Mux"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        playback_id = MuxPlaybackId.objects.create(
            asset=self.asset,
            mux_playback_id='test-playback-id',
            policy='public'
        )

        result = playback_id.delete_from_mux()
        self.assertTrue(result)
        mock_client.delete_playback_id.assert_called_once_with(
            'test-asset-id', 'test-playback-id'
        )


class MuxAssetTrackTestCase(TestCase):
    def setUp(self):
        self.asset = MuxAsset.objects.create(
            title='Test Video',
            mux_asset_id='test-asset-id'
        )

    def test_track_creation(self):
        """Test basic track creation"""
        track = MuxAssetTrack.objects.create(
            asset=self.asset,
            mux_track_id='test-track-id',
            type='text',
            url='https://example.com/subtitles.vtt',
            language_code='en'
        )

        self.assertEqual(track.asset, self.asset)
        self.assertEqual(track.type, 'text')
        self.assertEqual(track.language_code, 'en')

    def test_track_str_representation(self):
        """Test string representation of track"""
        track = MuxAssetTrack.objects.create(
            asset=self.asset,
            mux_track_id='test-track-id',
            type='text',
            url='https://example.com/subtitles.vtt'
        )

        expected = 'Test Video - text track'
        self.assertEqual(str(track), expected)

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_delete_from_mux(self, mock_get_client):
        """Test deleting track from Mux"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        track = MuxAssetTrack.objects.create(
            asset=self.asset,
            mux_track_id='test-track-id',
            type='text',
            url='https://example.com/subtitles.vtt'
        )

        result = track.delete_from_mux()
        self.assertTrue(result)
        mock_client.delete_asset_track.assert_called_once_with(
            'test-asset-id', 'test-track-id'
        )


class MuxDirectUploadTestCase(TestCase):
    def test_direct_upload_creation(self):
        """Test basic direct upload creation"""
        upload = MuxDirectUpload.objects.create(
            mux_upload_id='test-upload-id',
            url='https://storage.googleapis.com/mux-uploads/test-upload-id',
            timeout=3600,
            cors_origin='https://example.com'
        )

        self.assertEqual(upload.mux_upload_id, 'test-upload-id')
        self.assertEqual(upload.status, 'waiting')
        self.assertEqual(upload.timeout, 3600)
        self.assertEqual(upload.cors_origin, 'https://example.com')

    def test_direct_upload_str_representation(self):
        """Test string representation of direct upload"""
        upload = MuxDirectUpload.objects.create(
            mux_upload_id='test-upload-id',
            url='https://storage.googleapis.com/mux-uploads/test-upload-id'
        )

        expected = 'Upload test-upload-id (waiting)'
        self.assertEqual(str(upload), expected)

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_cancel_upload(self, mock_get_client):
        """Test cancelling a direct upload"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        upload = MuxDirectUpload.objects.create(
            mux_upload_id='test-upload-id',
            url='https://storage.googleapis.com/mux-uploads/test-upload-id'
        )

        result = upload.cancel_upload()
        self.assertTrue(result)
        self.assertEqual(upload.status, 'cancelled')
        mock_client.cancel_direct_upload.assert_called_once_with('test-upload-id')

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_sync_with_mux_asset_created(self, mock_get_client):
        """Test syncing direct upload when asset is created"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.get_direct_upload.return_value = {
            'data': {
                'id': 'test-upload-id',
                'status': 'asset_created',
                'asset_id': 'test-asset-id',
            }
        }

        upload = MuxDirectUpload.objects.create(
            mux_upload_id='test-upload-id',
            url='https://storage.googleapis.com/mux-uploads/test-upload-id'
        )

        upload.sync_with_mux()

        self.assertEqual(upload.status, 'asset_created')
        self.assertIsNotNone(upload.asset)
        self.assertEqual(upload.asset.mux_asset_id, 'test-asset-id')