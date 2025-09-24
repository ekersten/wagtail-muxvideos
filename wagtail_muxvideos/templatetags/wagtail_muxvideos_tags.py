from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def mux_hls_url(asset):
    """Get HLS playback URL for a Mux asset"""
    if not asset or not hasattr(asset, 'get_public_playback_id'):
        return ''

    playback_id = asset.get_public_playback_id()
    if not playback_id:
        return ''

    return f"https://stream.mux.com/{playback_id}.m3u8"


@register.simple_tag
def mux_mp4_url(asset, quality='high'):
    """Get MP4 playback URL for a Mux asset"""
    if not asset or not hasattr(asset, 'get_public_playback_id'):
        return ''

    if asset.mp4_support == 'none':
        return ''

    playback_id = asset.get_public_playback_id()
    if not playback_id:
        return ''

    return f"https://stream.mux.com/{playback_id}/{quality}.mp4"


@register.simple_tag
def mux_thumbnail_url(asset, width=640, height=360, time=0):
    """Get thumbnail URL for a Mux asset"""
    if not asset or not hasattr(asset, 'get_public_playback_id'):
        return ''

    playback_id = asset.get_public_playback_id()
    if not playback_id:
        return ''

    return f"https://image.mux.com/{playback_id}/thumbnail.jpg?width={width}&height={height}&time={time}"


@register.simple_tag
def mux_gif_url(asset, width=640, height=360, start_time=0, end_time=10):
    """Get animated GIF URL for a Mux asset"""
    if not asset or not hasattr(asset, 'get_public_playback_id'):
        return ''

    playback_id = asset.get_public_playback_id()
    if not playback_id:
        return ''

    return f"https://image.mux.com/{playback_id}/animated.gif?width={width}&height={height}&start={start_time}&end={end_time}"


@register.inclusion_tag('wagtail_muxvideos/tags/mux_player.html', takes_context=True)
def mux_player(context, asset, **kwargs):
    """Render a Mux player for the given asset"""
    if not asset or not hasattr(asset, 'get_public_playback_id'):
        return {'error': 'Invalid asset'}

    playback_id = asset.get_public_playback_id()
    if not playback_id:
        return {'error': 'No playback ID available'}

    player_options = {
        'playback_id': playback_id,
        'title': asset.title if hasattr(asset, 'title') else '',
        'controls': kwargs.get('controls', True),
        'autoplay': kwargs.get('autoplay', False),
        'muted': kwargs.get('muted', False),
        'loop': kwargs.get('loop', False),
        'width': kwargs.get('width', '100%'),
        'height': kwargs.get('height', 'auto'),
        'poster': mux_thumbnail_url(asset),
    }

    return {
        'asset': asset,
        'playback_id': playback_id,
        'player_options': player_options,
    }