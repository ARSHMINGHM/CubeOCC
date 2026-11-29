"""Compatibility entry for preprocessing.prepare_monitor_capture."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "preprocessing.prepare_monitor_capture")
