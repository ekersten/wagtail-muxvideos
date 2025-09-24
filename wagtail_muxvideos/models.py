import json
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.search import index

from .client import get_mux_client, MuxAPIError


class MuxAsset(index.Indexed, models.Model):
    STATUS_CHOICES = [
        ('waiting', 'Waiting'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('errored', 'Errored'),
    ]

    POLICY_CHOICES = [
        ('public', 'Public'),
        ('signed', 'Signed'),
    ]

    MP4_SUPPORT_CHOICES = [
        ('none', 'None'),
        ('standard', 'Standard'),
        ('capped-1080p', 'Capped 1080p'),
    ]

    MASTER_ACCESS_CHOICES = [
        ('none', 'None'),
        ('temporary', 'Temporary'),
    ]

    # Basic asset info
    title = models.CharField(max_length=255, help_text="Display title for the video")
    description = models.TextField(blank=True, help_text="Description of the video")

    # Mux-specific fields
    mux_asset_id = models.CharField(max_length=255, unique=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')

    # Upload info
    input_url = models.URLField(blank=True, help_text="URL of the video file to upload")

    # Asset properties
    duration = models.FloatField(null=True, blank=True, help_text="Duration in seconds")
    aspect_ratio = models.CharField(max_length=20, blank=True)

    # Settings
    mp4_support = models.CharField(
        max_length=20,
        choices=MP4_SUPPORT_CHOICES,
        default='none',
        help_text="MP4 support level"
    )

    master_access = models.CharField(
        max_length=20,
        choices=MASTER_ACCESS_CHOICES,
        default='none',
        help_text="Master access level"
    )

    normalize_audio = models.BooleanField(
        default=False,
        help_text="Normalize audio levels"
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # JSON fields for storing full Mux data
    mux_data = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Mux Asset"
        verbose_name_plural = "Mux Assets"
        ordering = ['-created_at']

    search_fields = [
        index.SearchField('title'),
        index.SearchField('description'),
        index.FilterField('status'),
        index.FilterField('created_at'),
    ]

    panels = [
        MultiFieldPanel([
            FieldPanel('title'),
            FieldPanel('description'),
        ], heading='Basic Information'),

        MultiFieldPanel([
            FieldPanel('input_url'),
        ], heading='Upload'),

        MultiFieldPanel([
            FieldPanel('mp4_support'),
            FieldPanel('master_access'),
            FieldPanel('normalize_audio'),
        ], heading='Settings'),

        MultiFieldPanel([
            FieldPanel('status'),
            FieldPanel('mux_asset_id'),
            FieldPanel('duration'),
            FieldPanel('aspect_ratio'),
        ], heading='Mux Information', classname='collapsed'),
    ]

    def __str__(self):
        return self.title or f"Mux Asset {self.mux_asset_id or self.pk}"

    def save(self, *args, **kwargs):
        if not self.mux_asset_id and self.input_url:
            self.create_mux_asset()
        elif self.mux_asset_id:
            self.sync_with_mux()

        super().save(*args, **kwargs)

    def create_mux_asset(self):
        client = get_mux_client()

        asset_data = {
            'input': self.input_url,
            'mp4_support': self.mp4_support,
            'normalize_audio': self.normalize_audio,
        }

        if self.master_access != 'none':
            asset_data['master_access'] = self.master_access

        try:
            response = client.create_asset(**asset_data)
            asset = response.get('data', {})

            self.mux_asset_id = asset.get('id', '')
            self.status = asset.get('status', 'waiting')
            self.mux_data = asset

            self._update_from_mux_data(asset)

        except MuxAPIError as e:
            self.status = 'errored'
            self.mux_data = {'error': str(e)}

    def sync_with_mux(self):
        if not self.mux_asset_id:
            return

        client = get_mux_client()

        try:
            response = client.get_asset(self.mux_asset_id)
            asset = response.get('data', {})

            self.status = asset.get('status', self.status)
            self.mux_data = asset

            self._update_from_mux_data(asset)

        except MuxAPIError as e:
            self.mux_data = {'error': str(e)}

    def _update_from_mux_data(self, asset_data):
        if 'duration' in asset_data and asset_data['duration']:
            self.duration = asset_data['duration']

        if 'aspect_ratio' in asset_data and asset_data['aspect_ratio']:
            self.aspect_ratio = asset_data['aspect_ratio']

    def delete_from_mux(self):
        if not self.mux_asset_id:
            return False

        client = get_mux_client()

        try:
            client.delete_asset(self.mux_asset_id)
            return True
        except MuxAPIError:
            return False

    def get_playback_ids(self):
        if not self.mux_data:
            return []
        return self.mux_data.get('playback_ids', [])

    def get_public_playback_id(self):
        for playback_id in self.get_playback_ids():
            if playback_id.get('policy') == 'public':
                return playback_id.get('id')
        return None

    def get_signed_playback_id(self):
        for playback_id in self.get_playback_ids():
            if playback_id.get('policy') == 'signed':
                return playback_id.get('id')
        return None


class MuxPlaybackId(models.Model):
    POLICY_CHOICES = [
        ('public', 'Public'),
        ('signed', 'Signed'),
    ]

    asset = models.ForeignKey(
        MuxAsset,
        on_delete=models.CASCADE,
        related_name='playback_ids'
    )
    mux_playback_id = models.CharField(max_length=255)
    policy = models.CharField(max_length=10, choices=POLICY_CHOICES, default='public')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mux Playback ID"
        verbose_name_plural = "Mux Playback IDs"
        unique_together = ['asset', 'mux_playback_id']

    def __str__(self):
        return f"{self.asset.title} - {self.policy} ({self.mux_playback_id})"

    def delete_from_mux(self):
        if not self.asset.mux_asset_id or not self.mux_playback_id:
            return False

        client = get_mux_client()

        try:
            client.delete_playback_id(self.asset.mux_asset_id, self.mux_playback_id)
            return True
        except MuxAPIError:
            return False


class MuxAssetTrack(models.Model):
    TYPE_CHOICES = [
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('text', 'Text'),
    ]

    asset = models.ForeignKey(
        MuxAsset,
        on_delete=models.CASCADE,
        related_name='tracks'
    )
    mux_track_id = models.CharField(max_length=255)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    url = models.URLField(help_text="URL of the track file")
    name = models.CharField(max_length=255, blank=True)
    language_code = models.CharField(max_length=10, blank=True)
    closed_captions = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mux Asset Track"
        verbose_name_plural = "Mux Asset Tracks"
        unique_together = ['asset', 'mux_track_id']

    def __str__(self):
        return f"{self.asset.title} - {self.type} track"

    def delete_from_mux(self):
        if not self.asset.mux_asset_id or not self.mux_track_id:
            return False

        client = get_mux_client()

        try:
            client.delete_asset_track(self.asset.mux_asset_id, self.mux_track_id)
            return True
        except MuxAPIError:
            return False


class MuxDirectUpload(models.Model):
    STATUS_CHOICES = [
        ('waiting', 'Waiting'),
        ('asset_created', 'Asset Created'),
        ('errored', 'Errored'),
        ('cancelled', 'Cancelled'),
        ('timed_out', 'Timed Out'),
    ]

    mux_upload_id = models.CharField(max_length=255, unique=True)
    url = models.URLField(help_text="Upload URL provided by Mux")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')
    asset = models.OneToOneField(
        MuxAsset,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='direct_upload'
    )

    # Upload settings
    timeout = models.IntegerField(default=3600, help_text="Upload timeout in seconds")
    cors_origin = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mux Direct Upload"
        verbose_name_plural = "Mux Direct Uploads"
        ordering = ['-created_at']

    def __str__(self):
        return f"Upload {self.mux_upload_id} ({self.status})"

    def cancel_upload(self):
        if self.status not in ['waiting']:
            return False

        client = get_mux_client()

        try:
            client.cancel_direct_upload(self.mux_upload_id)
            self.status = 'cancelled'
            self.save()
            return True
        except MuxAPIError:
            return False

    def sync_with_mux(self):
        client = get_mux_client()

        try:
            response = client.get_direct_upload(self.mux_upload_id)
            upload_data = response.get('data', {})

            self.status = upload_data.get('status', self.status)

            # Check if an asset was created
            if 'asset_id' in upload_data and upload_data['asset_id']:
                try:
                    asset = MuxAsset.objects.get(mux_asset_id=upload_data['asset_id'])
                    self.asset = asset
                except MuxAsset.DoesNotExist:
                    # Create a new asset record
                    asset = MuxAsset.objects.create(
                        mux_asset_id=upload_data['asset_id'],
                        title=f"Direct Upload {self.mux_upload_id}"
                    )
                    self.asset = asset

            self.save()

        except MuxAPIError:
            pass