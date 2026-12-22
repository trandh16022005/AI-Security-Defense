# Nguồn số liệu và hình minh họa

Báo cáo dùng các tập cố định và kết quả gốc của E09 CPUFULL. Mọi đường dẫn dưới đây tính từ gốc repository. Bảng kết quả làm tròn khi trình bày, còn CSV lưu giá trị trước làm tròn.

## Bảng và số liệu trong nội dung

| Vị trí | Nguồn trong repository | Cách sử dụng |
|---|---|---|
| Bảng 1, từ viết tắt | `src/pidefense/eval/metrics.py`, `experiments/e09_model_comparison.py`, `pyproject.toml` | Thuật ngữ sử dụng trong đề tài. |
| Bảng 2, dữ liệu M9 | [`results/tables/data_stats.csv`](../../results/tables/data_stats.csv), [`src/pidefense/data/sources.json`](../../src/pidefense/data/sources.json), `experiments/m9_data.py` | Cộng trường `count` theo nguồn và nhãn trong các hàng `split=all`. Định dạng và ánh xạ nhãn lấy từ registry. |
| Lược đồ và ví dụ tại mục 2.2.1 | `src/pidefense/data/schema.py`, `src/pidefense/data/multisource.py`, `data/raw/deepset_sample.csv`, `data/raw/optimization/development_v3.csv`, [`data/benign_corpus/benign_queries.csv`](../../data/benign_corpus/benign_queries.csv) | Các cột theo lược đồ và tiêu đề CSV. Ví dụ lấy từ hàng lành `benign:001`. |
| Bảng 3, chia tập và phân bố nhãn | [`results/tables/data_stats.csv`](../../results/tables/data_stats.csv), [`results/tables/data_stats_source_held_out.csv`](../../results/tables/data_stats_source_held_out.csv), `configs/data_multisource.yaml`, `configs/data_source_held_out.yaml`, `src/pidefense/data/splits.py`, `src/pidefense/data/multisource.py` | Cộng `count` theo tập và nhãn. Seed, tỷ lệ và nguồn giữ riêng lấy từ cấu hình và mã chia tập. |
| Bảng 4 và cấu hình mục 2.2.5 | `src/pidefense/features/tfidf.py`, `src/pidefense/models/extended.py`, `src/pidefense/models/neural.py`, `configs/compute_cpu_full.yaml`, `configs/model_svm.yaml`, `configs/model_sgd.yaml`, `configs/model_textcnn.yaml`, `experiments/train_models.py`, `results/tables/m10_random_stratified_svm_training_log_cpufull.metadata.json` | Kiến trúc, siêu tham số, chính sách dừng sớm, phiên bản thư viện và số luồng. |
| Bảng 5, test phân tầng | [`results/tables/e09_random_stratified_cpufull.csv`](../../results/tables/e09_random_stratified_cpufull.csv), `results/tables/e09_random_stratified_cpufull.metadata.json` | Điểm cuối tại ngưỡng E09 đã chốt. |
| Bảng 6, test giữ riêng nguồn | [`results/tables/e09_source_held_out_cpufull.csv`](../../results/tables/e09_source_held_out_cpufull.csv), `results/tables/e09_source_held_out_cpufull.metadata.json` | Điểm cuối tại ngưỡng E09 đã chốt. |
| Các chỉ số dẫn xuất của Bảng 5–6 | [`results/tables/bao_cao_e09_test.csv`](../../results/tables/bao_cao_e09_test.csv), [`experiments/bao_cao_e09.py`](../../experiments/bao_cao_e09.py) | Accuracy, Precision, Recall, F1, F1 macro, FPR và FNR tính từ TP, TN, FP, FN. Đối chiếu mã băm bảng gốc với metadata E09 trước khi đọc. |
| Bảng 7, thời gian, độ trễ và kích thước | `results/tables/m10_{random_stratified,source_held_out}_{svm,sgd,textcnn}_training_log_cpufull.csv`, [`results/tables/bao_cao_e09_test.csv`](../../results/tables/bao_cao_e09_test.csv), `experiments/e09_model_comparison.py`, `src/pidefense/models/extended.py`, `src/pidefense/models/neural.py` | Thời gian là cột `seconds` của hàng cuối. Độ trễ và kích thước lấy từ E09. Phạm vi đồng hồ phụ thuộc triển khai từng mô hình. |
| Bảng 8, lỗi SVM theo nguồn | [`results/tables/e09_source_held_out_within_source_cpufull.csv`](../../results/tables/e09_source_held_out_within_source_cpufull.csv) | Chọn hai hàng `model=svm` và giữ nguyên số đếm theo nguồn. |
| Bảng 9, lựa chọn trên validation | [`results/tables/bao_cao_e09_validation.csv`](../../results/tables/bao_cao_e09_validation.csv), `results/tables/bao_cao_e09.metadata.json`, `experiments/bao_cao_e09.py`, `experiments/train_models.py` | Chọn các hàng `point=frozen_e09` sau khi chấm lại validation bằng checkpoint gốc. Ngưỡng và thành viên được đối chiếu với hồ sơ E09. |
| Bảng 10, Web Chat XLM-RoBERTa A | [`results/multilingual_v3/A/xlm-roberta-base-evaluation/e09_comparison.csv`](../../results/multilingual_v3/A/xlm-roberta-base-evaluation/e09_comparison.csv), `results/multilingual_v3/A/xlm-roberta-base-evaluation/metadata.json`, `experiments/evaluate_multilingual_v3.py`, `docs/decisions.md` | Chọn các hàng toàn tập và tiếng Việt. Ngưỡng, FPR và recall trên validation lấy từ `validation_operating_point`. |
| Đánh đổi ứng viên hai tầng | [`results/web_chat_hardening/run/test_metrics.csv`](../../results/web_chat_hardening/run/test_metrics.csv), `docs/WEB_CHAT_HARDENING.md` | Đối chiếu FPR và recall của cấu hình A với ứng viên trên hai tập test trong vòng hardening. |
| Bảng 11 và chức năng Chương 3 | `pyproject.toml`, `src/pidefense/middleware/`, `src/pidefense/service/{app,core,web_routes,web_auth,file_routes,file_scan}.py`, `src/pidefense/demo/ollama_client.py`, `docs/VICTIM_SETUP.md`, `docs/B5_B7_STATUS.md`, `results/tables/handover_report_data.json` | Công nghệ, chức năng theo vai trò, các lớp phòng thủ và phạm vi bằng chứng lab. |

## Hình

Tất cả PNG trong [`figures/`](figures/) do [`scripts/ve_bieu_do_bao_cao.py`](../../scripts/ve_bieu_do_bao_cao.py) sinh ở 300 dpi. Màu mô hình được dùng thống nhất giữa các biểu đồ.

| Hình | PNG | Nguồn |
|---|---|---|
| 1 | `01_quy_trinh_ai.png` | Sáu khối theo yêu cầu báo cáo và luồng trong `src/pidefense/data/splits.py`, `src/pidefense/models/{extended,neural}.py`, `experiments/{train_models,e09_model_comparison}.py`. |
| 2 | `02_phan_bo_nhan.png` | Hai CSV thống kê M9 của Bảng 3. |
| 3 | `03_precision_recall_f1.png` | `results/tables/bao_cao_e09_test.csv`. |
| 4 | `04_theo_epoch.png` | `results/tables/m10_random_stratified_sgd_training_log_cpufull.csv`, `results/tables/m10_random_stratified_textcnn_training_log_cpufull.csv`. Dùng `train_loss`, `val_loss`, `val_f1`, `epoch` và dấu chọn checkpoint của TextCNN. |
| 5 | `05_learning_curve.png` | [`results/tables/bao_cao_svm_learning_curve.csv`](../../results/tables/bao_cao_svm_learning_curve.csv), `results/tables/bao_cao_svm_learning_curve.metadata.json`, `results/tables/e08_{random_stratified,source_held_out}_full.csv`. |
| 6 | `06_confusion_matrix.png` | TP, TN, FP và FN trong `results/tables/bao_cao_e09_test.csv`. Độ đậm chuẩn hóa theo nhãn thật. |
| 7 | `07_roc.png` | `results/tables/e09_{random_stratified,source_held_out}_roc_cpufull.csv`. AUC từ `results/tables/bao_cao_e09_test.csv`. |
| 8 | `08_precision_recall.png` | `results/tables/e09_{random_stratified,source_held_out}_pr_cpufull.csv`. |
| 9 | `09_f1_theo_nguong.png` | [`results/tables/bao_cao_e09_validation_curve.csv`](../../results/tables/bao_cao_e09_validation_curve.csv) và ngưỡng trong `results/tables/bao_cao_e09_validation.csv`. |
| 10 | `10_do_tre.png` | `latency_mean_ms` và `latency_p95_ms` trong `results/tables/bao_cao_e09_test.csv`. |

Logo bìa trích từ trang 1 của `docs/bao_cao/mau_dinh_dang.pdf`. Bố cục tham chiếu PowerPoint `FORM_BAOCAO.pptx` trong thư mục học phần.

## Tái tạo kết quả bổ sung

Từ gốc repo, với các phụ thuộc và dữ liệu E09 đã có sẵn, chạy trong PowerShell:

```powershell
uv run --offline --no-sync --no-env-file python experiments/bao_cao_e09.py
uv run --offline --no-sync --no-env-file python experiments/bao_cao_svm_learning_curve.py
uv run --offline --no-sync --no-env-file python scripts/ve_bieu_do_bao_cao.py
```

`bao_cao_e09.py` dẫn xuất số liệu test từ các bảng đã lưu và chỉ suy luận trên validation. `bao_cao_svm_learning_curve.py` tạo tập con train lồng nhau theo nhãn ở năm mức ngân sách, dùng cùng seed gốc, TF-IDF và LinearSVC của CPUFULL. Mỗi điểm chạy ở ngưỡng cố định `0.5` trên validation, với checkpoint tạm trong bộ nhớ. Hai script ghi đầu ra riêng có tiền tố `bao_cao_` và metadata chứa cấu hình, seed, commit, phiên bản thư viện và SHA-256.
