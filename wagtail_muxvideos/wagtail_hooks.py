from django.urls import include, path, reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from wagtail import hooks
from wagtail.admin.menu import MenuItem
from wagtail.admin.search import SearchArea
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import MuxAsset
from .views import MuxAssetIndexView


class MuxAssetViewSet(SnippetViewSet):
    model = MuxAsset
    menu_label = _('Mux Videos')
    icon = 'media'
    menu_order = 200
    add_to_settings_menu = False
    exclude_from_explorer = False
    list_display = ['title', 'status', 'duration', 'created_at']
    search_fields = ['title', 'description', 'mux_asset_id']
    list_filter = ['status', 'created_at']


register_snippet(MuxAssetViewSet)


@hooks.register('register_admin_urls')
def register_mux_admin_urls():
    return [
        path('mux-videos/', include('wagtail_muxvideos.urls', namespace='wagtail_muxvideos')),
    ]


@hooks.register('register_admin_menu_item')
def register_mux_menu_item():
    return MenuItem(
        _('Mux Videos'),
        reverse('wagtail_muxvideos:asset_index'),
        icon_name='media',
        order=200
    )


@hooks.register('register_admin_search_area')
def register_mux_search():
    return SearchArea(
        _('Mux Videos'),
        reverse('wagtail_muxvideos:asset_index'),
        name='mux-videos',
        classnames='icon icon-media',
        order=200
    )


@hooks.register('insert_global_admin_css')
def global_admin_css():
    return format_html(
        '<link rel="stylesheet" href="/static/wagtail_muxvideos/css/admin.css">'
    )


@hooks.register('insert_global_admin_js')
def global_admin_js():
    return format_html(
        '<script src="/static/wagtail_muxvideos/js/admin.js"></script>'
    )