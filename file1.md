
# OBJECTIVE
Hãy tạo một tài liệu Software Requirements Specification (SRS) hoàn chỉnh cho hệ thống eKYC (Electronic Know Your Customer).

Tài liệu phải rõ ràng, chuyên nghiệp, dễ đọc và có thể sử dụng làm đầu vào cho nhóm Development, QA, UI/UX và Project Manager.

# GENERAL REQUIREMENTS

Toàn bộ tài liệu phải viết bằng tiếng Việt.

Sử dụng Markdown.

Đánh số tiêu đề theo chuẩn:

1.
1.1
1.2
2.
2.1
...

Mỗi Functional Requirement phải có:

- Requirement ID
- Tên chức năng
- Mô tả
- Actor
- Trigger
- Preconditions
- Main Flow
- Alternative Flow
- Exception Flow
- Postconditions

Nếu cần giả định hãy ghi rõ.

Không bỏ sót bất kỳ mục nào.

---

# REQUIRED DOCUMENT STRUCTURE

# 1. Introduction

Bao gồm đầy đủ các mục:

## 1.1 Purpose

Giải thích mục đích của tài liệu SRS.

## 1.2 Scope

Mô tả phạm vi của hệ thống eKYC.

Bao gồm:

- Mục tiêu
- Các chức năng chính
- Giá trị mang lại

## 1.3 Definitions and Acronyms

Lập bảng gồm:

| Thuật ngữ | Ý nghĩa |

Phải có tối thiểu:

- eKYC
- OCR
- CCCD
- Face Matching
- Face Verification
- Liveness Check
- API
- Authentication
- Authorization

Có thể bổ sung các thuật ngữ phù hợp khác.

---

# 2. Overall Description

## 2.1 Product Perspective

Mô tả:

- Hệ thống thuộc loại gì
- Vai trò trong hệ sinh thái
- Các hệ thống tích hợp
- Kiến trúc tổng quan

## 2.2 User Classes and Characteristics

Lập bảng:

| User | Mô tả | Quyền |

Ví dụ:

- Người dùng
- Hệ thống OCR
- Hệ thống Face Verification
- Quản trị viên

## 2.3 Constraints

Phân tích các giới hạn:

### Pháp lý

Ví dụ:

- Luật bảo vệ dữ liệu cá nhân
- Quy định định danh điện tử
- Quy định lưu trữ dữ liệu

### Công nghệ

Ví dụ:

- OCR Accuracy
- Camera Quality
- API Response
- Mobile Platform
- Internet Connection

### Business Constraints

Ví dụ:

- Chỉ chấp nhận CCCD gắn chip
- Không hỗ trợ hộ chiếu
- Chỉ hoạt động tại Việt Nam

### Sử dụng dữ liệu đã tạo từ trước
Sau khi hoàn thành phải sinh đầy đủ:

1. File DOCX
2. File PDF

Hai file phải có bố cục chuyên nghiệp.

Bao gồm:

- Cover Page
- Table of Contents
- Header/Footer
- Page Number
- Caption cho toàn bộ hình
- Caption cho bảng
- Danh sách hình
- Danh sách bảng

-------------------------------------------------
ĐỊNH DẠNG
-------------------------------------------------

Font:
- Times New Roman

Font size:
- Heading 1 = 18
- Heading 2 = 16
- Heading 3 = 14
- Nội dung = 12

Line spacing:
1.5

Canh lề:
Justify

Đánh số chương tự động.

-------------------------------------------------
MERMAID
-------------------------------------------------

Nếu tài liệu có:

- Flowchart
- Sequence Diagram
- State Diagram
- Class Diagram
- ERD
- Use Case

thì phải:

✓ sinh mã Mermaid

✓ render Mermaid thành hình PNG hoặc SVG

✓ chèn hình trực tiếp vào DOCX

✓ chèn hình trực tiếp vào PDF

KHÔNG được để nguyên block


---

# 5. Visual Diagram

Sinh mã Mermaid Use Case Diagram.

Phải có:

Actors

- User
- OCR Service
- Face Verification Service
- Admin

Use Cases

- Register
- Upload CCCD
- OCR Processing
- Verify Face
- Liveness Check
- Activate Account

Các actor và use case phải liên kết đúng theo nghiệp vụ.

Chỉ sinh code Mermaid hợp lệ.

Ví dụ:

```mermaid
usecaseDiagram
actor User
actor Admin

User --> (Register)
User --> (Upload CCCD)
User --> (Verify Face)

(Register) --> (Activate Account)

Admin --> (Review Verification)
