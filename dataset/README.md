# ابزارهای دیتاست CubeOCC

| پوشه | کار |
|---|---|
| [preprocessing](preprocessing/) | استخراج فریم، ROI، warp و آماده‌سازی تصویر |
| [labeling](labeling/) | خواندن رنگ، تطبیق با فرستنده و سرویس‌های بازبینی |
| [rgb](rgb/) | ساخت دیتاست، آموزش SVM و ارزیابی کالیبراسیون |
| [rtl_validation](rtl_validation/) | export ضرایب، بردارهای آزمون و کنترل XSim |
| [experiments](experiments/) | تحلیل خطا، PCA و مقایسهٔ ویژگی‌ها |
| [tests](tests/) | تست‌های خودکار |

از ریشهٔ مخزن، نام پوشه و ماژول را به اجراکننده بدهید. نمونه‌ها:

```powershell
python dataset/run_tool.py preprocessing.prepare_rgb_pilot --help
python dataset/run_tool.py rgb.evaluate_calibration --out sim/rgb_calibration_replay/evaluation
python dataset/run_tool.py rtl_validation.rgb_corpus_sim --help
```

فرمان‌های قدیمی در `dataset/legacy/` به پیاده‌سازی داخل پوشهٔ موضوعی وصل می‌شوند. برای اعتبارسنجی مدل‌های قدیمی، هش دقیق دو نسخهٔ قبل و بعد از انتقال در [جدول تطبیق](rgb/frozen_sources.py) ثبت شده است. سه اسکریپت محلیِ خارج از گیت در جدول با عبارت «local only» مشخص شده‌اند.

برای ارزیابی مدل **RGB کالیبرهٔ ۱۵‌ویژگی**، از ریشهٔ مخزن اجرا کنید. خروجی باید مسیر تازه‌ای باشد.

```powershell
Push-Location dataset
try {
    python -m rgb.evaluate_calibration --out ../sim/rgb_calibration_replay/evaluation
} finally { Pop-Location }
```

فرمان سازگاری `python dataset/legacy/evaluate_rgb_calibration.py --out sim/rgb_calibration_replay/evaluation` هم همین ارزیابی را اجرا می‌کند. ورودی‌ها شامل جمع کانال‌های ثبت‌شده در `sim/rgb_full_20261128/vectors` و بازبینی‌های `sim/rgb_calibration_20261128/review` هستند. خروجی شامل مدل، پیش‌بینی تک‌خانه‌ها، معیارهای هر گروه و نتایج اعتبارسنجی است. [مدل و تقسیم گروه‌ها](../project_knowledge/rgb/CALIBRATION_2026-11-28.md)

| کار | ورودی | ابزار | خروجی |
|---|---|---|---|
| ساخت پایلوت | تصاویر دوربین و هندسه | [پیش‌پردازش](preprocessing/prepare_rgb_pilot.py)، [تطبیق برچسب](labeling/label_rgb_pilot.py) | رستر ۱۶۰×۱۲۰، برچسب و جمع RGB |
| تجمیع گروه‌های بازبینی‌شده | registry پایلوت‌ها | [تجمیع](rgb/build_rgb_dataset.py) | جدول ویژگی و تفکیک گروه‌ها |
| ساخت SVM اولیه | جدول DATA و گروه‌های توسعه | [آموزش](rgb/train_rgb_models.py)، [تبدیل صحیح](rtl_validation/export_rgb_integer.py) | مدل سه‌ورودی و ضرایب RTL |
| بازتولید XSim | تصویر صاف‌شده و مدل صحیح | [ابزار کل دیتاست](rtl_validation/rgb_corpus_sim.py) | بیت‌ها، امتیازها و پیام بازیابی‌شده. [دستور کامل](../project_knowledge/rgb/FULL_CORPUS_2026-11-28.md) |
| ارزیابی کالیبراسیون | جمع RGB و خوانش‌های تصویری | [بازبینی](labeling/review_rgb_failures.py)، [ارزیابی](rgb/evaluate_calibration.py) | مقایسهٔ گروهی مدل‌های نرم‌افزاری |

تست‌های RGB از ریشه با `python -m unittest discover -s dataset -p 'test_*rgb*.py'` اجرا می‌شوند. تصاویر اصلی در `captures_rgb/` و `captures_grayscale/`، مدارها در `rtl/` و تست‌بنچ‌ها در `tb/` قرار دارند.

## Script inventory and Python dependencies

Local-only entries are ignored working copies. Links point to implementations. Run package tools from the repository root with dataset/run_tool.py. Edges list static Python imports within this directory, excluding shell commands and dynamic loading.

| Script | Purpose | Imports | Imported by |
|---|---|---|---|
| [ambiguity_report.py](experiments/ambiguity_report.py) | Can a count of 'uncertain' cells flag unreliable (transition / blended) frames? | export_linear_rule | — |
| [audit_svm_pipeline.py](experiments/audit_svm_pipeline.py) | Audit CubeOCC production SVM data isolation and feature reduction. | export_linear_rule | — |
| [build_rgb_dataset.py](rgb/build_rgb_dataset.py) | Assemble reviewed RGB captures without fitting or evaluating a classifier. | dataset_io, label_rgb_pilot, prepare_rgb_pilot | check_rgb_frame_results, export_rgb_integer, prepare_rgb_corpus, prepare_rgb_frame_vectors, rgb_corpus_sim, test_build_rgb_dataset, train_rgb_models |
| [cell_error_report.py](experiments/cell_error_report.py) | Automatic cell-level error baseline for the CubeOCC grayscale sampler. | — | compare_feature_reduction, explore_directional_neighbors, explore_hardware_features, export_directional_dual_rtl, export_linear_rule, feature_correlation_pca, svm_cv_report |
| [check_linear_rule_rtl.py](rtl_validation/check_linear_rule_rtl.py) | Bit-exact model of rtl/linear_rule_sampler.sv, to check an XSim run against. | — | — |
| [check_rgb_frame_results.py](rtl_validation/check_rgb_frame_results.py) | Verify recorded RTL pixel-to-symbol results and report reviewed-label errors. | build_rgb_dataset, train_rgb_models | — |
| [compare_directional_pca_lda.py](experiments/compare_directional_pca_lda.py) | PCA/LDA study for the best CubeOCC directional-neighbor feature set. | explore_directional_neighbors | export_directional_dual_rtl, visualize_directional_pca30 |
| [compare_feature_reduction.py](experiments/compare_feature_reduction.py) | Compare CubeOCC feature subsets, PCA, and LDA with grouped validation. | cell_error_report, svm_cv_report | — |
| [compare_roi_reference.py](rtl_validation/compare_roi_reference.py) | Compare XSim ROI corners with a robust software reference. | — | — |
| [dataset_io.py](dataset_io.py) | Shared project paths and evidence file formats. | — | build_rgb_dataset, evaluate_calibration, frozen_sources, paths, review_rgb_failures |
| [evaluate_ambiguous_flag.py](experiments/evaluate_ambiguous_flag.py) | Evaluate the recall, precision, and false-positive rate of the RTL's | — | — |
| [evaluate_rgb_calibration.py](rgb/evaluate_calibration.py) | Compatibility entry point for the November RGB calibration experiment. | evaluate_calibration | test_rgb_calibration_entry |
| [explore_directional_neighbors.py](experiments/explore_directional_neighbors.py) | Exhaustive directional-neighbor feature search for CubeOCC grayscale cells. | cell_error_report, explore_hardware_features | compare_directional_pca_lda, export_directional_dual_rtl, visualize_directional_pca30 |
| [explore_hardware_features.py](experiments/explore_hardware_features.py) | Explore additional FPGA-friendly grayscale cell features. | cell_error_report, svm_cv_report | explore_directional_neighbors, export_directional_dual_rtl |
| [export_directional_dual_rtl.py](rtl_validation/export_directional_dual_rtl.py) | Train and export the two directional degree-2 classifiers for RTL. | cell_error_report, compare_directional_pca_lda, explore_directional_neighbors, explore_hardware_features | — |
| [export_linear_rule.py](rtl_validation/export_linear_rule.py) | Division-free linear cell rule (method I) for the RTL: cross-validated, then exported. | cell_error_report, svm_cv_report | ambiguity_report, audit_svm_pipeline |
| [export_rgb_integer.py](rtl_validation/export_rgb_integer.py) | Fold a frozen linear RGB model onto 81-pixel sums, then quantize and audit. | build_rgb_dataset, frozen_sources, train_rgb_models | prepare_rgb_frame_vectors, rgb_corpus_sim, test_export_rgb_integer |
| `export_svm_weights.py` (local only) | Export SVM coefficients | — | — |
| [extract_frames_grayscale.py](preprocessing/extract_frames_grayscale.py) | Extract grayscale capture frames from video | — | — |
| [extract_frames_rgb.py](preprocessing/extract_frames_rgb.py) | Extract RGB capture frames from video | — | — |
| [feature_correlation_pca.py](experiments/feature_correlation_pca.py) | Correlation matrix and PCA analysis for the cell-level features. | cell_error_report | — |
| `find_missed_bads.py` (local only) | Inspect missed bad frames | — | — |
| [label_rgb_pilot.py](labeling/label_rgb_pilot.py) | Match reviewed RGB patterns to sender truth, with explicit provenance. | prepare_rgb_pilot | build_rgb_dataset, rgb_corpus_sim, test_label_rgb_pilot, train_rgb_models |
| [prepare_monitor_capture.py](preprocessing/prepare_monitor_capture.py) | Prepare monitor-capture images for CubeOCC dataset/ML work. | — | prepare_rgb_corpus, prepare_rgb_pilot, test_prepare_rgb_pilot |
| [prepare_rgb_corpus.py](preprocessing/prepare_rgb_corpus.py) | Rectify the full RGB corpus with explicit geometry and visual QA artifacts. | build_rgb_dataset, prepare_monitor_capture, prepare_rgb_pilot | — |
| [prepare_rgb_frame_vectors.py](rtl_validation/prepare_rgb_frame_vectors.py) | Prepare RGB888 rasters and cell-level integer references for RTL simulation. | build_rgb_dataset, export_rgb_integer, train_rgb_models | rgb_corpus_sim |
| [prepare_rgb_pilot.py](preprocessing/prepare_rgb_pilot.py) | Preserve RGB while rectifying reviewed 8x8 captures; write QA and empty labels. | prepare_monitor_capture | build_rgb_dataset, label_rgb_pilot, prepare_rgb_corpus, test_prepare_rgb_pilot |
| [preprocess_dashboard.py](preprocessing/preprocess_dashboard.py) | Review preprocessing in the dashboard | — | — |
| [preprocess_visualize.py](preprocessing/preprocess_visualize.py) | Visualize preprocessing results | — | — |
| [review_rgb_failures.py](labeling/review_rgb_failures.py) | Prepare unlabelled cell crops and expand the recorded visual transcriptions. | dataset_io, paths | test_rgb_calibration_entry |
| [rgb/evaluate_calibration.py](rgb/evaluate_calibration.py) | Evaluate exposure and colour calibration with nested capture-group validation. | dataset_io, paths, train_rgb_models | evaluate_rgb_calibration |
| [rgb/paths.py](rgb/paths.py) | Input corpus and reviewed calibration evidence for the November experiment. | dataset_io | evaluate_calibration, review_rgb_failures |
| [rgb_corpus_sim.py](rtl_validation/rgb_corpus_sim.py) | Generate and audit full-corpus pixel-to-symbol RTL simulation evidence. | build_rgb_dataset, export_rgb_integer, label_rgb_pilot, prepare_rgb_frame_vectors, train_rgb_models | — |
| [roi_corner_labeler.py](labeling/roi_corner_labeler.py) | Manually grade CubeOCC sender ROI corners in monitor captures. | roi_start_detector_model | — |
| [roi_start_detector_model.py](preprocessing/roi_start_detector_model.py) | Software reference model for rtl/roi_start_detector.sv. | — | roi_corner_labeler |
| [run_cubeocc_top_image_sim.py](rtl_validation/run_cubeocc_top_image_sim.py) | Run the full cubeocc_top (ROI + warp + grid + linear_rule_sampler) | — | — |
| [run_grayscale_grid_rtl_sim.py](rtl_validation/run_grayscale_grid_rtl_sim.py) | Run FPGA perspective warp and grayscale 8x8 mapping on the V11 ROI set. | — | — |
| [run_roi_rtl_sim.py](rtl_validation/run_roi_rtl_sim.py) | Run the real roi_start_detector RTL over ordered monitor-capture images. | — | — |
| [run_roi_warp_grid_rtl_sim.py](rtl_validation/run_roi_warp_grid_rtl_sim.py) | Run the directly connected FPGA ROI detector, warp, and 8x8 grid. | — | — |
| [serve_grayscale_grid_review.py](labeling/serve_grayscale_grid_review.py) | Open the CubeOCC FPGA grayscale grid review page. | — | — |
| [serve_roi_comparison_review.py](labeling/serve_roi_comparison_review.py) | Serve the Python-versus-FPGA ROI comparison review UI. | — | — |
| [serve_roi_rtl_review.py](labeling/serve_roi_rtl_review.py) | Serve the dependency-free RTL ROI review UI on localhost. | — | — |
| [serve_symbols_review.py](labeling/serve_symbols_review.py) | Serve the CubeOCC symbol classification review page. | — | — |
| [svm_cv_report.py](experiments/svm_cv_report.py) | SVM cross-validation with linear / poly2 / rbf kernels. | cell_error_report | compare_feature_reduction, explore_hardware_features, export_linear_rule |
| [test_build_rgb_dataset.py](tests/test_build_rgb_dataset.py) | Regression tests for build_rgb_dataset | build_rgb_dataset | — |
| [test_export_rgb_integer.py](tests/test_export_rgb_integer.py) | Regression tests for export_rgb_integer | export_rgb_integer | — |
| [test_label_rgb_pilot.py](tests/test_label_rgb_pilot.py) | Fail-closed tests for reference association and RGB metadata boundaries. | label_rgb_pilot | — |
| [test_prepare_rgb_pilot.py](tests/test_prepare_rgb_pilot.py) | Geometry regressions: independently projected colored grid and missing BR. | prepare_monitor_capture, prepare_rgb_pilot | — |
| `test_svm_eval.py` (local only) | Regression tests for svm_eval | — | — |
| [test_train_rgb_models.py](tests/test_train_rgb_models.py) | Regression tests for train_rgb_models | train_rgb_models | — |
| [train_rgb_models.py](rgb/train_rgb_models.py) | Select RGB models on development capture groups, then evaluate frozen models. | build_rgb_dataset, frozen_sources, label_rgb_pilot | check_rgb_frame_results, evaluate_calibration, export_rgb_integer, prepare_rgb_frame_vectors, rgb_corpus_sim, test_train_rgb_models |
| [train_v2_svm.py](experiments/train_v2_svm.py) | Train the historical V2 SVM | — | — |
| [visualize_directional_pca30.py](experiments/visualize_directional_pca30.py) | Visual atlas and 2D/3D divider slices for the directional PCA30 model. | compare_directional_pca_lda, explore_directional_neighbors | — |
| [tests/test_rgb_calibration_entry.py](tests/test_rgb_calibration_entry.py) | Verify legacy entry and calibration paths | evaluate_rgb_calibration, review_rgb_failures | — |
| [rgb/frozen_sources.py](rgb/frozen_sources.py) | Exact pre-move and post-move source hashes for archived November selections. | dataset_io | export_rgb_integer, train_rgb_models |
| [_dataset_entry.py](legacy/_dataset_entry.py) | Dispatch old script names while retaining the implementation's module identity. | — | — |
| [run_tool.py](run_tool.py) | Run a dataset tool from the repository root, preserving relative data paths. | — | — |
