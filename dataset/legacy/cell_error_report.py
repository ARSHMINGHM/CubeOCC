"""Compatibility entry for experiments.cell_error_report."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.cell_error_report")
