"""Compatibility entry for experiments.audit_svm_pipeline."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.audit_svm_pipeline")
