"""Compatibility entry for rtl_validation.export_rgb_integer."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rtl_validation.export_rgb_integer")
