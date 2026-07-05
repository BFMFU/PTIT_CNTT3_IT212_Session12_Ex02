# TÀI LIỆU ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) - HỆ THỐNG eKYC (ABC BANK)

## 1. Introduction

### 1.1 Purpose
Tài liệu Đặc tả Yêu cầu Phần mềm (SRS) này nhằm mục đích mô tả chi tiết các yêu cầu chức năng (Functional Requirements) và phi chức năng (Non-Functional Requirements) cho hệ thống định danh điện tử khách hàng (eKYC) của Ngân hàng số ABC Bank. Tài liệu này đóng vai trò là cơ sở kỹ thuật và nghiệp vụ chính thức cho đội ngũ Phát triển (Development), Kiểm thử chất lượng (QA/QC), Thiết kế trải nghiệm (UI/UX) và Quản trị dự án (Project Manager) trong việc xây dựng, kiểm thử và nghiệm thu sản phẩm.

### 1.2 Scope
Phạm vi của hệ thống eKYC bao gồm:
*   **Mục tiêu:** Đạt tiêu chuẩn "Zero Manual Operation", tự động hóa hoàn toàn từ bước tiếp nhận đăng ký thông tin ban đầu, đối sánh tài liệu định danh (CCCD), kiểm tra sinh trắc học khuôn mặt đến khi tự động tạo CIF và cấp số tài khoản thanh toán trên Core Banking trong thời gian thực.
*   **Các chức năng chính:** Xác thực OTP, Chụp ảnh và phân tích chất lượng ảnh CCCD, Trích xuất thông tin tự động bằng OCR, Quét thực thể sống (Liveness Check), So khớp khuôn mặt sinh trắc học (Face Matching), Kiểm tra danh sách đen (Anti-Fraud Check), và Tự động cấp tài khoản liên kết Core Banking.
*   **Giá trị mang lại:** Mang lại trải nghiệm số hoàn hảo tức thì cho khách hàng; giảm thiểu chi phí OPEX tối đa cho ngân hàng bằng cách loại bỏ khâu duyệt hồ sơ thủ công; nâng cao mức độ an toàn và tuân thủ các quy định hiện hành của Ngân hàng Nhà nước Việt Nam.

### 1.3 Definitions and Acronyms

| Thuật ngữ | Ý nghĩa |
| :--- | :--- |
| **eKYC** | Electronic Know Your Customer - Định danh và xác thực khách hàng bằng phương thức điện tử. |
| **OCR** | Optical Character Recognition - Công nghệ nhận dạng ký tự quang học để trích xuất chữ viết từ ảnh chụp giấy tờ. |
| **CCCD** | Căn cước công dân - Giấy tờ tùy thân hợp pháp của công dân Việt Nam, ưu tiên loại có gắn chip điện tử. |
| **Face Matching** | Công nghệ so khớp khuôn mặt để xác định tỷ lệ trùng khớp (%) giữa hai hình ảnh chân dung khác nhau. |
| **Face Verification** | Xác thực khuôn mặt - Đối sánh ảnh trực tiếp của người dùng với ảnh gốc lưu trên tài liệu hoặc cơ sở dữ liệu. |
| **Liveness Check** | Kiểm tra thực thể sống - Xác định hình ảnh thu được từ camera là người thật đang thao tác trực tiếp, không phải giả mạo. |
| **API** | Application Programming Interface - Giao diện lập trình ứng dụng dùng để kết nối và trao đổi dữ liệu giữa các hệ thống. |
| **Authentication** | Xác thực - Quy trình xác minh danh tính của người dùng (ví dụ: qua mã OTP SMS hoặc mật khẩu). |
| **Authorization** | Phân quyền - Quy trình xác định quyền hạn của người dùng hoặc hệ thống đối với tài nguyên cụ thể. |
| **CIF** | Customer Information File - Hồ sơ thông tin định danh khách hàng trên hệ thống Core Banking. |
| **AML** | Anti-Money Laundering - Quy chuẩn phòng chống rửa tiền quốc tế và quốc gia. |

---

## 2. Overall Description

### 2.1 Product Perspective
Hệ thống eKYC là một cấu phần nền tảng thuộc Hệ sinh thái Ngân hàng số của ABC Bank. Hệ thống đóng vai trò làm cổng tiếp nhận và kiểm soát an toàn đầu vào (Onboarding Gate) cho toàn bộ khách hàng cá nhân mới. Hệ thống tích hợp trực tiếp với các cấu phần dịch vụ OCR, Sinh trắc học, CSDL Dân cư Quốc gia và Core Banking thông qua API Gateway, đảm bảo kiến trúc lỏng (Loosely coupled) linh hoạt và dễ nâng cấp.

### 2.2 User Classes and Characteristics

| User / Hệ thống | Mô tả | Quyền hạn hạn mức trên hệ thống |
| :--- | :--- | :--- |
| **Khách hàng (User)** | Người sử dụng thiết bị di động để đăng ký mở tài khoản ngân hàng. | Được phép thực hiện các thao tác khai báo, chụp ảnh định danh, thực hiện sinh trắc học và nhận tài khoản. |
| **Hệ thống OCR Service** | Dịch vụ tự động phân tích và trích xuất text từ ảnh CCCD. | Quyền đọc ảnh CCCD tạm thời và ghi thông tin văn bản trích xuất vào phiên giao dịch. |
| **Hệ thống Face Verification** | Dịch vụ phân tích tính chất thực thể sống và đối chiếu sinh trắc học. | Quyền đọc luồng video/ảnh quét trực tiếp và ảnh chân dung CCCD, ghi điểm tin cậy (% trùng khớp) vào hệ thống. |
| **Quản trị viên (Admin)** | Nhân viên thuộc tổ quản lý rủi ro và vận hành của ABC Bank. | Quyền xem toàn bộ log kiểm toán hệ thống, xử lý tra soát hậu kiểm và phê duyệt thủ công các ca bị gắn cờ cảnh báo. |

### 2.3 Constraints

#### Pháp lý
*   Tuân thủ nghiêm ngặt Luật Bảo vệ dữ liệu cá nhân (Nghị định 13/2023/NĐ-CP).
*   Tuân thủ Thông tư 16/2020/TT-NHNN của Ngân hàng Nhà nước về mở tài khoản thanh toán bằng phương thức điện tử (eKYC).
*   Đảm bảo lưu giữ dấu vết kiểm toán (Audit Log) đầy đủ để phục vụ công tác thanh tra từ các cơ quan quản lý.

#### Công nghệ
*   **OCR Accuracy:** Tỷ lệ nhận dạng ký tự chính xác tối thiểu đạt 95%.
*   **Camera Quality:** Chất lượng hình ảnh thu thập phụ thuộc vào camera của thiết bị người dùng (yêu cầu phân giải tối thiểu 5MP).
*   **API Response:** Thời gian phản hồi tối đa của các dịch vụ OCR và so khớp sinh trắc học không quá 3.0 giây trên mỗi giao dịch.
*   **Mobile Platform:** Hỗ trợ tốt các thiết bị chạy Android (phiên bản 8.0 trở lên) và iOS (phiên bản 13.0 trở lên).
*   **Internet Connection:** Yêu cầu kết nối tối thiểu đạt mạng 3G/4G hoặc Wifi có băng thông ổn định.

#### Business Constraints
*   Chỉ chấp nhận Căn cước công dân (CCCD) gắn chip hợp pháp do cơ quan Công an Việt Nam cấp.
*   Không hỗ trợ hộ chiếu (Passport) hoặc các giấy tờ tùy thân thay thế khác trong quy trình tự động.
*   Chỉ hoạt động và áp dụng cho tập khách hàng tại thị trường Việt Nam.

#### Sử dụng dữ liệu đã tạo từ trước
Hệ thống kế thừa và tận dụng toàn bộ cấu trúc quy trình nghiệp vụ eKYC chuẩn hóa đã được phân tích từ trước (bao gồm các bước đăng ký cơ bản, OCR, Face Matching, Liveness và liên kết Core Banking để cấp số tài khoản tức thì). Dữ liệu đối chiếu và các quy tắc nghiệp vụ (Business Rules) được kế thừa trực tiếp từ quy chuẩn thiết kế hệ thống của ABC Bank.

---

## 3. Functional Requirements

### FR-001: Đăng ký tài khoản và Xác thực OTP
*   **Requirement ID:** FR-001
*   **Tên chức năng:** Đăng ký tài khoản và Xác thực OTP
*   **Mô tả:** Khách hàng đăng ký số điện thoại và email, nhận mã OTP qua SMS và xác thực thành công để kích hoạt phiên eKYC.
*   **Actor:** User, SMS Gateway
*   **Trigger:** Khách hàng bấm "Đăng ký tài khoản" trên màn hình khởi động ứng dụng.
*   **Preconditions:** Khách hàng có thiết bị di động kết nối internet, số điện thoại chưa tồn tại trong hệ thống ABC Bank.
*   **Main Flow:**
    1. Khách hàng nhập số điện thoại và email.
    2. Hệ thống tạo Session Token tạm thời và gửi OTP SMS đến số điện thoại đăng ký.
    3. Khách hàng nhập mã OTP gồm 6 chữ số.
    4. Hệ thống xác thực OTP hợp lệ và chuyển tiếp sang bước chụp CCCD.
*   **Alternative Flow:**
    1. Khách hàng yêu cầu gửi lại OTP sau khi bộ đếm ngược kết thúc (120 giây).
    2. Hệ thống sinh mã OTP mới và gửi lại.
*   **Exception Flow:**
    1. Khách hàng nhập sai OTP quá 3 lần liên tiếp: Hệ thống khóa phiên đăng ký của số điện thoại này trong 5 phút.
    2. Lỗi SMS Gateway không gửi được OTP: Hệ thống báo lỗi và cho phép thử lại sau.
*   **Postconditions:** Số điện thoại được xác minh, Session eKYC được thiết lập ở trạng thái Active.

### FR-002: Tải lên ảnh CCCD (Upload CCCD)
*   **Requirement ID:** FR-002
*   **Tên chức năng:** Tải lên ảnh CCCD
*   **Mô tả:** Người dùng chụp và tải lên hình ảnh mặt trước và mặt sau của thẻ CCCD gắn chip.
*   **Actor:** User
*   **Trigger:** Hoàn thành bước xác thực OTP thành công (FR-001).
*   **Preconditions:** Phiên giao dịch eKYC hoạt động hợp lệ; thiết bị đã cấp quyền sử dụng camera cho ứng dụng.
*   **Main Flow:**
    1. Ứng dụng hiển thị hướng dẫn chụp ảnh mặt trước CCCD.
    2. Người dùng chụp ảnh mặt trước. Ứng dụng tự động kiểm tra chất lượng ảnh sơ bộ (độ sáng, góc cạnh, không lóa).
    3. Ứng dụng hiển thị hướng dẫn chụp ảnh mặt sau CCCD.
    4. Người dùng chụp ảnh mặt sau. Hệ thống tải hai ảnh lên máy chủ an toàn.
*   **Alternative Flow:** Không có.
*   **Exception Flow:**
    1. Ảnh chụp mờ hoặc lóa sáng: Ứng dụng báo lỗi chất lượng kém và yêu cầu người dùng thực hiện chụp lại.
    2. Phát hiện chụp lại từ màn hình khác: Hệ thống từ chối ảnh và báo lỗi giấy tờ không hợp lệ.
*   **Postconditions:** Ảnh chụp mặt trước và mặt sau CCCD được lưu trữ tạm thời thành công.

### FR-003: Xử lý OCR trích xuất thông tin
*   **Requirement ID:** FR-003
*   **Tên chức năng:** Xử lý OCR trích xuất thông tin
*   **Mô tả:** Tự động phân tích và trích xuất dữ liệu dạng văn bản từ ảnh chụp CCCD bằng công nghệ OCR.
*   **Actor:** OCR Service
*   **Trigger:** Ảnh CCCD tải lên máy chủ thành công (FR-002).
*   **Preconditions:** Hệ thống đã lưu trữ ảnh mặt trước và mặt sau CCCD hợp lệ.
*   **Main Flow:**
    1. Hệ thống gửi ảnh CCCD đến OCR Service.
    2. OCR Service phân tích và trích xuất: Số định danh, Họ tên, Ngày sinh, Địa chỉ thường trú.
    3. Hiển thị thông tin trích xuất lên ứng dụng di động để khách hàng kiểm tra và xác nhận.
*   **Alternative Flow:** Khách hàng có thể bổ sung các trường thông tin phụ như Nghề nghiệp, Nơi cấp nếu thông tin OCR bị khuyết thiếu.
*   **Exception Flow:** Điểm tin cậy OCR cho các trường bắt buộc dưới 90%: Hệ thống từ chối kết quả và yêu cầu người dùng chụp lại CCCD sắc nét hơn.
*   **Postconditions:** Thông tin cá nhân trích xuất từ CCCD được khách hàng xác nhận chính xác và lưu vào database phiên.

### FR-004: Kiểm tra thực thể sống (Liveness Check)
*   **Requirement ID:** FR-004
*   **Tên chức năng:** Kiểm tra thực thể sống
*   **Mô tả:** Xác minh người thực hiện giao dịch là người thật đang tương tác trước camera thông qua các cử chỉ sinh trắc học trực tiếp.
*   **Actor:** User, Face Verification Service
*   **Trigger:** Xác nhận thông tin OCR thành công (FR-003).
*   **Preconditions:** Dữ liệu định danh cá nhân của phiên đã được ghi nhận.
*   **Main Flow:**
    1. Ứng dụng kích hoạt camera trước và hiển thị hướng dẫn cử động đầu (nhìn thẳng, quay trái, quay phải, nháy mắt).
    2. Ứng dụng ghi nhận video ngắn và truyền về hệ thống xử lý sinh trắc học.
    3. Hệ thống trả về trạng thái xác thực Liveness thành công (Pass).
*   **Alternative Flow:** Không có.
*   **Exception Flow:** Phát hiện giả mạo khuôn mặt (video giả lập, ảnh in sẵn, mặt nạ): Hệ thống chặn phiên giao dịch, cảnh báo gian lận và khóa thiết bị.
*   **Postconditions:** Xác minh Liveness thành công đạt trạng thái Pass.

### FR-005: Đối sánh khuôn mặt (Verify Face)
*   **Requirement ID:** FR-005
*   **Tên chức năng:** Đối sánh khuôn mặt
*   **Mô tả:** So khớp sinh trắc học khuôn mặt từ video Liveness Check với ảnh chân dung trên thẻ CCCD gốc.
*   **Actor:** Face Verification Service
*   **Trigger:** Hoàn thành Liveness Check thành công (FR-004).
*   **Preconditions:** Hệ thống có ảnh gốc trên CCCD (sau OCR) và ảnh khuôn mặt từ Liveness Check.
*   **Main Flow:**
    1. Hệ thống trích xuất đặc trưng sinh trắc học của hai ảnh chân dung.
    2. Thực hiện đối so sánh điểm tương đồng sinh trắc học.
    3. Điểm số tương đồng vượt ngưỡng quy định (>= 85%).
*   **Alternative Flow:** Điểm tương đồng cận biên (75% - 84%): Phiên giao dịch được lưu vết gắn cờ nghi ngờ và chuyển tiếp cho Admin phê duyệt thủ công sau đó.
*   **Exception Flow:** Điểm tương đồng dưới 75%: Hệ thống tự động từ chối mở tài khoản và thông báo khuôn mặt không khớp giấy tờ tùy thân.
*   **Postconditions:** Xác minh khuôn mặt sinh trắc học thành công.

### FR-006: Kích hoạt tài khoản tự động (Activate Account)
*   **Requirement ID:** FR-006
*   **Tên chức năng:** Kích hoạt tài khoản tự động
*   **Mô tả:** Khởi tạo thông tin khách hàng mới và tự động mở tài khoản thanh toán trên Core Banking.
*   **Actor:** Hệ thống Core Banking, SMS/Email Gateway
*   **Trigger:** Đạt tất cả các kiểm tra eKYC tự động thành công (FR-001 đến FR-005).
*   **Preconditions:** Hồ sơ thông tin khách hàng ở trạng thái Hợp lệ toàn diện (Valid & Approved).
*   **Main Flow:**
    1. Hệ thống tự động gửi yêu cầu tạo mã CIF và số tài khoản thanh toán sang Core Banking.
    2. Core Banking khởi tạo thành công và phản hồi số tài khoản.
    3. Hệ thống gửi SMS/Email thông báo thông tin tài khoản và mật khẩu đăng nhập tạm thời dịch vụ Ngân hàng số cho khách hàng.
*   **Alternative Flow:** Đối với hồ sơ bị gắn cờ nghi ngờ cận biên: Quản trị viên (Admin) xem xét phê duyệt trên Admin Portal để kích hoạt tài khoản.
*   **Exception Flow:** Sự cố kết nối Core Banking: Giao dịch tạo tài khoản bị rollback, ghi log lỗi hệ thống và thông báo khách hàng thử lại sau.
*   **Postconditions:** Tài khoản thanh toán của khách hàng được kích hoạt thành công trên Core Banking.

---

## 4. Non-Functional Requirements

### NFR-001: Security (Bảo mật)
*   **Requirement:** Mã hóa toàn bộ dữ liệu nhạy cảm truyền tải qua HTTPS (TLS 1.3) và mã hóa dữ liệu tĩnh (Data at Rest) bằng AES-256.
*   **Lý do:** Đảm bảo an toàn thông tin khách hàng, chống đánh cắp dữ liệu trên đường truyền và tầng cơ sở dữ liệu.
*   **Chỉ số đo lường:** 100% kết nối API được mã hóa; kiểm thử thâm nhập (Penetration testing) định kỳ không phát hiện lỗ hổng nghiêm trọng.

### NFR-002: Performance (Hiệu năng)
*   **Requirement:** Thời gian phản hồi cho các dịch vụ sinh trắc học và OCR phải nhanh chóng để giảm tỷ lệ bỏ cuộc của khách hàng.
*   **Lý do:** Tối ưu hóa trải nghiệm người dùng Onboarding.
*   **Chỉ số đo lường:** OCR xử lý < 2.0s; Face Matching & Liveness < 3.0s; Tạo CIF Core Banking < 2.0s.

### NFR-003: Reliability (Độ tin cậy)
*   **Requirement:** Hệ thống có cơ chế tự phục hồi, ghi nhật ký lỗi đầy đủ và không làm treo phiên ứng dụng của người dùng.
*   **Lý do:** Tăng sự tin cậy của khách hàng vào ứng dụng ngân hàng số.
*   **Chỉ số đo lường:** Tỷ lệ xử lý giao dịch thành công đạt >= 99.9%.

### NFR-004: Availability (Tính sẵn sàng)
*   **Requirement:** Hệ thống định danh eKYC trực tuyến phải hoạt động liên tục 24/7/365 để phục vụ khách hàng mọi lúc.
*   **Lý do:** Khách hàng có nhu cầu mở tài khoản vào buổi tối và các ngày nghỉ lễ.
*   **Chỉ số đo lường:** Uptime SLA tối thiểu đạt 99.9%.

### NFR-005: Scalability (Khả năng mở rộng)
*   **Requirement:** Khả năng đáp ứng tải lượng người dùng đăng ký mở tài khoản tăng cao cùng một thời điểm.
*   **Lý do:** Đảm bảo hệ thống hoạt động ổn định trong các chương trình khuyến mãi.
*   **Chỉ số đo lường:** Hỗ trợ tối thiểu 500 giao dịch đồng thời (TPS).

### NFR-006: Compliance (Tuân thủ)
*   **Requirement:** Tuân thủ quy định phòng chống rửa tiền (AML), Thông tư 16/2020/TT-NHNN của NHNN và Nghị định 13/2023/NĐ-CP.
*   **Lý do:** Tránh các rủi ro pháp lý và phạt hành chính từ cơ quan quản lý.
*   **Chỉ số đo lường:** Đạt kết quả kiểm toán tuân thủ 100% từ tổ kiểm soát nội bộ.

---

## 5. Visual Diagram

```mermaid
usecaseDiagram
actor User
actor Admin
actor OCR_Service as OCR Service
actor Face_Verification_Service as Face Verification Service

User --> (Register)
User --> (Upload CCCD)
User --> (Liveness Check)
User --> (Verify Face)

(OCR Processing) <-- OCR_Service
(Verify Face) <-- Face_Verification_Service

(Liveness Check) --> (Activate Account)
(Verify Face) --> (Activate Account)

Admin --> (Activate Account)

```
