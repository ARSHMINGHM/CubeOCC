# ابزارهای دیتاست CubeOCC

برای ارزیابی مدل **RGB کالیبرهٔ ۱۵‌ویژگی**، از ریشهٔ مخزن اجرا کنید. خروجی باید مسیر تازه‌ای باشد.

```powershell
Push-Location dataset
try {
    python -m rgb.evaluate_calibration --out ../sim/rgb_calibration_replay/evaluation
} finally { Pop-Location }
```

فرمان قبلی `python dataset/evaluate_rgb_calibration.py --out sim/rgb_calibration_replay/evaluation` هم همین ارزیابی را اجرا می‌کند. ورودی‌ها شامل جمع کانال‌های ثبت‌شده در `sim/rgb_full_20261128/vectors` و بازبینی‌های `sim/rgb_calibration_20261128/review` هستند. خروجی شامل مدل، پیش‌بینی تک‌خانه‌ها، معیارهای هر گروه و نتایج اعتبارسنجی است. [مدل و تقسیم گروه‌ها](../project_knowledge/rgb/CALIBRATION_2026-11-28.md)

| کار | ورودی | ابزار | خروجی |
|---|---|---|---|
| ساخت پایلوت | تصاویر دوربین و هندسه | [پیش‌پردازش](prepare_rgb_pilot.py)، [تطبیق برچسب](label_rgb_pilot.py) | رستر ۱۶۰×۱۲۰، برچسب و جمع RGB |
| تجمیع گروه‌های بازبینی‌شده | registry پایلوت‌ها | [تجمیع](build_rgb_dataset.py) | جدول ویژگی و تفکیک گروه‌ها |
| ساخت SVM اولیه | جدول DATA و گروه‌های توسعه | [آموزش](train_rgb_models.py)، [تبدیل صحیح](export_rgb_integer.py) | مدل سه‌ورودی و ضرایب RTL |
| بازتولید XSim | تصویر صاف‌شده و مدل صحیح | [ابزار کل دیتاست](rgb_corpus_sim.py) | بیت‌ها، امتیازها و پیام بازیابی‌شده. [دستور کامل](../project_knowledge/rgb/FULL_CORPUS_2026-11-28.md) |
| ارزیابی کالیبراسیون | جمع RGB و خوانش‌های تصویری | [بازبینی](review_rgb_failures.py)، [ارزیابی](rgb/evaluate_calibration.py) | مقایسهٔ گروهی مدل‌های نرم‌افزاری |

تست‌های RGB از ریشه با `python -m unittest discover -s dataset -p 'test_*rgb*.py'` اجرا می‌شوند. تصاویر اصلی در `captures_rgb/` و `captures_grayscale/`، مدارها در `rtl/` و تست‌بنچ‌ها در `tb/` قرار دارند.

## Script inventory and Python dependencies

Local-only entries are ignored working copies. New package files are part of this migration. Edges list static Python imports within this directory, excluding shell commands and dynamic loading.

| Script | Purpose | Imports | Imported by |
|---|---|---|---|
| [ambiguity_report.py](ambiguity_report.py) | Can a count of 'uncertain' cells flag unreliable (transition / blended) frames? | export_linear_rule | — |
| [audit_svm_pipeline.py](audit_svm_pipeline.py) | Audit CubeOCC production SVM data isolation and feature reduction. | export_linear_rule | — |
| [build_rgb_dataset.py](build_rgb_dataset.py) | Assemble reviewed RGB captures without fitting or evaluating a classifier. | dataset_io, label_rgb_pilot, prepare_rgb_pilot | check_rgb_frame_results, export_rgb_integer, prepare_rgb_corpus, prepare_rgb_frame_vectors, rgb_corpus_sim, test_build_rgb_dataset, train_rgb_models |
| [cell_error_report.py](cell_error_report.py) | Automatic cell-level error baseline for the CubeOCC grayscale sampler. | — | compare_feature_reduction, explore_directional_neighbors, explore_hardware_features, export_directional_dual_rtl, export_linear_rule, feature_correlation_pca, svm_cv_report |
| [check_linear_rule_rtl.py](check_linear_rule_rtl.py) | Bit-exact model of rtl/linear_rule_sampler.sv, to check an XSim run against. | — | — |
| [check_rgb_frame_results.py](check_rgb_frame_results.py) | Verify recorded RTL pixel-to-symbol results and report reviewed-label errors. | build_rgb_dataset, train_rgb_models | — |
| [compare_directional_pca_lda.py](compare_directional_pca_lda.py) | PCA/LDA study for the best CubeOCC directional-neighbor feature set. | explore_directional_neighbors | export_directional_dual_rtl, visualize_directional_pca30 |
| [compare_feature_reduction.py](compare_feature_reduction.py) | Compare CubeOCC feature subsets, PCA, and LDA with grouped validation. | cell_error_report, svm_cv_report | — |
| [compare_roi_reference.py](compare_roi_reference.py) | Compare XSim ROI corners with a robust software reference. | — | — |
| [dataset_io.py](dataset_io.py) | Shared project paths and evidence file formats. | — | build_rgb_dataset, review_rgb_failures, evaluate_calibration, paths |
| [evaluate_ambiguous_flag.py](evaluate_ambiguous_flag.py) | Evaluate the recall, precision, and false-positive rate of the RTL's | — | — |
| [evaluate_rgb_calibration.py](evaluate_rgb_calibration.py) | Compatibility entry point for the November RGB calibration experiment. | evaluate_calibration | — |
| [explore_directional_neighbors.py](explore_directional_neighbors.py) | Exhaustive directional-neighbor feature search for CubeOCC grayscale cells. | cell_error_report, explore_hardware_features | compare_directional_pca_lda, export_directional_dual_rtl, visualize_directional_pca30 |
| [explore_hardware_features.py](explore_hardware_features.py) | Explore additional FPGA-friendly grayscale cell features. | cell_error_report, svm_cv_report | explore_directional_neighbors, export_directional_dual_rtl |
| [export_directional_dual_rtl.py](export_directional_dual_rtl.py) | Train and export the two directional degree-2 classifiers for RTL. | cell_error_report, compare_directional_pca_lda, explore_directional_neighbors, explore_hardware_features | — |
| [export_linear_rule.py](export_linear_rule.py) | Division-free linear cell rule (method I) for the RTL: cross-validated, then exported. | cell_error_report, svm_cv_report | ambiguity_report, audit_svm_pipeline |
| [export_rgb_integer.py](export_rgb_integer.py) | Fold a frozen linear RGB model onto 81-pixel sums, then quantize and audit. | build_rgb_dataset, train_rgb_models | prepare_rgb_frame_vectors, rgb_corpus_sim, test_export_rgb_integer |
| `export_svm_weights.py` (local only) | Export SVM coefficients | — | — |
| [extract_frames_grayscale.py](extract_frames_grayscale.py) | Extract grayscale capture frames from video | — | — |
| [extract_frames_rgb.py](extract_frames_rgb.py) | Extract RGB capture frames from video | — | — |
| [feature_correlation_pca.py](feature_correlation_pca.py) | Correlation matrix and PCA analysis for the cell-level features. | cell_error_report | — |
| `find_missed_bads.py` (local only) | Inspect missed bad frames | — | — |
| [label_rgb_pilot.py](label_rgb_pilot.py) | Match reviewed RGB patterns to sender truth, with explicit provenance. | prepare_rgb_pilot | build_rgb_dataset, rgb_corpus_sim, test_label_rgb_pilot, train_rgb_models |
| [prepare_monitor_capture.py](prepare_monitor_capture.py) | Prepare monitor-capture images for CubeOCC dataset/ML work. | — | prepare_rgb_corpus, prepare_rgb_pilot, test_prepare_rgb_pilot |
| [prepare_rgb_corpus.py](prepare_rgb_corpus.py) | Rectify the full RGB corpus with explicit geometry and visual QA artifacts. | build_rgb_dataset, prepare_monitor_capture, prepare_rgb_pilot | — |
| [prepare_rgb_frame_vectors.py](prepare_rgb_frame_vectors.py) | Prepare RGB888 rasters and cell-level integer references for RTL simulation. | build_rgb_dataset, export_rgb_integer, train_rgb_models | rgb_corpus_sim |
| [prepare_rgb_pilot.py](prepare_rgb_pilot.py) | Preserve RGB while rectifying reviewed 8x8 captures; write QA and empty labels. | prepare_monitor_capture | build_rgb_dataset, label_rgb_pilot, prepare_rgb_corpus, test_prepare_rgb_pilot |
| [preprocess_dashboard.py](preprocess_dashboard.py) | Review preprocessing in the dashboard | — | — |
| [preprocess_visualize.py](preprocess_visualize.py) | Visualize preprocessing results | — | — |
| [review_rgb_failures.py](review_rgb_failures.py) | Prepare unlabelled cell crops and expand the recorded visual transcriptions. | dataset_io, paths | — |
| [rgb/evaluate_calibration.py](rgb/evaluate_calibration.py) | Evaluate exposure and colour calibration with nested capture-group validation. | dataset_io, paths, train_rgb_models | evaluate_rgb_calibration |
| [rgb/paths.py](rgb/paths.py) | Input corpus and reviewed calibration evidence for the November experiment. | dataset_io | review_rgb_failures, evaluate_calibration |
| [rgb_corpus_sim.py](rgb_corpus_sim.py) | Generate and audit full-corpus pixel-to-symbol RTL simulation evidence. | build_rgb_dataset, export_rgb_integer, label_rgb_pilot, prepare_rgb_frame_vectors, train_rgb_models | — |
| [roi_corner_labeler.py](roi_corner_labeler.py) | Manually grade CubeOCC sender ROI corners in monitor captures. | roi_start_detector_model | — |
| [roi_start_detector_model.py](roi_start_detector_model.py) | Software reference model for rtl/roi_start_detector.sv. | — | roi_corner_labeler |
| [run_cubeocc_top_image_sim.py](run_cubeocc_top_image_sim.py) | Run the full cubeocc_top (ROI + warp + grid + linear_rule_sampler) | — | — |
| [run_grayscale_grid_rtl_sim.py](run_grayscale_grid_rtl_sim.py) | Run FPGA perspective warp and grayscale 8x8 mapping on the V11 ROI set. | — | — |
| [run_roi_rtl_sim.py](run_roi_rtl_sim.py) | Run the real roi_start_detector RTL over ordered monitor-capture images. | — | — |
| [run_roi_warp_grid_rtl_sim.py](run_roi_warp_grid_rtl_sim.py) | Run the directly connected FPGA ROI detector, warp, and 8x8 grid. | — | — |
| [serve_grayscale_grid_review.py](serve_grayscale_grid_review.py) | Open the CubeOCC FPGA grayscale grid review page. | — | — |
| [serve_roi_comparison_review.py](serve_roi_comparison_review.py) | Serve the Python-versus-FPGA ROI comparison review UI. | — | — |
| [serve_roi_rtl_review.py](serve_roi_rtl_review.py) | Serve the dependency-free RTL ROI review UI on localhost. | — | — |
| [serve_symbols_review.py](serve_symbols_review.py) | Serve the CubeOCC symbol classification review page. | — | — |
| [svm_cv_report.py](svm_cv_report.py) | SVM cross-validation with linear / poly2 / rbf kernels. | cell_error_report | compare_feature_reduction, explore_hardware_features, export_linear_rule |
| [test_build_rgb_dataset.py](test_build_rgb_dataset.py) | Regression tests for build_rgb_dataset | build_rgb_dataset | — |
| [test_export_rgb_integer.py](test_export_rgb_integer.py) | Regression tests for export_rgb_integer | export_rgb_integer | — |
| [test_label_rgb_pilot.py](test_label_rgb_pilot.py) | Fail-closed tests for reference association and RGB metadata boundaries. | label_rgb_pilot | — |
| [test_prepare_rgb_pilot.py](test_prepare_rgb_pilot.py) | Geometry regressions: independently projected colored grid and missing BR. | prepare_monitor_capture, prepare_rgb_pilot | — |
| `test_svm_eval.py` (local only) | Regression tests for svm_eval | — | — |
| [test_train_rgb_models.py](test_train_rgb_models.py) | Regression tests for train_rgb_models | train_rgb_models | — |
| [train_rgb_models.py](train_rgb_models.py) | Select RGB models on development capture groups, then evaluate frozen models. | build_rgb_dataset, label_rgb_pilot | check_rgb_frame_results, export_rgb_integer, prepare_rgb_frame_vectors, evaluate_calibration, rgb_corpus_sim, test_train_rgb_models |
| [train_v2_svm.py](train_v2_svm.py) | Train the historical V2 SVM | — | — |
| [visualize_directional_pca30.py](visualize_directional_pca30.py) | Visual atlas and 2D/3D divider slices for the directional PCA30 model. | compare_directional_pca_lda, explore_directional_neighbors | — |
| [tests/test_rgb_calibration_entry.py](tests/test_rgb_calibration_entry.py) | Verify legacy entry and calibration paths | evaluate_rgb_calibration, review_rgb_failures, rgb.evaluate_calibration | unittest discovery |
