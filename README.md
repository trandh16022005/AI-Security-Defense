# AI-Security-Defense

**AI-Security-Defense** là repository nghiên cứu và phát triển các cơ chế bảo vệ ứng dụng AI. Codebase hiện tại tập trung vào **PI-Defense** – phát hiện và giảm thiểu tấn công Prompt Injection trên ứng dụng sử dụng mô hình ngôn ngữ lớn (LLM).

Dự án hướng đến việc xây dựng, kiểm thử và đánh giá một pipeline phòng thủ nhiều lớp, từ bộ phát hiện dựa trên machine learning đến middleware, API lab hai máy và bộ công cụ đánh giá red-team có kiểm soát.

> **Trạng thái:** Research prototype. Dự án phục vụ nghiên cứu và kiểm thử trong môi trường được phép; không phải giải pháp bảo đảm an toàn tuyệt đối hoặc hệ thống đã được chứng nhận để triển khai production.

## Mục tiêu

- Nghiên cứu khả năng phát hiện Prompt Injection trên dữ liệu đa nguồn và đa ngôn ngữ.
- So sánh các phương pháp classical ML và neural models theo giao thức đánh giá có kiểm soát.
- Xây dựng lớp bảo vệ cho đầu vào, tài liệu ngữ cảnh và đầu ra của chatbot.
- Đánh giá bypass, false-positive, robustness và latency.
- Cung cấp API lab để kiểm thử black-box/gray-box trong môi trường hai máy.
- Lưu metadata, hash, cấu hình và provenance nhằm hỗ trợ tái lập thí nghiệm.

## Tính năng chính

### 1. Data pipeline và reproducibility

- Cấu hình thí nghiệm bằng YAML.
- RNG có seed và quy trình chia train/validation/test.
- Nạp dữ liệu deepset và corpus đa nguồn M9.
- Kiểm tra trùng lặp, nhãn, hash và nguồn dữ liệu.
- Tách kết quả full, overnight, quick và fixture để tránh nhầm lẫn khi báo cáo.

### 2. Model training và evaluation

Các họ mô hình được hỗ trợ trong pipeline gồm:

- Logistic Regression
- Linear SVM
- Random Forest
- SGD
- TextCNN
- DistilBERT
- BERT

Các phép đánh giá bao gồm precision, recall, F1, ROC-AUC, PR-AUC, calibration, false-positive rate, latency và adversarial robustness. Ngưỡng quyết định được lựa chọn trên validation; test được giữ riêng cho đánh giá.

### 3. Multi-layer defense và chatbot integration

- `ClassifierGuard` tích hợp detector đã huấn luyện vào middleware.
- Kiểm tra riêng nội dung người dùng và tài liệu ngữ cảnh.
- Output filtering trước khi trả phản hồi cho người dùng.
- Tích hợp Ollama qua loopback.
- Web Chat hỗ trợ phiên người dùng và tải tệp để quét nội dung trích xuất.
- API có cơ chế xác thực, giới hạn request và kiểm soát phiên theo cấu hình.

### 4. Red-team và evaluation lab

- Thí nghiệm obfuscation/bypass và false-positive.
- Đánh giá indirect prompt injection và output filtering.
- Adversarial training và anomaly detection.
- Khai phá luật kết hợp.
- Bộ đánh giá client cho lab hai máy, có giới hạn ngân sách truy vấn.
- Báo cáo và biểu đồ được dựng từ artifact đã lưu.

Các phép đo dùng fixture hoặc phản hồi mô phỏng được đánh dấu riêng; không được diễn giải chúng thành kết quả đánh giá LLM thực tế.

## Kiến trúc tổng quan

```text
                 ┌─────────────────────────────┐
                 │       Data & Config         │
                 │ datasets / YAML / RNG       │
                 └──────────────┬──────────────┘
                                │
                                ▼
                 ┌─────────────────────────────┐
                 │     Training & Evaluation   │
                 │ classical ML / neural       │
                 │ validation / test / metrics │
                 └──────────────┬──────────────┘
                                │
                                ▼
                 ┌─────────────────────────────┐
                 │       Defense Pipeline      │
                 │ input guard / context guard │
                 │ middleware / output filter │
                 └──────────────┬──────────────┘
                                │
                                ▼
                 ┌─────────────────────────────┐
                 │       Chat/API Lab          │
                 │ Web Chat / FastAPI / Ollama │
                 └──────────────┬──────────────┘
                                │
                                ▼
                 ┌─────────────────────────────┐
                 │   Red-team & Reporting      │
                 │ client tests / artifacts    │
                 │ metrics / reports           │
                 └─────────────────────────────┘
```

## Công nghệ

- Python 3.11+
- `uv` – quản lý môi trường và dependency
- scikit-learn – classical machine learning
- PyTorch và Hugging Face Transformers – các mô hình neural tùy chọn
- FastAPI – API và Web Chat service
- Ollama – chạy LLM cục bộ
- pytest, Ruff và mypy – kiểm thử, lint và static type checking

Các dependency tùy chọn được khai báo trong `pyproject.toml`. Không cần cài toàn bộ extra để chạy các pipeline classical cơ bản.

## Bắt đầu nhanh

### Yêu cầu

- Windows PowerShell hoặc môi trường tương thích.
- Python 3.11 trở lên.
- `uv`.
- Kết nối mạng ở lần đầu tải các dataset/model cần thiết; một số pipeline hỗ trợ chạy offline từ cache đã chuẩn bị.

### Cài đặt

Chạy tại thư mục gốc repository:

```powershell
uv sync --locked --extra dev
```

Nếu muốn dùng lệnh cài editable được hỗ trợ trong môi trường hiện tại:

```powershell
uv pip install -e ".[dev]"
```

### Kiểm tra mã nguồn

```powershell
uv run ruff check .
uv run mypy --strict src
uv run pytest
```

### Chạy pipeline quick

```powershell
uv run python experiments/run_all.py --quick
uv run python experiments/report.py
```

Quick/fixture dùng dữ liệu nhỏ hoặc thành phần mô phỏng để kiểm tra luồng thực thi. **Không dùng kết quả quick/fixture để kết luận hiệu quả của mô hình trên dữ liệu đầy đủ hoặc LLM thực tế.**

## Chạy các thành phần tùy chọn

### Neural models

```powershell
uv sync --locked --extra dev --extra transformer
uv run --extra transformer python experiments/train_models.py --models textcnn distilbert bert
```

### API service và lab

```powershell
uv sync --locked --extra dev --extra service
```

Thiết lập Victim API, Ollama, địa chỉ LAN, token và cấu hình máy A/máy B được mô tả trong:

- [Victim setup](docs/VICTIM_SETUP.md)
- [Web Chat LAN](docs/WEB_CHAT_LAN.md)
- [Two-machine setup](docs/two_machine_setup.md)
- [Threat model](docs/threat_model.md)

Không mở Ollama trực tiếp ra mạng LAN. Theo cấu hình dự án, Ollama được giữ ở loopback trên máy chạy service.

## Cấu trúc repository

```text
.
├── configs/       # Cấu hình pipeline, model và lab
├── data/          # Dataset, cache và hướng dẫn nguồn dữ liệu
├── docs/          # Runbook, thiết kế, threat model và báo cáo
├── experiments/   # Training, evaluation và red-team experiments
├── results/       # Artifact, metrics, metadata và figures
├── scripts/       # Script hỗ trợ Windows/lab
├── src/pidefense/ # Source code của PI-Defense
├── tests/         # Unit và integration tests
├── pyproject.toml
├── uv.lock
└── README.md
```

## Tài liệu

| Tài liệu | Nội dung |
| --- | --- |
| [Runbook](docs/RUNBOOK.md) | Hướng dẫn chạy pipeline và các mốc thí nghiệm |
| [Specification](SPEC.md) | Đặc tả và cấu hình dự án |
| [Design decisions](docs/decisions.md) | Các quyết định thiết kế |
| [Threat model](docs/threat_model.md) | Phạm vi, giả định và giới hạn an ninh |
| [Remote training](docs/remote_training.md) | Huấn luyện GPU/Colab và chuyển checkpoint |
| [Two-machine setup](docs/two_machine_setup.md) | Thiết lập lab hai máy |
| [Victim setup](docs/VICTIM_SETUP.md) | Khởi chạy Victim API |
| [Web Chat LAN](docs/WEB_CHAT_LAN.md) | Truy cập Web Chat trong mạng lab |
| [Research report](docs/bao_cao.md) | Báo cáo tổng hợp được sinh từ artifact |
| [Overnight report](docs/OVERNIGHT_REPORT.md) | Tổng kết các lượt chạy overnight |

## Reproducibility và diễn giải kết quả

Mỗi thí nghiệm có thể lưu cấu hình, seed, phiên bản thư viện, commit, trạng thái working tree, hash mã nguồn, nguồn dữ liệu và thông tin split trong metadata đi kèm artifact.

Khi đọc kết quả, cần phân biệt:

- **Full:** chạy theo cấu hình đầy đủ của thí nghiệm.
- **Overnight:** ngân sách tính toán giới hạn; không đồng nghĩa với full.
- **Quick/fixture:** kiểm tra luồng bằng dữ liệu nhỏ hoặc thành phần mô phỏng.
- **Live:** có gọi backend/model thực tế; cần kiểm tra metadata và trạng thái từng trial.

Không so sánh trực tiếp các kết quả nếu protocol, split, checkpoint, budget hoặc môi trường thực thi khác nhau. Các chỉ số tự động và heuristic cần được diễn giải theo giới hạn đã ghi trong metadata và báo cáo.

## Giới hạn và sử dụng có trách nhiệm

- Prompt Injection là bài toán đang tiếp tục được nghiên cứu; không có bộ lọc đơn lẻ nào bảo đảm chặn mọi biến thể.
- Kết quả trên một dataset hoặc một protocol không chứng minh khả năng tổng quát hóa sang nguồn dữ liệu khác.
- Fixture, canned response và mock backend chỉ kiểm tra logic tích hợp, không chứng minh hiệu quả trên LLM sống.
- Chỉ chạy red-team test trên hệ thống do bạn sở hữu hoặc được cho phép kiểm thử.
- Không đưa API key, token, mật khẩu, dữ liệu cá nhân hoặc nội dung nhạy cảm vào Git.
- Chỉ nạp checkpoint/joblib/pickle từ nguồn tin cậy.

Đây là dự án nghiên cứu và học tập, không thay thế đánh giá an ninh độc lập, kiểm soát vận hành hoặc quy trình bảo vệ dữ liệu khi triển khai hệ thống AI thực tế.

## License

Chưa xác định license phân phối cho repository. Vui lòng kiểm tra license và điều kiện sử dụng riêng của từng dataset, model checkpoint và tài nguyên bên thứ ba trước khi sử dụng hoặc phân phối.
