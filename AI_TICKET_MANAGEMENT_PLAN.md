# AI Ticket Management System — MVP Plan & Codex Execution Brief

**Mục tiêu:** Xây dựng một dự án Full-stack có tích hợp AI, quy trình SDLC đầy đủ và có thể demo để bổ sung vào CV/Portfolio.

**Timebox:** 1 ngày làm việc (~8 giờ). Đây là mục tiêu ước tính, không phải cam kết hoàn thành.

**Vai trò:** Owner = người dùng; Codex = Developer kiêm phân tích tính khả thi; Independent Reviewer = ChatGPT/Claude hoặc subagent độc lập nếu khả dụng.

**Yêu cầu đối với Codex:** Đọc toàn bộ file này, kiểm tra môi trường và repository thực tế, đánh giá tính khả thi, lập kế hoạch triển khai cụ thể, sau đó thực hiện MVP theo các gate bên dưới. Không chỉ trả lời bằng bản phân tích hoặc sinh code mẫu.

---

## 1. Project overview

### 1.1. Bài toán

Nhân viên Customer Support cần quản lý các yêu cầu hỗ trợ (Ticket), theo dõi trạng thái và giảm thời gian đọc, phân loại, đánh giá mức độ ưu tiên của từng yêu cầu.

### 1.2. Giải pháp

Ứng dụng web cho phép người dùng tạo, xem, cập nhật và xóa Ticket. Người dùng có thể yêu cầu AI phân loại Ticket, đề xuất mức độ ưu tiên và tạo bản tóm tắt. Dashboard hiển thị số lượng Ticket theo trạng thái và độ ưu tiên.

### 1.3. Phạm vi MVP

| Module | Chức năng bắt buộc |
|---|---|
| Ticket Management | CRUD, danh sách, chi tiết, lọc theo status/priority |
| AI Classification | Phân loại category, priority và summary theo yêu cầu của người dùng |
| Dashboard | Tổng số Ticket, thống kê theo status/priority |

Một đối tượng người dùng duy nhất: Support Staff. Đây là ứng dụng local demo, không phải hệ thống production đa người dùng.

**Ngoài phạm vi:** Authentication/Authorization, RBAC, multi-tenant, RAG, Multi-Agent, chatbot, gửi email, notification, upload file, streaming, background jobs, cloud deployment, microservices, Docker/Kubernetes, audit log phức tạp, vector database.

AI Classification là AI Integration có kiểm soát, không gọi đây là Autonomous AI Agent. Không bổ sung Agent chỉ để tăng số lượng công nghệ trên CV.

## 2. Tech stack và constraints

| Thành phần | Công nghệ đề xuất |
|---|---|
| Frontend | ReactJS + TypeScript + Vite, CSS đơn giản |
| Backend | Python + FastAPI |
| Database | SQLite + SQLAlchemy |
| AI provider | Gemini API, qua một interface/adapter đơn giản |
| API contract | OpenAPI 3.0.x (ưu tiên 3.0.3), Swagger UI |
| Testing | Pytest, FastAPI TestClient; mock/fake AI provider |
| Design documents | Markdown + Mermaid; OpenAPI YAML |
| Version control | Git |

- Ưu tiên kiến trúc 3-tier trong backend: Presentation → Business Logic → Data Access. Không tách thành 3 services triển khai độc lập.
- Dùng versions tương thích với môi trường thực tế; ghi lại versions và lý do lựa chọn, khóa dependencies ở mức phù hợp. Không tự nâng cấp Python/Node toàn hệ thống.
- Dùng `.venv` riêng và dependencies frontend cục bộ. Chỉ cài dependencies cần thiết; tuân thủ sandbox/approval của môi trường.
- Không tự đổi stack, database hay phạm vi nếu chưa được Owner phê duyệt.
- Không bổ sung framework UI nặng hoặc dependency không cần thiết.
- Documentation phải phản ánh implementation thực tế, không tạo diagram chỉ để đủ số lượng.

## 3. Phase 0 — Feasibility assessment (trước khi code)

1. Đọc `AGENTS.md` và các tài liệu hiện có nếu repository đã tồn tại. Kiểm tra thư mục, branch, `git status`, uncommitted changes; không ghi đè công việc của Owner.
2. Xác minh Python, Node.js, npm, Git, khả năng tạo virtual environment, quyền đọc/ghi và khả năng cài dependencies. Không in nội dung `.env` hay secrets.
3. Kiểm tra khả năng xây dựng đủ artifacts: INVEST requirements, IA/screens/UI, C4, ERD, OpenAPI 3.0, folder structures, UML, code và tests.
4. Xác minh khả năng tương thích FastAPI/OpenAPI 3.0.x: không mặc định spec sinh tự động là 3.0. Không chỉ đổi trường version nếu schema vẫn dùng cấu trúc OpenAPI 3.1/JSON Schema không tương thích. Chọn hướng sinh spec hợp lệ hoặc dùng contract 3.0.x canonical phục vụ Swagger, có kiểm tra drift.
5. Đánh giá Gemini integration: SDK, model/config, structured response, timeout, khả năng dùng mock offline. Không gọi live API trong bước feasibility; không yêu cầu key để hoàn thành MVP offline.
6. Phân tích dependencies giữa tasks, ước lượng thời gian, rủi ro, cách giảm scope nếu cần; ghi các giả định và quyết định vào báo cáo.

Tạo `docs/FEASIBILITY.md` gồm môi trường đã kiểm tra, findings, task estimates, risks, mitigation, blockers, recommendation và kết luận:

- **GO:** MVP khả thi; tiếp tục tự động sang các phase sau.
- **GO WITH CONDITIONS:** MVP offline khả thi nhưng có hạn chế (ví dụ không có API key hoặc không được phép chạy live). Tiếp tục phần khả thi, ghi rõ điều kiện chưa xác minh.
- **NO-GO:** Có blocker thực sự làm mất khả năng hoàn thành core MVP. Báo rõ bằng chứng, phần vẫn làm được và lựa chọn cần Owner quyết định. Không tự ý thay stack hoặc giả lập kết quả.

Không cần chờ Owner duyệt lại sau mỗi phase nếu vẫn trong phạm vi đã giao. Chỉ dừng ở quyết định làm thay đổi scope/architecture, hành động cần permission hoặc blocker không thể tự xử lý. Các hành động live API, push/public/release phải được Owner cho phép riêng.

## 4. Phase 1 — Requirements theo INVEST

Viết `docs/requirements.md` bao gồm business goals, actors, scope, functional/non-functional requirements, user stories, acceptance criteria (Given/When/Then) và traceability IDs. Mỗi story phải được đánh giá theo Independent, Negotiable, Valuable, Estimable, Small, Testable; chia story nếu quá lớn. Independent không có nghĩa là phủ nhận dependency dữ liệu/setup thực tế: ghi rõ các dependency đó.

Các story baseline dưới đây cần được Codex chuẩn hóa, không mở rộng scope tùy ý:

| ID | User story | Acceptance criteria tối thiểu |
|---|---|---|
| US-01 | Là Support Staff, tôi muốn tạo Ticket để ghi nhận yêu cầu | Title và description hợp lệ; lưu được; status mặc định OPEN; priority mặc định MEDIUM; category/summary có thể chưa có; trả 201; không gọi AI lúc tạo |
| US-02 | Tôi muốn xem và lọc danh sách Ticket để tìm yêu cầu cần xử lý | Trả danh sách (kể cả rỗng), lọc status/priority riêng lẻ và kết hợp; sắp xếp mới nhất trước, ổn định theo id khi trùng thời điểm |
| US-03 | Tôi muốn xem chi tiết Ticket để hiểu yêu cầu | Trả đúng Ticket; ID không tồn tại trả 404 |
| US-04 | Tôi muốn cập nhật Ticket để quản lý tiến độ | PATCH cập nhật trường được phép; không làm mất dữ liệu còn lại; status/priority/category hợp lệ; ID không tồn tại trả 404 |
| US-05 | Tôi muốn xóa Ticket không còn cần thiết | UI yêu cầu xác nhận; API xóa trả 204, sau đó GET trả 404 |
| US-06 | Tôi muốn AI đề xuất category, priority và summary để xử lý nhanh hơn | AI output được validate; kết quả hợp lệ được lưu cùng Ticket; hiển thị kết quả; lỗi AI không ghi đè dữ liệu đang có; người dùng có thể thử lại |
| US-07 | Tôi muốn xem số liệu tổng quan để biết khối lượng công việc | Thống kê total, by_status, by_priority đúng với database, kể cả khi database rỗng |

**Business rules:**
- Status: `OPEN`, `IN_PROGRESS`, `RESOLVED`; cho phép thay đổi giữa các trạng thái trong MVP.
- Priority: `LOW`, `MEDIUM`, `HIGH`.
- Category seed: `TECHNICAL`, `BILLING`, `ACCOUNT`, `OTHER` (có thể chưa phân loại).
- Title: 1–120 ký tự sau trim; description: 1–2000; summary do AI tạo tối đa 300 ký tự; dữ liệu không hợp lệ bị từ chối.
- Người dùng có thể sửa title, description, status, priority và category. Summary chỉ do classification tạo; nếu title/description thay đổi, xóa summary và metadata classification cũ, tránh hiển thị kết quả AI lỗi thời. Category/priority giữ nguyên như lựa chọn hiện có cho đến khi người dùng/AI cập nhật lại.
- AI chỉ được chạy khi người dùng bấm Classify; trả về đề xuất đã validate và lưu vào Ticket, người dùng được sửa category/priority sau đó. Không thay status bằng AI.
- Không thêm dữ liệu thật hoặc PII vào seed/demo.

**Non-functional requirements:**
- Chạy local, không cần mạng/API key để demo chế độ mock sau khi đã cài dependencies.
- UI có loading, empty, error states; nút classify chống bấm lặp trong khi request đang chạy.
- API có validation, lỗi nhất quán, timeout hữu hạn khi dùng provider thật. Không leak key, stack trace hoặc raw provider response vào UI.
- Không khẳng định performance, security hoặc production readiness khi chưa có bằng chứng.

## 5. Phase 2 — Information Architecture, screens hierarchy, UI/UX

Tạo `docs/uiux.md` với thứ tự:

1. **Information Architecture:** nhóm thông tin Dashboard, Tickets, Ticket Detail, Create/Edit.
2. **Screen Hierarchy:** sơ đồ điều hướng, routes, modal, entry/exit points.
3. **Wireframes:** low-fidelity cho cả 3 màn hình, gồm loading/empty/error/success states.
4. **UI/UX:** layout, typography, spacing, status/priority indicators, accessible labels, validation messages, responsive cơ bản. Ưu tiên giao diện dễ demo thay vì animation.

| Screen | Route/UI | Nội dung |
|---|---|---|
| Dashboard | `/` | Total, counters theo status và priority, link đến danh sách Ticket |
| Ticket List | `/tickets` | Bảng Ticket, status/priority filters, nút Create Ticket |
| Ticket Detail | `/tickets/:id` | Title, description, status, priority, category, summary, AI mode, Edit, Classify, Delete |
| Create/Edit | Modal hoặc form trong các screen trên | Không thêm screen riêng nếu không cần |

AI mode phải hiển thị rõ `Mock/Demo` hoặc `Gemini` dựa trên thông tin kết quả thật của backend; không gọi mock là kết quả Gemini. Tại UI phải có thông báo rõ khi classify dùng provider thật (nội dung Ticket có thể được gửi tới provider bên ngoài).

## 6. Phase 3 — System architecture, database, API và UML

Thiết kế và lưu tài liệu trước khi viết implementation. Đảm bảo tất cả diagram sử dụng cùng tên component, field, method và endpoint với folder structure và code.

### 6.1. C4 Model (C1, C2, C3)

Tạo `docs/architecture.md` bằng Mermaid hoặc công cụ tương đương có source text kiểm tra được:

- **C1 – System Context:** Support Staff, AI Ticket Management System, Gemini API (external, optional).
- **C2 – Container:** React SPA, FastAPI application, SQLite datastore; giao tiếp HTTP/JSON, SQL và HTTPS/JSON với Gemini.
- **C3 – Component (Backend):** TicketController/Router, DashboardController/Router, TicketService, DashboardService, AIClassifier, GeminiClassifier/MockClassifier, TicketRepository, CategoryRepository (nếu cần), DB session. Thể hiện chiều dependency Presentation → Business Logic → Data Access; AI provider adapter không gọi database.

C4 container không đồng nghĩa với Docker container. C4 Code level không bắt buộc; UML Class Diagram ở dưới đáp ứng nhu cầu thiết kế code.

### 6.2. Database Design

Tạo `docs/erd.md` gồm ERD, relationships, data dictionary, constraints và init/seed strategy.

**`categories`**: `id` (PK), `code` (unique, not null), `name` (not null).

**`tickets`**: `id` (PK), `title`, `description`, `status`, `priority`, `category_id` (nullable FK), `summary` (nullable), `classification_source` (nullable, MOCK/GEMINI), `classified_at` (nullable), `created_at`, `updated_at`.

Quan hệ: một Category có nhiều Ticket; một Ticket thuộc tối đa một Category. Dùng UTC timestamp, seed categories idempotent, bật và kiểm tra SQLite foreign keys. Chỉ thêm index khi có lý do; không thêm bảng không cần thiết. API nhận/trả category code, repository/service ánh xạ tới FK; category codes cố định, không cần CRUD category.

### 6.3. API design — OpenAPI 3.0.x

Tạo `docs/openapi.yaml` hợp lệ theo OpenAPI 3.0.x, gồm paths, operationId, request/response schema, enums, examples, required/nullable fields, error schemas, query parameters và response status codes. Dùng Swagger UI `/docs`, schema endpoint `/openapi.json` hoặc URL contract tương đương được ghi trong README.

| Method | Path | Success | Errors chính |
|---|---|---|---|
| POST | `/tickets` | 201, Ticket | 422 |
| GET | `/tickets` | 200, danh sách | 422 (filter invalid) |
| GET | `/tickets/{id}` | 200, Ticket | 404, 422 |
| PATCH | `/tickets/{id}` | 200, Ticket | 404, 422 |
| DELETE | `/tickets/{id}` | 204, no body | 404, 422 |
| POST | `/tickets/{id}/classify` | 200, updated Ticket | 404, 422, 502/503/504, 409 nếu có stale update guard |
| GET | `/dashboard/stats` | 200, stats | 500 nếu lỗi nội bộ |

- Dùng status 422 cho input/schema validation; 404 cho Ticket không tồn tại. Nếu provider trả dữ liệu sai hoặc upstream error, trả 502; cấu hình/provider không sẵn sàng, 503; timeout, 504. Không tự fallback sang mock khi đã chọn Gemini.
- Error format phải được xác định thống nhất trong contract (có thể chuẩn hóa FastAPI validation errors hoặc mô tả chính xác format thực tế; không tạo contract mâu thuẫn runtime).
- `POST /tickets`: title, description; status/priority mặc định, category/summary null.
- `GET /tickets`: query `status`, `priority` (optional); trả `Ticket[]`; không pagination trong demo local nhỏ.
- `PATCH`: chỉ nhận allowed fields, không nhận id, timestamps, AI metadata; phân biệt omitted và explicit null cho category; từ chối payload rỗng và unknown fields theo contract.
- `Ticket`: id, title, description, status, priority, category (code hoặc null), summary, classification_source, classified_at, created_at, updated_at.
- Stats: `{total, by_status, by_priority}`; luôn có tất cả status/priority keys với số nguyên không âm.
- Mọi thay đổi API phải cập nhật YAML và tests. Validate spec bằng tool phù hợp OpenAPI 3.0.x, kiểm tra Swagger hiển thị đúng contract, và test tối thiểu sự phù hợp giữa routes, schemas, status codes và response thực tế. Nếu chưa validate được, ghi BLOCKED thay vì PASS.

### 6.4. Folder structures (baseline)

```text
ai-ticket-management/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   └── tickets/
│   │   ├── pages/
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── TicketListPage.tsx
│   │   │   └── TicketDetailPage.tsx
│   │   ├── services/           # HTTP client, ticket/dashboard APIs
│   │   ├── hooks/              # Chỉ tạo nếu cần tái sử dụng logic
│   │   ├── types/
│   │   ├── styles/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── .env.example
├── backend/
│   ├── app/
│   │   ├── controllers/        # Tier 1: HTTP routers
│   │   ├── services/           # Tier 2: business logic
│   │   │   └── ai/             # Classifier interface + adapters
│   │   ├── repositories/       # Tier 3: data access
│   │   ├── models/             # ORM entities
│   │   ├── schemas/            # Pydantic DTOs
│   │   ├── database.py
│   │   ├── config.py
│   │   └── main.py
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   ├── requirements.txt
│   └── .env.example
├── docs/
│   ├── FEASIBILITY.md
│   ├── requirements.md
│   ├── uiux.md
│   ├── architecture.md
│   ├── erd.md
│   ├── openapi.yaml
│   ├── class-diagram.md
│   ├── sequence-diagrams.md
│   ├── TEST_REPORT.md
│   ├── PROGRESS.md
│   └── HANDOFF.md
├── AGENTS.md
├── .gitignore
└── README.md
```

Tên file/class cụ thể có thể tinh chỉnh vì lý do kỹ thuật nhỏ nhưng phải ghi lại trong `docs/PROGRESS.md` và đồng bộ tài liệu. Không tạo thư mục rỗng, generic BaseRepository hay abstraction chưa có nhu cầu.

### 6.5. UML Class & Sequence Diagrams

Tạo `docs/class-diagram.md`: UML class diagram cho backend thể hiện ORM entities, DTOs cần thiết, controllers (router module nếu không dùng class), services, repositories, classifier interface và adapters. Ghi attributes, methods, types, quan hệ association/dependency/implementation đúng với code. Không ép dùng controller class chỉ để vẽ UML.

Tạo `docs/sequence-diagrams.md` gồm 3 sequence diagrams:

- Create Ticket: UI → Controller → TicketService → Repository → DB → response, có validation branch.
- Classify Ticket: UI → Controller → TicketService → Repository → AIClassifier → validate → Repository → DB → response; alt cho not found, timeout/invalid response và không ghi đè dữ liệu khi lỗi.
- Update Ticket hoặc Dashboard Stats: chọn flow phù hợp; thể hiện đúng API contract và tầng xử lý.

Các diagram trên phải dựa vào C4, ERD, OpenAPI và folder structure đã thiết kế, không vẽ flow khác với implementation.

### 6.6. Design gate

Trước khi implement, tự review tính nhất quán User Story → Screen → Endpoint → Service → Repository → Data Model → Test case. Ghi traceability matrix ngắn trong `docs/requirements.md`. Nếu sai khác, sửa tài liệu trước hoặc ghi quyết định thay đổi nhỏ có lý do; không tự ý thêm module.

## 7. Phase 4 — Implementation

### 7.1. Backend

- Khởi tạo FastAPI application, SQLite schema/seed, config và dependency injection tối thiểu.
- Implement 7 endpoints theo contract; controller chỉ xử lý HTTP, service giữ business rules, repository xử lý persistence.
- Session/transaction phù hợp, rollback khi lỗi; không giữ transaction ghi DB trong lúc chờ network AI. Chỉ lưu kết quả AI sau khi validate; nếu ticket đã bị xóa trong lúc classify, xử lý not found, không tự tạo lại. Nếu triển khai stale-update guard, dùng 409 khi nội dung thay đổi trong lúc classify và ghi contract/test tương ứng; nếu không, ghi giới hạn concurrency của local single-user MVP.
- Validate input, enums và response schemas; không dùng ORM object tùy tiện làm HTTP payload.
- CORS chỉ cho frontend origin local cấu hình rõ ràng; không mở wildcard nếu không cần.

### 7.2. AI integration

- `AIClassifier`: nhận title/description, trả structured result `{category, priority, summary}`.
- `MockClassifier`: deterministic, dùng được offline, ghi nguồn `MOCK`; không đánh giá đây là độ chính xác AI thật.
- `GeminiClassifier`: sử dụng SDK phù hợp, cấu hình model bằng env, timeout hữu hạn, không retry vô hạn; validate schema/enums/summary trước khi persistence.
- Coi nội dung Ticket là dữ liệu không đáng tin, không phải system instructions. Không cấp AI tools hoặc quyền thực hiện hành động bên ngoài classification; không cho AI sinh SQL hay thay đổi status.
- Backend env mẫu: `AI_MODE=mock`, `GEMINI_API_KEY=`, `GEMINI_MODEL=`, `AI_TIMEOUT_SECONDS=`, `DATABASE_URL=`, `FRONTEND_ORIGIN=`. Chọn default cụ thể an toàn trong code/README (không hardcode key, không giả định model live đã xác minh).
- Mặc định mock; khi chọn Gemini mà thiếu config, báo lỗi có kiểm soát. Không tự gọi live API, không chuyển dữ liệu Ticket ra ngoài nếu chưa được Owner phê duyệt. Mock tests không dùng quota; Gemini adapter test dùng fake SDK/client.

### 7.3. Frontend

- Implement 3 màn hình và create/edit form theo wireframes.
- Dùng API service functions có typed requests/responses; không nhúng URL backend cứng vào nhiều components.
- Xử lý loading, empty, validation/error, success; disable action khi request đang chạy; confirm delete.
- Dashboard và list lấy dữ liệu từ API thật của ứng dụng, không dùng hardcoded statistics ngoài fixture/test.
- Mode mock phải rõ ràng; AI failure không làm mất dữ liệu Ticket đang hiển thị.
- Giao diện nhất quán, keyboard-accessible cơ bản, responsive desktop và mobile đủ dùng.

## 8. Phase 5 — Unit test, integration test, UI smoke test

Mục tiêu khoảng **20–30 test cases có ý nghĩa** (có thể nhiều hơn nếu tự nhiên), không thêm test vô ích để đủ số lượng. Test database cô lập (temporary DB), không dùng DB của Owner; không chạy live API trong automated tests.

**Unit tests** — gọi service/classifier trực tiếp với fake/mock dependencies:
- Create/defaults, update rules, description/title thay đổi xóa summary/metadata, invalid business inputs.
- Classification success, invalid enum/summary, provider timeout/failure, không ghi đè nếu AI output lỗi.
- Mock deterministic, Gemini adapter xử lý fake SDK output/error.
- Stats mapping nếu logic thống kê nằm ở service.

**Integration/API tests** — TestClient + DB thật cô lập:
- CRUD happy paths, not found, validation, filters, delete no-body, stats empty/non-empty.
- Classification persistence, error codes, rollback/unchanged record, source metadata.
- FK/seed integrity; OpenAPI 3.0.x validation và kiểm tra contract tương ứng runtime.

**Frontend checks**:
- Build/TypeScript check; lint nếu đã được cấu hình.
- UI smoke: create → filter → detail → classify (mock) → edit → dashboard → delete; kiểm tra empty/error state.
- Nếu browser/tool không khả dụng, ghi `NOT VERIFIED` cho UI smoke và cung cấp manual checklist. Không đánh đồng build PASS với UI PASS.

Ghi `docs/TEST_REPORT.md` với command thực tế, môi trường, số tests passed/failed/skipped, phân biệt Unit/Integration/Manual/Live, contract validation, frontend build, findings và giới hạn. Không claim coverage % nếu không đo; không claim live Gemini PASS nếu chưa chạy live.

## 9. Phase 6 — Review, hardening và portfolio handoff

- Review code/design theo scope, requirements traceability, tier boundaries, error handling, SQL injection (parameterized ORM), input validation, secret handling và AI trust boundary.
- Nếu có independent subagent/reviewer, giao review theo exact snapshot và ghi findings/severity. Nếu không có, ghi `Independent review: NOT VERIFIED`, thực hiện self-review và chuẩn bị review packet ngắn để Owner đưa ChatGPT/Claude kiểm tra.
- Sửa lỗi Critical/High trước; tối đa 2 vòng review/fix trong timebox, không sửa ngoài scope. Rerun tests sau khi sửa.
- `.gitignore`: `.env` thật, `.venv`, `node_modules`, build/cache, DB local, logs, artifacts chứa dữ liệu nhạy cảm; giữ `.env.example` an toàn. Không ghi secrets, raw AI payloads hoặc Ticket thật vào logs/repo.
- Không push, tạo release/tag, đổi visibility hoặc sửa git history nếu chưa được Owner cho phép. Không tự cấp quyền, xóa dữ liệu ngoài project hoặc ghi đè file hiện có.
- Tạo README (ưu tiên tiếng Anh cho Portfolio): problem, features, architecture, tech stack, setup Windows PowerShell, API/Swagger, mock demo, optional Gemini configuration, test commands/results thực tế, screenshots nếu đã chụp từ app thật, limitations.
- Chuẩn bị 3–5 CV bullets tiếng Anh dựa trên phần đã triển khai và xác minh; không bịa metrics, performance improvement hoặc số users.

## 10. Timebox — 8 giờ mục tiêu

| Phase | Budget | Output |
|---|---:|---|
| Feasibility + Requirements | 60 min | FEASIBILITY, INVEST, acceptance criteria |
| IA + Screen Hierarchy + UI/UX | 45 min | UI/UX docs và wireframes |
| C4 + ERD + OpenAPI + Folder + UML | 75 min | System design artifacts |
| Backend core | 105 min | CRUD, filters, stats, DB |
| Frontend | 90 min | 3 screens, API integration |
| AI integration | 35 min | Mock + optional Gemini adapter |
| Test + Review | 50 min | Test evidence, fix core findings |
| README + Handoff | 20 min | Portfolio-ready local handoff |
| **Total** | **480 min** | **8 giờ** |

Đây là ngân sách mục tiêu để Codex đánh giá lại ở Phase 0. Viết test song song với implementation, không dồn toàn bộ tests cuối ngày. Không tiếp tục chạy vô hạn để đạt đủ features.

Nếu thiếu thời gian: giảm polish/animation và tùy chọn UI trước; ưu tiên CRUD, basic filters, dashboard counts, mock classification, tài liệu bắt buộc, tests và README. Live Gemini verification là optional. Nếu không hoàn thành adapter thật hoặc artifacts bắt buộc, ghi PARTIAL/BLOCKED thay vì đánh giá full MVP PASS. Không tự loại bỏ yêu cầu bắt buộc để giả vờ hoàn thành.

## 11. Definition of Done & final gates

- [ ] Feasibility có kết luận rõ ràng và evidence.
- [ ] INVEST requirements có acceptance criteria và traceability.
- [ ] IA, screen hierarchy, wireframes, UI/UX đầy đủ 3 màn hình.
- [ ] C4 Context, Container, Component nhất quán.
- [ ] ERD, data dictionary, OpenAPI 3.0.x, Swagger và validation.
- [ ] Folder structure frontend ReactJS và backend 3-tier đúng design.
- [ ] Class Diagram và ít nhất 3 Sequence Diagrams khớp code/API.
- [ ] 7 endpoints hoạt động theo contract.
- [ ] 3 màn hình sử dụng backend thực, build thành công.
- [ ] Mock Classification demo được offline; Gemini adapter có test fake client; live status được ghi riêng.
- [ ] Unit/integration tests chạy thực tế, không còn failure chưa giải quyết trong phạm vi acceptance.
- [ ] UI smoke có bằng chứng hoặc ghi rõ chưa xác minh.
- [ ] README, .env.example, .gitignore, test report, progress và handoff hoàn chỉnh.
- [ ] Không phát hiện Critical/High chưa xử lý trong phạm vi review đã thực hiện; nếu review chưa đủ, ghi rõ limitation.

**Final status:**
- `PASS (Offline MVP)` chỉ khi yêu cầu bắt buộc của offline MVP được triển khai và kiểm chứng, gồm demo UI thực tế. Live Gemini có thể `NOT VERIFIED` mà không ảnh hưởng offline PASS; adapter implementation/fake tests vẫn bắt buộc cho full scope.
- `PARTIAL` nếu có chức năng/artifact bắt buộc chưa xong hoặc UI/manual validation chưa được xác minh.
- `BLOCKED` nếu có blocker môi trường/quyền truy cập khiến acceptance không thể thực hiện; ghi rõ các phần đã làm được.

Không tự approve production readiness hoặc public release. Dừng ở Local Delivery / Owner Review Gate, không tự merge/push/publish.

## 12. Progress, context recovery và báo cáo cuối

Cập nhật `docs/PROGRESS.md` sau mỗi phase: status (TODO/IN_PROGRESS/DONE/BLOCKED), files changed, decisions, verification, next task. Nếu đã có `AGENTS.md` thì tôn trọng file đó; chỉ tạo bản tối thiểu nếu chưa có và không mâu thuẫn quy tắc hiện hữu.

Cập nhật `docs/HANDOFF.md` trước khi kết thúc hoặc gặp blocker, để Codex phiên khác tiếp tục mà không cần chat history. Ghi project path thực tế, branch/HEAD nếu có Git, working tree status, phase hiện tại, completed/pending tasks, exact commands, test results, limitations, approval gates. Không đưa secrets vào handoff.

Báo cáo cuối cho Owner bằng tiếng Việt, ngắn gọn:

1. Feasibility và Final status.
2. Deliverables đã hoàn thành/chưa hoàn thành, đường dẫn thực tế.
3. Architecture/design decisions khác baseline (nếu có).
4. Commands chạy backend/frontend/test, kết quả test/build/Swagger/UI smoke và Gemini mode thực tế.
5. Findings, residual risks, blockers và việc cần Owner xử lý.
6. Git branch/HEAD/status nếu có; không claim commit/push khi chưa thực hiện.
7. CV bullets và hướng dẫn demo ngắn.

---

## Lệnh giao việc cho Codex

> Đọc toàn bộ `AI_TICKET_MANAGEMENT_PLAN.md` và các quy tắc repository. Hãy làm Phase 0 trước, lưu báo cáo feasibility thực tế rồi tự triển khai tuần tự các phase còn lại nếu GO hoặc GO WITH CONDITIONS. Ưu tiên MVP trong timebox 1 ngày, làm design artifacts trước implementation, viết code và chạy unit/integration tests thực tế. Giữ đúng stack và scope, không tự ý thêm module hoặc thay architecture. Không gọi live API, push, publish hoặc thực hiện hành động cần approval khi chưa được phép. Nếu gặp blocker, hoàn thành phần khả thi, ghi bằng chứng và handoff; không bịa kết quả. Cuối cùng dừng tại Local Delivery / Owner Review Gate và báo cáo theo mục 12.
