from unittest.mock import Mock, patch
from django.test import TestCase
from django.core.exceptions import ValidationError

from wagtail_muxvideos.models import MuxAsset, MuxPlaybackId, MuxAssetTrack, MuxDirectUpload
from wagtail_muxvideos.forms import (
    MuxAssetForm, MuxPlaybackIdForm, MuxAssetTrackForm,
    MuxDirectUploadForm, AssetSyncForm, AssetUpdateForm
)
from wagtail_muxvideos.client import MuxAPIError


class MuxAssetFormTestCase(TestCase):
    def setUp(self):
        self.form_data = {
            'title': 'Test Video',
            'description': 'A test video',
            'input_url': 'https://example.com/video.mp4',
            'mp4_support': 'standard',
            'master_access': 'none',
            'normalize_audio': False,
        }

    def test_valid_form(self):
        """Test form with valid data"""
        form = MuxAssetForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_required_title(self):
        """Test that title is required"""
        form_data = self.form_data.copy()
        form_data['title'] = ''
        form = MuxAssetForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_invalid_url_scheme(self):
        """Test validation of URL scheme"""
        form_data = self.form_data.copy()
        form_data['input_url'] = 'ftp://example.com/video.mp4'
        form = MuxAssetForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('input_url', form.errors)

    def test_valid_url_schemes(self):
        """Test valid URL schemes"""
        valid_urls = [
            'https://example.com/video.mp4',
            'http://example.com/video.mp4',
            's3://bucket/video.mp4',
            'gs://bucket/video.mp4',
        ]

        for url in valid_urls:
            form_data = self.form_data.copy()
            form_data['input_url'] = url
            form = MuxAssetForm(data=form_data)
            self.assertTrue(form.is_valid(), f"URL {url} should be valid")

    @patch('wagtail_muxvideos.models.MuxAsset.save')
    def test_form_save_with_error(self, mock_save):
        """Test form save with Mux error"""
        mock_save.side_effect = Exception("Mux API error")
        form = MuxAssetForm(data=self.form_data)
        self.assertTrue(form.is_valid())

        with self.assertRaises(ValidationError):
            form.save()


class MuxPlaybackIdFormTestCase(TestCase):
    def setUp(self):
        self.asset = MuxAsset.objects.create(
            title='Test Video',
            mux_asset_id='test-asset-id'
        )

    def test_valid_form(self):
        """Test form with valid data"""
        form = MuxPlaybackIdForm(data={'policy': 'public'}, asset=self.asset)
        self.assertTrue(form.is_valid())

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_form_save_success(self, mock_get_client):
        """Test successful form save"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.create_playback_id.return_value = {
            'data': {'id': 'test-playback-id'}
        }

        form = MuxPlaybackIdForm(data={'policy': 'public'}, asset=self.asset)
        self.assertTrue(form.is_valid())

        playback_id = form.save()
        self.assertEqual(playback_id.asset, self.asset)
        self.assertEqual(playback_id.policy, 'public')
        self.assertEqual(playback_id.mux_playback_id, 'test-playback-id')

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_form_save_with_api_error(self, mock_get_client):
        """Test form save with API error"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.create_playback_id.side_effect = MuxAPIError("API Error")

        form = MuxPlaybackIdForm(data={'policy': 'public'}, asset=self.asset)
        self.assertTrue(form.is_valid())

        with self.assertRaises(ValidationError):
            form.save()


class MuxAssetTrackFormTestCase(TestCase):
    def setUp(self):
        self.asset = MuxAsset.objects.create(
            title='Test Video',
            mux_asset_id='test-asset-id'
        )
        self.form_data = {
            'type': 'text',
            'url': 'https://example.com/subtitles.vtt',
            'name': 'English Subtitles',
            'language_code': 'en',
            'closed_captions': False,
        }

    def test_valid_form(self):
        """Test form with valid data"""
        form = MuxAssetTrackForm(data=self.form_data, asset=self.asset)
        self.assertTrue(form.is_valid())

    def test_text_track_requires_language_code(self):
        """Test that text tracks require language code"""
        form_data = self.form_data.copy()
        form_data['language_code'] = ''
        form = MuxAssetTrackForm(data=form_data, asset=self.asset)
        self.assertFalse(form.is_valid())
        self.assertIn('language_code', form.errors)

    def test_closed_captions_only_for_text_tracks(self):
        """Test that closed captions can only be enabled for text tracks"""
        form_data = self.form_data.copy()
        form_data['type'] = 'audio'
        form_data['closed_captions'] = True
        form = MuxAssetTrackForm(data=form_data, asset=self.asset)
        self.assertFalse(form.is_valid())
        self.assertIn('closed_captions', form.errors)

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_form_save_success(self, mock_get_client):
        """Test successful form save"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.create_asset_track.return_value = {
            'data': {'id': 'test-track-id'}
        }

        form = MuxAssetTrackForm(data=self.form_data, asset=self.asset)
        self.assertTrue(form.is_valid())

        track = form.save()
        self.assertEqual(track.asset, self.asset)
        self.assertEqual(track.type, 'text')
        self.assertEqual(track.mux_track_id, 'test-track-id')


class MuxDirectUploadFormTestCase(TestCase):
    def setUp(self):
        self.form_data = {
            'timeout': 3600,
            'cors_origin': 'https://example.com',
        }

    def test_valid_form(self):
        """Test form with valid data"""
        form = MuxDirectUploadForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_form_save_success(self, mock_get_client):
        """Test successful form save"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client
        mock_client.create_direct_upload.return_value = {
            'data': {
                'id': 'test-upload-id',
                'url': 'https://storage.googleapis.com/mux-uploads/test-upload-id'
            }
        }

        form = MuxDirectUploadForm(data=self.form_data)
        self.assertTrue(form.is_valid())

        upload = form.save()
        self.assertEqual(upload.mux_upload_id, 'test-upload-id')
        self.assertEqual(upload.url, 'https://storage.googleapis.com/mux-uploads/test-upload-id')


class AssetUpdateFormTestCase(TestCase):
    def setUp(self):
        self.asset = MuxAsset.objects.create(
            title='Test Video',
            mux_asset_id='test-asset-id'
        )

    def test_valid_form(self):
        """Test form with valid data"""
        form = AssetUpdateForm(
            data={'mp4_support': 'standard', 'master_access': 'temporary'},
            instance=self.asset
        )
        self.assertTrue(form.is_valid())

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_form_save_with_mp4_support_change(self, mock_get_client):
        """Test form save when MP4 support changes"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        form = AssetUpdateForm(
            data={'mp4_support': 'standard', 'master_access': 'none'},
            instance=self.asset
        )
        self.assertTrue(form.is_valid())

        # Mark mp4_support as changed
        form.changed_data = ['mp4_support']

        form.save()
        mock_client.update_mp4_support.assert_called_once_with(
            'test-asset-id', 'standard'
        )

    @patch('wagtail_muxvideos.client.get_mux_client')
    def test_form_save_with_master_access_change(self, mock_get_client):
        """Test form save when master access changes"""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        form = AssetUpdateForm(
            data={'mp4_support': 'none', 'master_access': 'temporary'},
            instance=self.asset
        )
        self.assertTrue(form.is_valid())

        # Mark master_access as changed
        form.changed_data = ['master_access']

        form.save()
        mock_client.update_master_access.assert_called_once_with(
            'test-asset-id', 'temporary'
        )