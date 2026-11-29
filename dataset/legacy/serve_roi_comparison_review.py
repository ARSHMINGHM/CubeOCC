"""Compatibility entry for labeling.serve_roi_comparison_review."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "labeling.serve_roi_comparison_review")
