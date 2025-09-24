from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import MuxAsset, MuxPlaybackId, MuxAssetTrack, MuxDirectUpload
from .client import get_mux_client, MuxAPIError


class MuxAssetForm(forms.ModelForm):
    class Meta:
        model = MuxAsset
        fields = [
            'title',
            'description',
            'input_url',
            'mp4_support',
            'master_access',
            'normalize_audio',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'input_url': forms.URLInput(attrs={
                'placeholder': 'https://example.com/video.mp4'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].required = True
        self.fields['input_url'].help_text = (
            'URL of the video file to upload to Mux. '
            'Supports HTTP/HTTPS URLs or cloud storage URLs.'
        )

    def clean_input_url(self):
        input_url = self.cleaned_data.get('input_url')
        if input_url and not self.instance.pk:
            # Validate URL format for new assets
            valid_schemes = ['http', 'https', 's3', 'gs']
            if not any(input_url.startswith(f'{scheme}://') for scheme in valid_schemes):
                raise ValidationError(
                    'Invalid URL scheme. Supported schemes: http, https, s3, gs'
                )
        return input_url

    def save(self, commit=True):
        instance = super().save(commit=False)

        if commit:
            try:
                instance.save()
            except Exception as e:
                if 'mux' in str(e).lower():
                    raise ValidationError(f'Error creating Mux asset: {str(e)}')
                raise

        return instance


class MuxPlaybackIdForm(forms.ModelForm):
    class Meta:
        model = MuxPlaybackId
        fields = ['policy']

    def __init__(self, *args, **kwargs):
        self.asset = kwargs.pop('asset', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.asset = self.asset

        if commit and not instance.pk:
            # Create playback ID via Mux API
            client = get_mux_client()
            try:
                response = client.create_playback_id(
                    self.asset.mux_asset_id,
                    policy=instance.policy
                )
                playback_data = response.get('data', {})
                instance.mux_playback_id = playback_data.get('id')
                instance.save()
            except MuxAPIError as e:
                raise ValidationError(f'Error creating playback ID: {str(e)}')

        return instance


class MuxAssetTrackForm(forms.ModelForm):
    class Meta:
        model = MuxAssetTrack
        fields = [
            'type',
            'url',
            'name',
            'language_code',
            'closed_captions',
        ]
        widgets = {
            'url': forms.URLInput(attrs={
                'placeholder': 'https://example.com/track.vtt'
            }),
            'language_code': forms.TextInput(attrs={
                'placeholder': 'en',
                'maxlength': 10
            }),
        }

    def __init__(self, *args, **kwargs):
        self.asset = kwargs.pop('asset', None)
        super().__init__(*args, **kwargs)

        self.fields['url'].help_text = (
            'URL of the track file (e.g., subtitles, captions, or additional audio)'
        )
        self.fields['language_code'].help_text = (
            'Language code for the track (e.g., "en" for English)'
        )

    def clean(self):
        cleaned_data = super().clean()
        track_type = cleaned_data.get('type')
        language_code = cleaned_data.get('language_code')
        closed_captions = cleaned_data.get('closed_captions')

        if track_type == 'text' and not language_code:
            raise ValidationError({
                'language_code': 'Language code is required for text tracks.'
            })

        if closed_captions and track_type != 'text':
            raise ValidationError({
                'closed_captions': 'Closed captions can only be enabled for text tracks.'
            })

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.asset = self.asset

        if commit and not instance.pk:
            # Create track via Mux API
            client = get_mux_client()
            track_data = {
                'url': instance.url,
                'type': instance.type,
            }

            if instance.name:
                track_data['name'] = instance.name

            if instance.language_code:
                track_data['language_code'] = instance.language_code

            if instance.closed_captions:
                track_data['closed_captions'] = True

            try:
                response = client.create_asset_track(
                    self.asset.mux_asset_id,
                    **track_data
                )
                track_response = response.get('data', {})
                instance.mux_track_id = track_response.get('id')
                instance.save()
            except MuxAPIError as e:
                raise ValidationError(f'Error creating track: {str(e)}')

        return instance


class MuxDirectUploadForm(forms.ModelForm):
    class Meta:
        model = MuxDirectUpload
        fields = [
            'timeout',
            'cors_origin',
        ]
        widgets = {
            'timeout': forms.NumberInput(attrs={
                'min': 60,
                'max': 86400,
                'step': 60
            }),
            'cors_origin': forms.URLInput(attrs={
                'placeholder': 'https://yourdomain.com'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['timeout'].help_text = (
            'Upload timeout in seconds (60 - 86400). Default: 3600 (1 hour)'
        )
        self.fields['cors_origin'].help_text = (
            'CORS origin for browser uploads. Required for web uploads.'
        )

    def save(self, commit=True):
        instance = super().save(commit=False)

        if commit and not instance.pk:
            # Create direct upload via Mux API
            client = get_mux_client()
            upload_data = {
                'timeout': instance.timeout,
            }

            if instance.cors_origin:
                upload_data['cors_origin'] = instance.cors_origin

            try:
                response = client.create_direct_upload(**upload_data)
                upload_response = response.get('data', {})
                instance.mux_upload_id = upload_response.get('id')
                instance.url = upload_response.get('url')
                instance.save()
            except MuxAPIError as e:
                raise ValidationError(f'Error creating direct upload: {str(e)}')

        return instance


class AssetSyncForm(forms.Form):
    """Form for manually syncing an asset with Mux"""
    pass


class AssetUpdateForm(forms.ModelForm):
    """Form for updating asset metadata in Mux"""

    class Meta:
        model = MuxAsset
        fields = [
            'mp4_support',
            'master_access',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.mux_asset_id:
            # Hide fields if no Mux asset exists
            for field_name in self.fields:
                self.fields[field_name].widget = forms.HiddenInput()

    def save(self, commit=True):
        instance = super().save(commit=False)

        if commit and instance.mux_asset_id:
            client = get_mux_client()

            # Update MP4 support if changed
            if 'mp4_support' in self.changed_data:
                try:
                    client.update_mp4_support(
                        instance.mux_asset_id,
                        instance.mp4_support
                    )
                except MuxAPIError as e:
                    raise ValidationError(f'Error updating MP4 support: {str(e)}')

            # Update master access if changed
            if 'master_access' in self.changed_data:
                try:
                    client.update_master_access(
                        instance.mux_asset_id,
                        instance.master_access
                    )
                except MuxAPIError as e:
                    raise ValidationError(f'Error updating master access: {str(e)}')

            instance.save()

        return instance