from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, UpdateView, DeleteView, DetailView

from wagtail.admin.views.generic import IndexView
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.permissions import permission_policy

from .models import MuxAsset, MuxPlaybackId, MuxAssetTrack, MuxDirectUpload
from .forms import (
    MuxAssetForm, MuxPlaybackIdForm, MuxAssetTrackForm,
    MuxDirectUploadForm, AssetSyncForm, AssetUpdateForm
)
from .client import MuxAPIError


class MuxAssetIndexView(IndexView):
    model = MuxAsset
    template_name = 'wagtail_muxvideos/assets/index.html'
    context_object_name = 'assets'
    page_title = _("Mux Assets")
    add_url_name = 'wagtail_muxvideos:asset_create'

    def get_queryset(self):
        return super().get_queryset().select_related().prefetch_related('playback_ids')


class MuxAssetCreateView(CreateView):
    model = MuxAsset
    form_class = MuxAssetForm
    template_name = 'wagtail_muxvideos/assets/create.html'
    page_title = _("Create Mux Asset")
    success_url = reverse_lazy('wagtail_muxvideos:asset_index')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                _("Asset '{title}' created successfully.").format(
                    title=self.object.title
                )
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                _("Error creating asset: {error}").format(error=str(e))
            )
            return self.form_invalid(form)


class MuxAssetDetailView(DetailView):
    model = MuxAsset
    template_name = 'wagtail_muxvideos/assets/detail.html'
    context_object_name = 'asset'

    def get_page_title(self):
        return self.object.title or f"Asset {self.object.mux_asset_id}"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'playback_ids': self.object.playback_ids.all(),
            'tracks': self.object.tracks.all(),
            'direct_upload': getattr(self.object, 'direct_upload', None),
        })
        return context


class MuxAssetUpdateView(UpdateView):
    model = MuxAsset
    form_class = MuxAssetForm
    template_name = 'wagtail_muxvideos/assets/edit.html'

    def get_page_title(self):
        return _("Edit '{title}'").format(title=self.object.title)

    def get_success_url(self):
        return reverse('wagtail_muxvideos:asset_detail', args=[self.object.pk])

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                _("Asset '{title}' updated successfully.").format(
                    title=self.object.title
                )
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                _("Error updating asset: {error}").format(error=str(e))
            )
            return self.form_invalid(form)


class MuxAssetDeleteView(DeleteView):
    model = MuxAsset
    template_name = 'wagtail_muxvideos/assets/confirm_delete.html'
    success_url = reverse_lazy('wagtail_muxvideos:asset_index')

    def get_page_title(self):
        return _("Delete '{title}'").format(title=self.object.title)

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()

        # Try to delete from Mux first
        if self.object.mux_asset_id:
            try:
                success = self.object.delete_from_mux()
                if not success:
                    messages.warning(
                        request,
                        _("Could not delete asset from Mux, but deleted locally.")
                    )
            except Exception:
                messages.warning(
                    request,
                    _("Could not delete asset from Mux, but deleted locally.")
                )

        messages.success(
            request,
            _("Asset '{title}' deleted successfully.").format(
                title=self.object.title
            )
        )

        return super().delete(request, *args, **kwargs)


class MuxAssetSyncView(UpdateView):
    model = MuxAsset
    form_class = AssetSyncForm
    template_name = 'wagtail_muxvideos/assets/sync.html'

    def get_page_title(self):
        return _("Sync '{title}' with Mux").format(title=self.object.title)

    def get_success_url(self):
        return reverse('wagtail_muxvideos:asset_detail', args=[self.object.pk])

    def form_valid(self, form):
        try:
            self.object.sync_with_mux()
            self.object.save()
            messages.success(
                self.request,
                _("Asset '{title}' synced successfully.").format(
                    title=self.object.title
                )
            )
        except Exception as e:
            messages.error(
                self.request,
                _("Error syncing asset: {error}").format(error=str(e))
            )

        return redirect(self.get_success_url())


# Playback ID Views
class MuxPlaybackIdCreateView(CreateView):
    model = MuxPlaybackId
    form_class = MuxPlaybackIdForm
    template_name = 'wagtail_muxvideos/playback_ids/create.html'

    def dispatch(self, request, *args, **kwargs):
        self.asset = get_object_or_404(MuxAsset, pk=kwargs['asset_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['asset'] = self.asset
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['asset'] = self.asset
        return context

    def get_page_title(self):
        return _("Create Playback ID for '{title}'").format(title=self.asset.title)

    def get_success_url(self):
        return reverse('wagtail_muxvideos:asset_detail', args=[self.asset.pk])

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                _("Playback ID created successfully.")
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                _("Error creating playback ID: {error}").format(error=str(e))
            )
            return self.form_invalid(form)


class MuxPlaybackIdDeleteView(DeleteView):
    model = MuxPlaybackId
    template_name = 'wagtail_muxvideos/playback_ids/confirm_delete.html'

    def get_success_url(self):
        return reverse('wagtail_muxvideos:asset_detail', args=[self.object.asset.pk])

    def get_page_title(self):
        return _("Delete Playback ID")

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()

        # Try to delete from Mux first
        try:
            success = self.object.delete_from_mux()
            if not success:
                messages.warning(
                    request,
                    _("Could not delete playback ID from Mux, but deleted locally.")
                )
        except Exception:
            messages.warning(
                request,
                _("Could not delete playback ID from Mux, but deleted locally.")
            )

        messages.success(
            request,
            _("Playback ID deleted successfully.")
        )

        return super().delete(request, *args, **kwargs)


# Asset Track Views
class MuxAssetTrackCreateView(CreateView):
    model = MuxAssetTrack
    form_class = MuxAssetTrackForm
    template_name = 'wagtail_muxvideos/tracks/create.html'

    def dispatch(self, request, *args, **kwargs):
        self.asset = get_object_or_404(MuxAsset, pk=kwargs['asset_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['asset'] = self.asset
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['asset'] = self.asset
        return context

    def get_page_title(self):
        return _("Add Track to '{title}'").format(title=self.asset.title)

    def get_success_url(self):
        return reverse('wagtail_muxvideos:asset_detail', args=[self.asset.pk])

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                _("Track added successfully.")
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                _("Error adding track: {error}").format(error=str(e))
            )
            return self.form_invalid(form)


class MuxAssetTrackDeleteView(DeleteView):
    model = MuxAssetTrack
    template_name = 'wagtail_muxvideos/tracks/confirm_delete.html'

    def get_success_url(self):
        return reverse('wagtail_muxvideos:asset_detail', args=[self.object.asset.pk])

    def get_page_title(self):
        return _("Delete Track")

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()

        # Try to delete from Mux first
        try:
            success = self.object.delete_from_mux()
            if not success:
                messages.warning(
                    request,
                    _("Could not delete track from Mux, but deleted locally.")
                )
        except Exception:
            messages.warning(
                request,
                _("Could not delete track from Mux, but deleted locally.")
            )

        messages.success(
            request,
            _("Track deleted successfully.")
        )

        return super().delete(request, *args, **kwargs)


# Direct Upload Views
class MuxDirectUploadIndexView(IndexView):
    model = MuxDirectUpload
    template_name = 'wagtail_muxvideos/direct_uploads/index.html'
    context_object_name = 'uploads'
    page_title = _("Direct Uploads")
    add_url_name = 'wagtail_muxvideos:direct_upload_create'


class MuxDirectUploadCreateView(CreateView):
    model = MuxDirectUpload
    form_class = MuxDirectUploadForm
    template_name = 'wagtail_muxvideos/direct_uploads/create.html'
    page_title = _("Create Direct Upload")
    success_url = reverse_lazy('wagtail_muxvideos:direct_upload_index')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                _("Direct upload created successfully. Upload URL: {url}").format(
                    url=self.object.url
                )
            )
            return response
        except Exception as e:
            messages.error(
                self.request,
                _("Error creating direct upload: {error}").format(error=str(e))
            )
            return self.form_invalid(form)


class MuxDirectUploadDetailView(DetailView):
    model = MuxDirectUpload
    template_name = 'wagtail_muxvideos/direct_uploads/detail.html'
    context_object_name = 'upload'

    def get_page_title(self):
        return f"Upload {self.object.mux_upload_id}"


def sync_direct_upload(request, pk):
    """AJAX view to sync a direct upload with Mux"""
    upload = get_object_or_404(MuxDirectUpload, pk=pk)

    if not request.user.has_perm('wagtail_muxvideos.change_muxdirectupload'):
        raise PermissionDenied

    try:
        upload.sync_with_mux()
        return JsonResponse({
            'success': True,
            'status': upload.status,
            'asset_id': upload.asset.pk if upload.asset else None,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


def cancel_direct_upload(request, pk):
    """AJAX view to cancel a direct upload"""
    upload = get_object_or_404(MuxDirectUpload, pk=pk)

    if not request.user.has_perm('wagtail_muxvideos.change_muxdirectupload'):
        raise PermissionDenied

    try:
        success = upload.cancel_upload()
        return JsonResponse({
            'success': success,
            'status': upload.status,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })