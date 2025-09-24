# Wagtail Mux Videos

A comprehensive Wagtail module for managing [Mux](https://mux.com/) video assets. This package provides a complete integration with Mux's Video API, allowing you to upload, manage, and stream videos directly from your Wagtail admin interface.

[![PyPI version](https://badge.fury.io/py/wagtail-muxvideos.svg)](https://badge.fury.io/py/wagtail-muxvideos)
[![Test Status](https://github.com/ekersten/wagtail-muxvideos/workflows/Test/badge.svg)](https://github.com/ekersten/wagtail-muxvideos/actions)
[![Coverage Status](https://codecov.io/gh/ekersten/wagtail-muxvideos/branch/main/graph/badge.svg)](https://codecov.io/gh/ekersten/wagtail-muxvideos)

## Features

- 🎥 **Complete Video Asset Management**: Create, read, update, and delete Mux video assets
- 🔄 **Direct Upload Support**: Browser-based direct uploads to Mux
- 🎬 **Playback ID Management**: Manage public and signed playback IDs
- 📝 **Track Management**: Add subtitles, captions, and additional audio tracks
- 🎛️ **Admin Integration**: Beautiful Wagtail admin interface with video icon
- 🔍 **Search Integration**: Full Wagtail search support for video assets
- 🧪 **Comprehensive Testing**: Full test suite with mocked Mux API calls
- 📚 **Type Hints**: Full type annotation support
- 🔒 **Secure**: Proper authentication and error handling

## Requirements

- Python 3.8+
- Django 3.2+
- Wagtail 4.1+
- Mux account with API credentials

## Installation

Install using pip:

```bash
pip install wagtail-muxvideos
```

Or using uv:

```bash
uv add wagtail-muxvideos
```

## Quick Start

### 1. Add to Django Settings

Add `wagtail_muxvideos` to your `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... other apps
    'wagtail_muxvideos',
    # ... wagtail apps
]
```

### 2. Configure Mux Credentials

Add your Mux API credentials to your Django settings:

```python
# Mux API Configuration
MUX_TOKEN_ID = 'your-mux-token-id'
MUX_TOKEN_SECRET = 'your-mux-token-secret'
```

⚠️ **Security Note**: Never commit your API credentials to version control. Use environment variables:

```python
import os

MUX_TOKEN_ID = os.environ.get('MUX_TOKEN_ID')
MUX_TOKEN_SECRET = os.environ.get('MUX_TOKEN_SECRET')
```

### 3. Run Migrations

```bash
python manage.py migrate wagtail_muxvideos
```

### 4. Access the Admin

Navigate to your Wagtail admin interface. You'll see a new "Mux Videos" section in the sidebar with a video icon.

## Usage

### Creating Video Assets

#### Method 1: Via Admin Interface

1. Go to **Mux Videos** → **Assets** → **Add Asset**
2. Fill in the form:
   - **Title**: Display name for your video
   - **Description**: Optional description
   - **Input URL**: URL of your video file
   - **Settings**: Configure MP4 support, master access, etc.
3. Click **Save**

The system will automatically:
- Upload your video to Mux
- Create the asset record
- Sync status updates
- Generate playback IDs

#### Method 2: Programmatically

```python
from wagtail_muxvideos.models import MuxAsset

# Create a new video asset
asset = MuxAsset.objects.create(
    title=\"My Awesome Video\",
    description=\"A description of my video\",
    input_url=\"https://example.com/my-video.mp4\",
    mp4_support=\"standard\",
    normalize_audio=True
)

# The asset will automatically be created in Mux
print(f\"Mux Asset ID: {asset.mux_asset_id}\")
print(f\"Status: {asset.status}\")
```

### Direct Upload Support

For large files or browser-based uploads, use Mux's direct upload feature:

```python
from wagtail_muxvideos.models import MuxDirectUpload

# Create a direct upload URL
upload = MuxDirectUpload.objects.create(
    timeout=3600,  # 1 hour
    cors_origin=\"https://yourdomain.com\"
)

print(f\"Upload URL: {upload.url}\")
```

Then in your frontend JavaScript:

```javascript
// Upload file directly to Mux
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch(uploadUrl, {
    method: 'PUT',
    body: formData
}).then(response => {
    if (response.ok) {
        // Upload successful, sync with your backend
        syncDirectUpload(uploadId);
    }
});
```

### Playback Integration

#### Getting Playback URLs

```python
asset = MuxAsset.objects.get(pk=1)

# Get public playback ID
public_id = asset.get_public_playback_id()
if public_id:
    # HLS URL
    hls_url = f\"https://stream.mux.com/{public_id}.m3u8\"

    # MP4 URL (if MP4 support enabled)
    if asset.mp4_support != 'none':
        mp4_url = f\"https://stream.mux.com/{public_id}/high.mp4\"
```

#### Using in Templates

```html
<!-- In your Wagtail template -->
{% load wagtail_muxvideos_tags %}

<!-- Basic video player -->
<video controls>
    <source src=\"{% mux_hls_url asset %}\" type=\"application/x-mpegURL\">
    {% if asset.mp4_support != 'none' %}
        <source src=\"{% mux_mp4_url asset %}\" type=\"video/mp4\">
    {% endif %}
    Your browser does not support the video tag.
</video>

<!-- With Mux Player (recommended) -->
<script src=\"https://cdn.jsdelivr.net/npm/@mux/mux-player\"></script>
<mux-player
    playback-id=\"{{ asset.get_public_playback_id }}\"
    metadata-video-title=\"{{ asset.title }}\"
    controls>
</mux-player>
```

### Adding Subtitles and Tracks

```python
from wagtail_muxvideos.models import MuxAssetTrack

# Add subtitle track
track = MuxAssetTrack.objects.create(
    asset=asset,
    type='text',
    url='https://example.com/subtitles-en.vtt',
    name='English Subtitles',
    language_code='en',
    closed_captions=True
)
```

### Status Monitoring

Monitor the processing status of your assets:

```python
asset = MuxAsset.objects.get(pk=1)

if asset.status == 'preparing':
    print(\"Video is being processed...\")
elif asset.status == 'ready':
    print(\"Video is ready for playback!\")
elif asset.status == 'errored':
    print(f\"Error processing video: {asset.mux_data.get('error', 'Unknown error')}\")
```

## API Reference

### Models

#### MuxAsset

The main model for video assets.

**Fields:**
- `title` (CharField): Display title for the video
- `description` (TextField): Optional description
- `mux_asset_id` (CharField): Mux asset ID (auto-generated)
- `status` (CharField): Processing status (`waiting`, `preparing`, `ready`, `errored`)
- `input_url` (URLField): Source video URL
- `duration` (FloatField): Video duration in seconds
- `aspect_ratio` (CharField): Video aspect ratio
- `mp4_support` (CharField): MP4 support level
- `master_access` (CharField): Master file access level
- `normalize_audio` (BooleanField): Audio normalization setting
- `mux_data` (JSONField): Raw Mux API response data

**Methods:**
- `sync_with_mux()`: Sync asset data from Mux API
- `delete_from_mux()`: Delete asset from Mux
- `get_public_playback_id()`: Get public playback ID
- `get_signed_playback_id()`: Get signed playback ID

#### MuxPlaybackId

Manages playback IDs for assets.

**Fields:**
- `asset` (ForeignKey): Related MuxAsset
- `mux_playback_id` (CharField): Playback ID from Mux
- `policy` (CharField): `public` or `signed`

#### MuxAssetTrack

Manages additional tracks (subtitles, audio, etc.).

**Fields:**
- `asset` (ForeignKey): Related MuxAsset
- `type` (CharField): Track type (`video`, `audio`, `text`)
- `url` (URLField): Track file URL
- `language_code` (CharField): Language code for text tracks
- `closed_captions` (BooleanField): Whether track contains closed captions

#### MuxDirectUpload

Manages direct upload sessions.

**Fields:**
- `mux_upload_id` (CharField): Upload ID from Mux
- `url` (URLField): Upload URL
- `status` (CharField): Upload status
- `timeout` (IntegerField): Upload timeout in seconds
- `cors_origin` (CharField): CORS origin for browser uploads

### Template Tags

Load the template tags in your templates:

```html
{% load wagtail_muxvideos_tags %}
```

Available tags:
- `{% mux_hls_url asset %}`: Get HLS playback URL
- `{% mux_mp4_url asset %}`: Get MP4 playback URL
- `{% mux_thumbnail_url asset %}`: Get thumbnail URL

### Forms

The package includes comprehensive forms for all CRUD operations:

- `MuxAssetForm`: Create and edit assets
- `MuxPlaybackIdForm`: Create playback IDs
- `MuxAssetTrackForm`: Add tracks to assets
- `MuxDirectUploadForm`: Create direct uploads

## Advanced Configuration

### Custom Asset Processing

You can customize asset creation by overriding the `create_mux_asset` method:

```python
from wagtail_muxvideos.models import MuxAsset

class CustomMuxAsset(MuxAsset):
    class Meta:
        proxy = True

    def create_mux_asset(self):
        # Add custom logic before creating the asset
        super().create_mux_asset()

        # Add custom logic after asset creation
        if self.mux_asset_id:
            # Send notification, update related models, etc.
            pass
```

### Webhook Integration

To receive real-time updates from Mux, set up webhooks:

```python
# views.py
import json
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from wagtail_muxvideos.models import MuxAsset

@csrf_exempt
@require_POST
def mux_webhook(request):
    payload = json.loads(request.body)

    if payload.get('type') == 'video.asset.ready':
        asset_id = payload['data']['id']
        try:
            asset = MuxAsset.objects.get(mux_asset_id=asset_id)
            asset.sync_with_mux()
        except MuxAsset.DoesNotExist:
            pass

    return HttpResponse(status=200)
```

### Custom Admin Views

Extend the admin interface with custom views:

```python
# wagtail_hooks.py
from wagtail import hooks
from django.urls import path, reverse
from wagtail.admin.menu import MenuItem

from .views import CustomMuxAnalyticsView

@hooks.register('register_admin_urls')
def register_custom_urls():
    return [
        path('mux-analytics/', CustomMuxAnalyticsView.as_view(), name='mux_analytics'),
    ]

@hooks.register('register_admin_menu_item')
def register_analytics_menu():
    return MenuItem(
        'Mux Analytics',
        reverse('mux_analytics'),
        icon_name='chart',
        order=300
    )
```

## Testing

The package includes a comprehensive test suite. To run tests on your local installation:

```bash
# Install test dependencies
pip install wagtail-muxvideos[testing]

# Run tests
pytest
```

For development:

```bash
# Clone the repository
git clone https://github.com/yourusername/wagtail-muxvideos.git
cd wagtail-muxvideos

# Install with uv
uv pip install -e \".[testing,dev]\"

# Run tests with coverage
pytest --cov=wagtail_muxvideos --cov-report=html
```

## Troubleshooting

### Common Issues

**1. \"MuxAPIError: Mux token ID and secret are required\"**

Make sure you've set your Mux credentials in Django settings:

```python
MUX_TOKEN_ID = 'your-token-id'
MUX_TOKEN_SECRET = 'your-token-secret'
```

**2. Video stuck in \"preparing\" status**

This is normal for large videos. Mux processing time depends on video size and complexity. You can:
- Set up webhooks for real-time updates
- Use the sync button in the admin
- Call `asset.sync_with_mux()` programmatically

**3. Upload fails with CORS error**

For direct uploads, ensure you've set the correct CORS origin:

```python
upload = MuxDirectUpload.objects.create(
    cors_origin=\"https://yourdomain.com\"  # Must match your domain
)
```

**4. Playback URLs return 404**

Check that:
- Asset status is \"ready\"
- Playback IDs exist (`asset.get_public_playback_id()`)
- You're using the correct playback URL format

### Debug Mode

Enable debug logging to troubleshoot API issues:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('wagtail_muxvideos')
logger.setLevel(logging.DEBUG)
```

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/wagtail-muxvideos.git
cd wagtail-muxvideos

# Install with uv
uv venv
uv pip install -e \".[testing,dev]\"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest

# Run linting
black wagtail_muxvideos tests
isort wagtail_muxvideos tests
flake8 wagtail_muxvideos tests
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- 📖 [Documentation](https://github.com/ekersten/wagtail-muxvideos#readme)
- 🐛 [Bug Reports](https://github.com/ekersten/wagtail-muxvideos/issues)
- 💬 [Discussions](https://github.com/ekersten/wagtail-muxvideos/discussions)
- 📧 [Email Support](mailto:support@yourdomain.com)

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes in each version.

## Acknowledgments

- [Mux](https://mux.com/) for providing excellent video infrastructure
- [Wagtail](https://wagtail.org/) for the amazing CMS framework
- The open-source community for inspiration and contributions