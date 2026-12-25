"""Shared helpers: flatten a PSD group exactly the way the exporter does, and add a layer to it."""
import numpy as np
from PIL import Image
from psd_tools import PSDImage

PAINT, SPEC, OFF = "Paintable Area", "Custom Spec Map", "Turn Off Before Exporting TGA"


def norm(s):
    return " ".join(s.lower().replace("_", " ").split())


def find(parent, name):
    """First layer below `parent` whose name matches: exact match first, then 'contains'."""
    items = list(parent.descendants()) if hasattr(parent, "descendants") else list(parent)
    for test in (lambda n: n == norm(name), lambda n: norm(name) in n):
        for x in items:
            if test(norm(x.name)):
                return x
    return None


def layer_rgba(layer, size):
    out = Image.new("RGBA", size)
    try:
        im = layer.topil()
    except Exception as e:  # damaged or unsupported layer data
        print(f"WARNING: layer '{layer.name}' cannot be read and is left out ({e})")
        im = None
    if im is None:
        return out
    im = im.convert("RGBA")
    if layer.opacity < 255:
        im.putalpha(im.getchannel("A").point(lambda v: v * layer.opacity // 255))
    if layer.has_mask() and not layer.mask.disabled:
        m = layer.mask
        full = Image.new("L", size, m.background_color)
        mi = m.topil()
        if mi is not None:
            full.paste(mi.convert("L"), m.bbox[:2])
        x, y = layer.left, layer.top
        cut = full.crop((x, y, x + im.width, y + im.height))
        a = np.asarray(im.getchannel("A"), np.uint16) * np.asarray(cut, np.uint16) // 255
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
    out.paste(im, (layer.left, layer.top))
    return out


def base_layer(group):
    """The paint base differs between templates ('Base Paint', 'Base', ...): it is the lowest visible plain layer."""
    plain = [x for x in group if not x.is_group()]
    named = [x for x in plain if norm(x.name).startswith("base")]
    return (named or [x for x in plain if x.visible] or [None])[0]


def is_base(layer, group):
    return layer is base_layer(group) or norm(layer.name).startswith("base")


def flatten(group, size, warnings=None, base=None):
    """Stack the visible layers bottom to top with normal blending."""
    out = base or Image.new("RGBA", size)
    for x in group:
        if not x.visible:
            continue
        if x.is_group():
            sub = flatten(x, size, warnings)
            if x.opacity < 255:
                sub.putalpha(sub.getchannel("A").point(lambda v: v * x.opacity // 255))
            out.alpha_composite(sub)
        else:
            blend = str(x.blend_mode).split(".")[-1]
            if warnings is not None and blend != "NORMAL":
                warnings.append(f"layer '{x.name}' uses blend {blend}; treated as NORMAL")
            if warnings is not None and x.has_effects():
                warnings.append(f"layer '{x.name}' has layer effects, which are ignored")
            out.alpha_composite(layer_rgba(x, size))
    return out


def insert(psd, group, image, name, above=None):
    """Add `image` (RGBA, canvas size) to `group`, right above the layer called `above`."""
    from psd_tools.constants import Compression
    image = image.convert("RGBA")
    layer = psd.create_pixel_layer(image, name=name)
    # Some psd-tools versions drop the alpha of a new layer, so write the channel again.
    ids = [int(c.id) for c in layer._record.channel_info]
    if -1 in ids:
        i = ids.index(-1)
        ch = layer._channels[i]
        ch.set_data(image.getchannel("A").tobytes(), image.width, image.height, 8, 1)
        layer._record.channel_info[i].length = ch._length
    layer.parent.remove(layer)
    names = [norm(q.name) for q in group]
    pos = names.index(norm(above)) + 1 if above else len(names)
    group.insert(pos, layer)
    return layer


def open_psd(path):
    return PSDImage.open(path)
