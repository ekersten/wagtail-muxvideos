from django.urls import path
from . import views

app_name = 'wagtail_muxvideos'

urlpatterns = [
    # Asset URLs
    path('', views.MuxAssetIndexView.as_view(), name='asset_index'),
    path('assets/create/', views.MuxAssetCreateView.as_view(), name='asset_create'),
    path('assets/<int:pk>/', views.MuxAssetDetailView.as_view(), name='asset_detail'),
    path('assets/<int:pk>/edit/', views.MuxAssetUpdateView.as_view(), name='asset_edit'),
    path('assets/<int:pk>/delete/', views.MuxAssetDeleteView.as_view(), name='asset_delete'),
    path('assets/<int:pk>/sync/', views.MuxAssetSyncView.as_view(), name='asset_sync'),

    # Playback ID URLs
    path(
        'assets/<int:asset_pk>/playback-ids/create/',
        views.MuxPlaybackIdCreateView.as_view(),
        name='playback_id_create'
    ),
    path(
        'playback-ids/<int:pk>/delete/',
        views.MuxPlaybackIdDeleteView.as_view(),
        name='playback_id_delete'
    ),

    # Track URLs
    path(
        'assets/<int:asset_pk>/tracks/create/',
        views.MuxAssetTrackCreateView.as_view(),
        name='track_create'
    ),
    path(
        'tracks/<int:pk>/delete/',
        views.MuxAssetTrackDeleteView.as_view(),
        name='track_delete'
    ),

    # Direct Upload URLs
    path(
        'direct-uploads/',
        views.MuxDirectUploadIndexView.as_view(),
        name='direct_upload_index'
    ),
    path(
        'direct-uploads/create/',
        views.MuxDirectUploadCreateView.as_view(),
        name='direct_upload_create'
    ),
    path(
        'direct-uploads/<int:pk>/',
        views.MuxDirectUploadDetailView.as_view(),
        name='direct_upload_detail'
    ),

    # AJAX URLs
    path(
        'direct-uploads/<int:pk>/sync/',
        views.sync_direct_upload,
        name='direct_upload_sync'
    ),
    path(
        'direct-uploads/<int:pk>/cancel/',
        views.cancel_direct_upload,
        name='direct_upload_cancel'
    ),
]