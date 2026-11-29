"""Compatibility entry for rtl_validation.compare_roi_reference."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rtl_validation.compare_roi_reference")
