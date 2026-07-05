import os
import base64
import json
import zlib
import requests
import win32com.client
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def download_mermaid_image():
    # Use a flowchart representing the Use Case Diagram styled nicely since standard engines support it.
    mermaid_code = """graph LR
  User((User)) --> Register([Register])
  User --> UploadCCCD([Upload CCCD])
  User --> VerifyFace([Verify Face])
  User --> LivenessCheck([Liveness Check])
  
  OCR[OCR Service] --> OCRProcessing([OCR Processing])
  Face[Face Verification Service] --> VerifyFace
  Face --> LivenessCheck
  
  LivenessCheck --> ActivateAccount([Activate Account])
  VerifyFace --> ActivateAccount
  Admin((Admin)) --> ActivateAccount
"""
    graph_bytes = mermaid_code.encode("utf-8")
    base64_bytes = base64.urlsafe_b64encode(graph_bytes)
    base64_string = base64_bytes.decode("ascii")
    
    url = f"https://mermaid.ink/img/{base64_string}"
    print("Downloading diagram from:", url)
    response = requests.get(url)
    if response.status_code == 200:
        with open("usecase.png", "wb") as f:
            f.write(response.content)
        print("Diagram downloaded successfully.")
        return True
    else:
        print("Failed to download diagram:", response.status_code)
        return False

def add_header_footer(doc):
    # Add header/footer to all sections
    for section in doc.sections:
        # Header
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        hrun = hp.add_run("Tài liệu Đặc tả Yêu cầu Phần mềm (SRS) - Hệ thống eKYC - ABC Bank")
        hrun.font.name = 'Times New Roman'
        hrun.font.size = Pt(9)
        hrun.font.italic = True
        hrun.font.color.rgb = RGBColor(128, 128, 128)
        
        # Footer
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        frun = fp.add_run("Trang ")
        frun.font.name = 'Times New Roman'
        frun.font.size = Pt(9)
        frun.font.color.rgb = RGBColor(128, 128, 128)
        
        # Add Page Number field to footer (simple page field code)
        fldSimple = OxmlElement('w:fldSimple')
        fldSimple.set(qn('w:instr'), 'PAGE')
        fp._p.append(fldSimple)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def style_table(table):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Add border xml
    tblPr = table._tbl.tblPr
    borders = parse_xml(r'<w:tblBorders %s><w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/><w:insideV w:val="none"/></w:tblBorders>' % nsdecls('w'))
    tblPr.append(borders)
    
    # Style header row
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(r'<w:shd %s w:fill="F2F2F2"/>' % nsdecls('w'))
        tcPr.append(shd)
        set_cell_margins(cell, top=120, bottom=120, left=150, right=150)
        
    for row in table.rows[1:]:
        for cell in row.cells:
            set_cell_margins(cell, top=100, bottom=100, left=150, right=150)

def generate_docx():
    doc = Document()
    
    # Set default margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Configure Default Styles
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    style_h1 = doc.styles['Heading 1']
    style_h1.font.name = 'Times New Roman'
    style_h1.font.size = Pt(18)
    style_h1.font.bold = True
    style_h1.font.color.rgb = RGBColor(0, 0, 0)
    style_h1.paragraph_format.line_spacing = 1.5
    style_h1.paragraph_format.space_before = Pt(12)
    style_h1.paragraph_format.space_after = Pt(6)
    
    style_h2 = doc.styles['Heading 2']
    style_h2.font.name = 'Times New Roman'
    style_h2.font.size = Pt(16)
    style_h2.font.bold = True
    style_h2.font.color.rgb = RGBColor(0, 0, 0)
    style_h2.paragraph_format.line_spacing = 1.5
    style_h2.paragraph_format.space_before = Pt(12)
    style_h2.paragraph_format.space_after = Pt(4)
    
    style_h3 = doc.styles['Heading 3']
    style_h3.font.name = 'Times New Roman'
    style_h3.font.size = Pt(14)
    style_h3.font.bold = True
    style_h3.font.color.rgb = RGBColor(0, 0, 0)
    style_h3.paragraph_format.line_spacing = 1.5
    style_h3.paragraph_format.space_before = Pt(6)
    style_h3.paragraph_format.space_after = Pt(2)
    
    # ------------------ COVER PAGE ------------------
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("\n\n\n\nNGÂN HÀNG SỐ ABC BANK\n\n")
    run.font.size = Pt(20)
    run.bold = True
    
    run_sub = p.add_run("TÀI LIỆU ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS)\n")
    run_sub.font.size = Pt(24)
    run_sub.bold = True
    
    run_title = p.add_run("HỆ THỐNG XÁC THỰC VÀ ĐỊNH DANH ĐIỆN TỬ KHÁCH HÀNG (eKYC)\n\n\n\n\n\n")
    run_title.font.size = Pt(16)
    run_title.bold = True
    
    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_info = p_info.add_run(
        "Phiên bản: 1.0\n"
        "Tác giả: Senior Business Analyst\n"
        "Ngày lập: 03/07/2026\n"
        "Trạng thái: Final Draft\n"
    )
    run_info.font.size = Pt(12)
    
    doc.add_page_break()
    
    # ------------------ TABLE OF CONTENTS ------------------
    doc.add_heading("Mục lục", level=1)
    
    # Field code for TOC
    p_toc = doc.add_paragraph()
    run_toc = p_toc.add_run()
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'TOC \\o "1-3" \\h \\z \\u')
    p_toc._p.append(fldSimple)
    
    doc.add_page_break()
    
    # ------------------ LIST OF TABLES & FIGURES ------------------
    doc.add_heading("Danh sách bảng", level=2)
    p_lot = doc.add_paragraph()
    p_lot.add_run("Bảng 1: Danh mục thuật ngữ và định nghĩa\n")
    p_lot.add_run("Bảng 2: Phân nhóm lớp người dùng và phân quyền\n")
    p_lot.add_run("Bảng 3: Ma trận yêu cầu chức năng (FR)\n")
    p_lot.add_run("Bảng 4: Yêu cầu phi chức năng (NFR)\n")
    
    doc.add_heading("Danh sách hình", level=2)
    p_lof = doc.add_paragraph()
    p_lof.add_run("Hình 1: Sơ đồ Use Case tổng quan hệ thống eKYC\n")
    
    doc.add_page_break()
    
    # ------------------ CONTENT ------------------
    # 1. Introduction
    doc.add_heading("1. Introduction", level=1)
    
    doc.add_heading("1.1 Purpose", level=2)
    p = doc.add_paragraph()
    p.add_run("Tài liệu Đặc tả Yêu cầu Phần mềm (SRS) này nhằm mục đích mô tả chi tiết các yêu cầu chức năng (Functional Requirements) và phi chức năng (Non-Functional Requirements) cho hệ thống định danh điện tử khách hàng (eKYC) của Ngân hàng số ABC Bank. Tài liệu này đóng vai trò là cơ sở kỹ thuật và nghiệp vụ chính thức cho đội ngũ Phát triển (Development), Kiểm thử chất lượng (QA/QC), Thiết kế trải nghiệm (UI/UX) và Quản trị dự án (Project Manager) trong việc xây dựng, kiểm thử và nghiệm thu sản phẩm.")
    
    doc.add_heading("1.2 Scope", level=2)
    p = doc.add_paragraph()
    p.add_run("Phạm vi của hệ thống eKYC bao gồm:")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Mục tiêu: Đạt tiêu chuẩn \"Zero Manual Operation\", tự động hóa hoàn toàn từ bước tiếp nhận đăng ký thông tin ban đầu, đối sánh tài liệu định danh (CCCD), kiểm tra sinh trắc học khuôn mặt đến khi tự động tạo CIF và cấp số tài khoản thanh toán trên Core Banking trong thời gian thực.")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Các chức năng chính: Xác thực OTP, Chụp ảnh và phân tích chất lượng ảnh CCCD, Trích xuất thông tin tự động bằng OCR, Quét thực thể sống (Liveness Check), So khớp khuôn mặt sinh trắc học (Face Matching), Kiểm tra danh sách đen (Anti-Fraud Check), và Tự động cấp tài khoản liên kết Core Banking.")
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Giá trị mang lại: Mang lại trải nghiệm số hoàn hảo tức thì cho khách hàng; giảm thiểu chi phí OPEX tối đa cho ngân hàng bằng cách loại bỏ khâu duyệt hồ sơ thủ công; nâng cao mức độ an toàn và tuân thủ các quy định hiện hành của Ngân hàng Nhà nước Việt Nam.")
    
    doc.add_heading("1.3 Definitions and Acronyms", level=2)
    
    # Create table for Definitions
    table = doc.add_table(rows=10, cols=2)
    style_table(table)
    
    hdr_cells = table.rows[0].cells
    hdr_cells[0].paragraphs[0].add_run("Thuật ngữ").bold = True
    hdr_cells[1].paragraphs[0].add_run("Ý nghĩa").bold = True
    
    definitions = [
        ("eKYC", "Electronic Know Your Customer - Định danh và xác thực khách hàng bằng phương thức điện tử."),
        ("OCR", "Optical Character Recognition - Công nghệ nhận dạng ký tự quang học để trích xuất chữ viết từ ảnh chụp giấy tờ."),
        ("CCCD", "Căn cước công dân - Giấy tờ tùy thân hợp pháp của công dân Việt Nam, ưu tiên loại có gắn chip điện tử."),
        ("Face Matching", "Công nghệ so khớp khuôn mặt để xác định tỷ lệ trùng khớp (%) giữa hai hình ảnh chân dung khác nhau."),
        ("Face Verification", "Xác thực khuôn mặt - Đối sánh ảnh trực tiếp của người dùng với ảnh gốc lưu trên tài liệu hoặc cơ sở dữ liệu."),
        ("Liveness Check", "Kiểm tra thực thể sống - Xác định hình ảnh thu được từ camera là người thật đang thao tác trực tiếp, không phải giả mạo."),
        ("API", "Application Programming Interface - Giao diện lập trình ứng dụng dùng để kết nối và trao đổi dữ liệu giữa các hệ thống."),
        ("Authentication", "Xác thực - Quy trình xác minh danh tính của người dùng (ví dụ: qua mã OTP SMS hoặc mật khẩu)."),
        ("Authorization", "Phân quyền - Quy trình xác định quyền hạn của người dùng hoặc hệ thống đối với tài nguyên cụ thể."),
    ]
    
    for idx, (term, meaning) in enumerate(definitions, start=1):
        row = table.rows[idx]
        row.cells[0].paragraphs[0].add_run(term)
        row.cells[1].paragraphs[0].add_run(meaning)
        
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap = p_cap.add_run("Bảng 1: Danh mục thuật ngữ và định nghĩa")
    run_cap.font.italic = True
    run_cap.font.size = Pt(10)
    
    # 2. Overall Description
    doc.add_heading("2. Overall Description", level=1)
    
    doc.add_heading("2.1 Product Perspective", level=2)
    p = doc.add_paragraph()
    p.add_run("Hệ thống eKYC là một cấu phần nền tảng thuộc Hệ sinh thái Ngân hàng số của ABC Bank. Hệ thống đóng vai trò làm cổng tiếp nhận và kiểm soát an toàn đầu vào (Onboarding Gate) cho toàn bộ khách hàng cá nhân mới. Hệ thống tích hợp trực tiếp với các cấu phần dịch vụ OCR, Sinh trắc học, CSDL Dân cư Quốc gia và Core Banking thông qua API Gateway, đảm bảo kiến trúc lỏng (Loosely coupled) linh hoạt và dễ nâng cấp.")
    
    doc.add_heading("2.2 User Classes and Characteristics", level=2)
    
    # Table for User Classes
    table_users = doc.add_table(rows=5, cols=3)
    style_table(table_users)
    
    hdr = table_users.rows[0].cells
    hdr[0].paragraphs[0].add_run("Lớp người dùng / Hệ thống").bold = True
    hdr[1].paragraphs[0].add_run("Mô tả vai trò").bold = True
    hdr[2].paragraphs[0].add_run("Quyền hạn hạn mức trên hệ thống").bold = True
    
    users_data = [
        ("Khách hàng (User)", "Người sử dụng thiết bị di động để đăng ký mở tài khoản ngân hàng.", "Được phép thực hiện các thao tác khai báo, chụp ảnh định danh, thực hiện sinh trắc học và nhận tài khoản."),
        ("Hệ thống OCR Service", "Dịch vụ tự động phân tích và trích xuất text từ ảnh CCCD.", "Quyền đọc ảnh CCCD tạm thời và ghi thông tin văn bản trích xuất vào phiên giao dịch."),
        ("Hệ thống Face Verification", "Dịch vụ phân tích tính chất thực thể sống và đối chiếu sinh trắc học.", "Quyền đọc luồng video/ảnh quét trực tiếp và ảnh chân dung CCCD, ghi điểm tin cậy (% trùng khớp) vào hệ thống."),
        ("Quản trị viên (Admin)", "Nhân viên thuộc tổ quản lý rủi ro và vận hành của ABC Bank.", "Quyền xem toàn bộ log kiểm toán hệ thống, xử lý tra soát hậu kiểm và phê duyệt thủ công các ca bị gắn cờ cảnh báo.")
    ]
    
    for idx, (user, desc, perm) in enumerate(users_data, start=1):
        row = table_users.rows[idx]
        row.cells[0].paragraphs[0].add_run(user)
        row.cells[1].paragraphs[0].add_run(desc)
        row.cells[2].paragraphs[0].add_run(perm)
        
    p_cap2 = doc.add_paragraph()
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap2 = p_cap2.add_run("Bảng 2: Phân nhóm lớp người dùng và phân quyền")
    run_cap2.font.italic = True
    run_cap2.font.size = Pt(10)
    
    doc.add_heading("2.3 Constraints", level=2)
    
    doc.add_heading("2.3.1 Pháp lý", level=3)
    p = doc.add_paragraph()
    p.add_run("Hệ thống bắt buộc phải tuân thủ Luật Bảo vệ dữ liệu cá nhân (Nghị định 13/2023/NĐ-CP) và các thông tư hướng dẫn của Ngân hàng Nhà nước Việt Nam về mở tài khoản thanh toán bằng phương thức điện tử (eKYC). Mọi thông tin sinh trắc học phải được sự đồng ý rõ ràng của khách hàng trước khi thu thập và không được lưu giữ dài hạn ngoài mục đích đối soát xác thực.")
    
    doc.add_heading("2.3.2 Công nghệ", level=3)
    p = doc.add_paragraph()
    p.add_run("Độ chính xác của OCR phải đạt tối thiểu 95% đối với các ký tự in rõ ràng. Camera của thiết bị di động phải đảm bảo độ phân giải đủ để chụp tài liệu sắc nét. Thời gian phản hồi API toàn trình không được vượt quá 10 giây để đảm bảo trải nghiệm thông suốt.")
    
    doc.add_heading("2.3.3 Business Constraints", level=3)
    p = doc.add_paragraph()
    p.add_run("Hệ thống eKYC của ABC Bank trong giai đoạn này chỉ chấp nhận Căn cước công dân (CCCD) gắn chip hợp pháp còn hiệu lực do cơ quan Công an Việt Nam cấp. Hệ thống không hỗ trợ hộ chiếu (Passport) hoặc các loại giấy tờ tùy thân khác. Phạm vi áp dụng chỉ dành cho công dân Việt Nam sinh sống trên lãnh thổ Việt Nam.")
    
    doc.add_heading("2.4 Sử dụng dữ liệu đã tạo từ trước", level=2)
    p = doc.add_paragraph()
    p.add_run("Hệ thống kế thừa và tận dụng toàn bộ cấu trúc quy trình nghiệp vụ eKYC chuẩn hóa đã được phân tích từ trước (bao gồm các bước đăng ký cơ bản, OCR, Face Matching, Liveness và liên kết Core Banking để cấp số tài khoản tức thì). Dữ liệu đối chiếu và các quy tắc nghiệp vụ (Business Rules) được kế thừa trực tiếp từ quy chuẩn thiết kế hệ thống của ABC Bank.")
    
    # 3. Functional Requirements
    doc.add_heading("3. Functional Requirements", level=1)
    
    frs = [
        {
            "id": "FR-001",
            "name": "Đăng ký tài khoản và Xác thực OTP",
            "desc": "Khách hàng đăng ký số điện thoại và email, nhận mã OTP qua SMS và xác thực thành công để kích hoạt phiên eKYC.",
            "actor": "User, SMS Gateway",
            "trigger": "Khách hàng bấm \"Đăng ký tài khoản\" trên màn hình khởi động ứng dụng.",
            "pre": "Khách hàng có thiết bị di động kết nối internet, số điện thoại chưa tồn tại trong hệ thống ABC Bank.",
            "main": "1. Khách hàng nhập số điện thoại và email.\n2. Hệ thống tạo Session Token tạm thời và gửi OTP SMS đến số điện thoại đăng ký.\n3. Khách hàng nhập mã OTP gồm 6 chữ số.\n4. Hệ thống xác thực OTP hợp lệ và chuyển tiếp sang bước chụp CCCD.",
            "alt": "1. Khách hàng yêu cầu gửi lại OTP sau khi bộ đếm ngược kết thúc (120 giây).\n2. Hệ thống sinh mã OTP mới và gửi lại.",
            "exc": "1. Khách hàng nhập sai OTP quá 3 lần liên tiếp: Hệ thống khóa phiên đăng ký của số điện thoại này trong 5 phút.\n2. Lỗi SMS Gateway không gửi được OTP: Hệ thống báo lỗi và cho phép thử lại sau.",
            "post": "Số điện thoại được xác minh, Session eKYC được thiết lập ở trạng thái Active."
        },
        {
            "id": "FR-002",
            "name": "Tải lên ảnh CCCD (Upload CCCD)",
            "desc": "Người dùng chụp và tải lên hình ảnh mặt trước và mặt sau của thẻ CCCD gắn chip.",
            "actor": "User",
            "trigger": "Hoàn thành bước xác thực OTP thành công (FR-001).",
            "pre": "Phiên giao dịch eKYC hoạt động hợp lệ; thiết bị đã cấp quyền sử dụng camera cho ứng dụng.",
            "main": "1. Ứng dụng hiển thị hướng dẫn chụp ảnh mặt trước CCCD.\n2. Người dùng chụp ảnh mặt trước. Ứng dụng tự động kiểm tra chất lượng ảnh sơ bộ (độ sáng, góc cạnh, không lóa).\n3. Ứng dụng hiển thị hướng dẫn chụp ảnh mặt sau CCCD.\n4. Người dùng chụp ảnh mặt sau. Hệ thống tải hai ảnh lên máy chủ an toàn.",
            "alt": "Không có.",
            "exc": "1. Ảnh chụp mờ hoặc lóa sáng: Ứng dụng báo lỗi chất lượng kém và yêu cầu người dùng thực hiện chụp lại.\n2. Phát hiện chụp lại từ màn hình khác: Hệ thống từ chối ảnh và báo lỗi giấy tờ không hợp lệ.",
            "post": "Ảnh chụp mặt trước và mặt sau CCCD được lưu trữ tạm thời thành công."
        },
        {
            "id": "FR-003",
            "name": "Xử lý OCR trích xuất thông tin",
            "desc": "Tự động phân tích và trích xuất dữ liệu dạng văn bản từ ảnh chụp CCCD bằng công nghệ OCR.",
            "actor": "OCR Service",
            "trigger": "Ảnh CCCD tải lên máy chủ thành công (FR-002).",
            "pre": "Hệ thống đã lưu trữ ảnh mặt trước và mặt sau CCCD hợp lệ.",
            "main": "1. Hệ thống gửi ảnh CCCD đến OCR Service.\n2. OCR Service phân tích và trích xuất: Số định danh, Họ tên, Ngày sinh, Địa chỉ thường trú.\n3. Hiển thị thông tin trích xuất lên ứng dụng di động để khách hàng kiểm tra và xác nhận.",
            "alt": "Khách hàng có thể bổ sung các trường thông tin phụ như Nghề nghiệp, Nơi cấp nếu thông tin OCR bị khuyết thiếu.",
            "exc": "Điểm tin cậy OCR cho các trường bắt buộc dưới 90%: Hệ thống từ chối kết quả và yêu cầu người dùng chụp lại CCCD sắc nét hơn.",
            "post": "Thông tin cá nhân trích xuất từ CCCD được khách hàng xác nhận chính xác và lưu vào database phiên."
        },
        {
            "id": "FR-004",
            "name": "Kiểm tra thực thể sống (Liveness Check)",
            "desc": "Xác minh người thực hiện giao dịch là người thật đang tương tác trước camera thông qua các cử chỉ sinh trắc học trực tiếp.",
            "actor": "User, Face Verification Service",
            "trigger": "Xác nhận thông tin OCR thành công (FR-003).",
            "pre": "Dữ liệu định danh cá nhân của phiên đã được ghi nhận.",
            "main": "1. Ứng dụng kích hoạt camera trước và hiển thị hướng dẫn cử động đầu (nhìn thẳng, quay trái, quay phải, nháy mắt).\n2. Ứng dụng ghi nhận video ngắn và truyền về hệ thống xử lý sinh trắc học.\n3. Hệ thống trả về trạng thái xác thực Liveness thành công (Pass).",
            "alt": "Không có.",
            "exc": "Phát hiện giả mạo khuôn mặt (video giả lập, ảnh in sẵn, mặt nạ): Hệ thống chặn phiên giao dịch, cảnh báo gian lận và khóa thiết bị.",
            "post": "Xác minh Liveness thành công đạt trạng thái Pass."
        },
        {
            "id": "FR-005",
            "name": "Đối sánh khuôn mặt (Verify Face / Face Matching)",
            "desc": "So khớp sinh trắc học khuôn mặt từ video Liveness Check với ảnh chân dung trên thẻ CCCD gốc.",
            "actor": "Face Verification Service",
            "trigger": "Hoàn thành Liveness Check thành công (FR-004).",
            "pre": "Hệ thống có ảnh gốc trên CCCD (sau OCR) và ảnh khuôn mặt từ Liveness Check.",
            "main": "1. Hệ thống trích xuất đặc trưng sinh trắc học của hai ảnh chân dung.\n2. Thực hiện đối so sánh điểm tương đồng sinh trắc học.\n3. Điểm số tương đồng vượt ngưỡng quy định (>= 85%).",
            "alt": "Điểm tương đồng cận biên (75% - 84%): Phiên giao dịch được lưu vết gắn cờ nghi ngờ và chuyển tiếp cho Admin phê duyệt thủ công sau đó.",
            "exc": "Điểm tương đồng dưới 75%: Hệ thống tự động từ chối mở tài khoản và thông báo khuôn mặt không khớp giấy tờ tùy thân.",
            "post": "Xác minh khuôn mặt sinh trắc học thành công."
        },
        {
            "id": "FR-006",
            "name": "Kích hoạt tài khoản tự động (Activate Account)",
            "desc": "Khởi tạo thông tin khách hàng mới và tự động mở tài khoản thanh toán trên Core Banking.",
            "actor": "Hệ thống Core Banking, SMS/Email Gateway",
            "trigger": "Đạt tất cả các kiểm tra eKYC tự động thành công (FR-001 đến FR-005).",
            "pre": "Hồ sơ thông tin khách hàng ở trạng thái Hợp lệ toàn diện (Valid & Approved).",
            "main": "1. Hệ thống tự động gửi yêu cầu tạo mã CIF và số tài khoản thanh toán sang Core Banking.\n2. Core Banking khởi tạo thành công và phản hồi số tài khoản.\n3. Hệ thống gửi SMS/Email thông báo thông tin tài khoản và mật khẩu đăng nhập tạm thời dịch vụ Ngân hàng số cho khách hàng.",
            "alt": "Đối với hồ sơ bị gắn cờ nghi ngờ cận biên: Quản trị viên (Admin) xem xét phê duyệt trên Admin Portal để kích hoạt tài khoản.",
            "exc": "Sự cố kết nối Core Banking: Giao dịch tạo tài khoản bị rollback, ghi log lỗi hệ thống và thông báo khách hàng thử lại sau.",
            "post": "Tài khoản thanh toán của khách hàng được kích hoạt thành công trên Core Banking."
        }
    ]
    
    for fr in frs:
        doc.add_heading(f"{fr['id']}: {fr['name']}", level=2)
        
        table_fr = doc.add_table(rows=10, cols=2)
        style_table(table_fr)
        
        fr_fields = [
            ("Requirement ID", fr["id"]),
            ("Tên chức năng", fr["name"]),
            ("Mô tả", fr["desc"]),
            ("Actor", fr["actor"]),
            ("Trigger", fr["trigger"]),
            ("Preconditions", fr["pre"]),
            ("Main Flow", fr["main"]),
            ("Alternative Flow", fr["alt"]),
            ("Exception Flow", fr["exc"]),
            ("Postconditions", fr["post"]),
        ]
        
        for idx, (label, content) in enumerate(fr_fields):
            row = table_fr.rows[idx]
            row.cells[0].paragraphs[0].add_run(label).bold = True
            row.cells[1].paragraphs[0].add_run(content)
            
        p_cap_fr = doc.add_paragraph()
        p_cap_fr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_cap_fr = p_cap_fr.add_run(f"Bảng {3 + frs.index(fr)}: Chi tiết yêu cầu chức năng {fr['id']}")
        run_cap_fr.font.italic = True
        run_cap_fr.font.size = Pt(10)
        
    doc.add_page_break()
    
    # 4. Non-Functional Requirements
    doc.add_heading("4. Non-Functional Requirements", level=1)
    
    table_nfr = doc.add_table(rows=7, cols=3)
    style_table(table_nfr)
    
    hdr_nfr = table_nfr.rows[0].cells
    hdr_nfr[0].paragraphs[0].add_run("ID & Nhóm NFR").bold = True
    hdr_nfr[1].paragraphs[0].add_run("Yêu cầu cụ thể").bold = True
    hdr_nfr[2].paragraphs[0].add_run("Chỉ số đo lường (KPI)").bold = True
    
    nfrs = [
        ("NFR-001: Security", "Mã hóa toàn bộ dữ liệu nhạy cảm truyền tải qua HTTPS (TLS 1.3) và mã hóa dữ liệu tĩnh (Data at Rest) bằng AES-256.", "100% kết nối API được mã hóa."),
        ("NFR-002: Performance", "Thời gian phản hồi cho các dịch vụ sinh trắc học và OCR phải nhanh chóng để giảm thiểu drop-off.", "OCR < 2s; Face Matching < 3s."),
        ("NFR-003: Reliability", "Hệ thống có cơ chế tự phục hồi, ghi nhật ký lỗi đầy đủ và không làm treo phiên ứng dụng của người dùng.", "Tỷ lệ xử lý giao dịch thành công đạt >= 99.9%."),
        ("NFR-004: Availability", "Hệ thống định danh eKYC trực tuyến phải hoạt động liên tục 24/7/365 để phục vụ khách hàng mọi lúc.", "Uptime SLA tối thiểu đạt 99.9%."),
        ("NFR-005: Scalability", "Khả năng đáp ứng tải lượng người dùng đăng ký mở tài khoản tăng cao cùng một thời điểm.", "Hỗ trợ tối thiểu 500 giao dịch đồng thời (TPS)."),
        ("NFR-006: Compliance", "Tuân thủ quy định phòng chống rửa tiền (AML), Thông tư 16/2020/TT-NHNN của NHNN và Nghị định 13/2023/NĐ-CP.", "Đạt kết quả kiểm toán tuân thủ 100%.")
    ]
    
    for idx, (id_group, req, kpi) in enumerate(nfrs, start=1):
        row = table_nfr.rows[idx]
        row.cells[0].paragraphs[0].add_run(id_group).bold = True
        row.cells[1].paragraphs[0].add_run(req)
        row.cells[2].paragraphs[0].add_run(kpi)
        
    p_cap_nfr = doc.add_paragraph()
    p_cap_nfr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap_nfr = p_cap_nfr.add_run("Bảng 9: Danh sách các yêu cầu phi chức năng")
    run_cap_nfr.font.italic = True
    run_cap_nfr.font.size = Pt(10)
    
    doc.add_page_break()
    
    # 5. Visual Diagram
    doc.add_heading("5. Visual Diagram", level=1)
    
    p = doc.add_paragraph()
    p.add_run("Dưới đây là sơ đồ Use Case Diagram thể hiện mối quan hệ tương tác giữa các Lớp người dùng (Actors) và các Trường hợp sử dụng (Use Cases) trong quy trình định danh điện tử eKYC.")
    
    # Insert downloaded image
    if os.path.exists("usecase.png"):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture("usecase.png", width=Inches(6.0))
        
        p_img_cap = doc.add_paragraph()
        p_img_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_img_cap = p_img_cap.add_run("Hình 1: Sơ đồ Use Case tổng quan hệ thống eKYC")
        run_img_cap.font.italic = True
        run_img_cap.font.size = Pt(10)
    else:
        doc.add_paragraph("[Lỗi: Không tìm thấy tệp sơ đồ usecase.png]")
        
    add_header_footer(doc)
    
    doc.save("file2.docx")
    print("file2.docx generated successfully.")

def write_markdown_file():
    mermaid_code = """usecaseDiagram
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
"""
    
    markdown_content = f"""# TÀI LIỆU ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) - HỆ THỐNG eKYC (ABC BANK)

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
{mermaid_code}
```
"""
    with open("file2.md", "w", encoding="utf-8") as f:
        f.write(markdown_content)
    print("file2.md generated successfully.")

def convert_docx_to_pdf():
    word = None
    try:
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        
        docx_path = os.path.abspath("file2.docx")
        pdf_path = os.path.abspath("file2.pdf")
        
        print(f"Opening {docx_path} for PDF conversion...")
        doc = word.Documents.Open(docx_path)
        
        # Update fields (TOC, Page Numbers, etc.)
        print("Updating document fields...")
        doc.Fields.Update()
        
        # Save as PDF (wdFormatPDF = 17)
        print(f"Saving PDF to {pdf_path}...")
        doc.SaveAs(pdf_path, FileFormat=17)
        doc.Close()
        print("PDF generated successfully.")
    except Exception as e:
        print("Error converting DOCX to PDF:", str(e))
    finally:
        if word:
            word.Quit()

if __name__ == "__main__":
    # 1. Download diagram image
    download_mermaid_image()
    
    # 2. Write Markdown file
    write_markdown_file()
    
    # 3. Generate DOCX
    generate_docx()
    
    # 4. Convert to PDF
    convert_docx_to_pdf()
