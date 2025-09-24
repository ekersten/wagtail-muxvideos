# Generated migration

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='MuxAsset',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(help_text='Display title for the video', max_length=255)),
                ('description', models.TextField(blank=True, help_text='Description of the video')),
                ('mux_asset_id', models.CharField(blank=True, max_length=255, unique=True)),
                ('status', models.CharField(choices=[('waiting', 'Waiting'), ('preparing', 'Preparing'), ('ready', 'Ready'), ('errored', 'Errored')], default='waiting', max_length=20)),
                ('input_url', models.URLField(blank=True, help_text='URL of the video file to upload')),
                ('duration', models.FloatField(blank=True, help_text='Duration in seconds', null=True)),
                ('aspect_ratio', models.CharField(blank=True, max_length=20)),
                ('mp4_support', models.CharField(choices=[('none', 'None'), ('standard', 'Standard'), ('capped-1080p', 'Capped 1080p')], default='none', help_text='MP4 support level', max_length=20)),
                ('master_access', models.CharField(choices=[('none', 'None'), ('temporary', 'Temporary')], default='none', help_text='Master access level', max_length=20)),
                ('normalize_audio', models.BooleanField(default=False, help_text='Normalize audio levels')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('mux_data', models.JSONField(blank=True, default=dict)),
            ],
            options={
                'verbose_name': 'Mux Asset',
                'verbose_name_plural': 'Mux Assets',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='MuxAssetTrack',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('mux_track_id', models.CharField(max_length=255)),
                ('type', models.CharField(choices=[('video', 'Video'), ('audio', 'Audio'), ('text', 'Text')], max_length=10)),
                ('url', models.URLField(help_text='URL of the track file')),
                ('name', models.CharField(blank=True, max_length=255)),
                ('language_code', models.CharField(blank=True, max_length=10)),
                ('closed_captions', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('asset', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='tracks', to='wagtail_muxvideos.muxasset')),
            ],
            options={
                'verbose_name': 'Mux Asset Track',
                'verbose_name_plural': 'Mux Asset Tracks',
                'unique_together': {('asset', 'mux_track_id')},
            },
        ),
        migrations.CreateModel(
            name='MuxPlaybackId',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('mux_playback_id', models.CharField(max_length=255)),
                ('policy', models.CharField(choices=[('public', 'Public'), ('signed', 'Signed')], default='public', max_length=10)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('asset', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='playback_ids', to='wagtail_muxvideos.muxasset')),
            ],
            options={
                'verbose_name': 'Mux Playback ID',
                'verbose_name_plural': 'Mux Playback IDs',
                'unique_together': {('asset', 'mux_playback_id')},
            },
        ),
        migrations.CreateModel(
            name='MuxDirectUpload',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('mux_upload_id', models.CharField(max_length=255, unique=True)),
                ('url', models.URLField(help_text='Upload URL provided by Mux')),
                ('status', models.CharField(choices=[('waiting', 'Waiting'), ('asset_created', 'Asset Created'), ('errored', 'Errored'), ('cancelled', 'Cancelled'), ('timed_out', 'Timed Out')], default='waiting', max_length=20)),
                ('timeout', models.IntegerField(default=3600, help_text='Upload timeout in seconds')),
                ('cors_origin', models.CharField(blank=True, max_length=255)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('asset', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='direct_upload', to='wagtail_muxvideos.muxasset')),
            ],
            options={
                'verbose_name': 'Mux Direct Upload',
                'verbose_name_plural': 'Mux Direct Uploads',
                'ordering': ['-created_at'],
            },
        ),
    ]