"""Compatibility entry point for the November RGB calibration experiment."""
if __name__ == "__main__":
    import _dataset_entry  # Enable sibling dataset packages.

from rgb.evaluate_calibration import (
    CONFIG, MODES, CORPUS, OUT, ROOT, evaluate, fit, frame_features, inputs, main,
    message, records, select, digest, read, save_csv, write_json,
)

if __name__ == "__main__":
    main()
