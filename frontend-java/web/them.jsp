<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="java.util.*, service.TienIch"%>
<%
    // Lấy dữ liệu do Servlet ThemCauHoi chuẩn bị sẵn
    Map<String, String> form = (Map<String, String>) request.getAttribute("form");
    if (form == null) {
        form = new HashMap<String, String>();
    }
    Map<String, Object> danhMuc = (Map<String, Object>) request.getAttribute("danhMuc");
    List<Map<String, Object>> dsMon = TienIch.layDanhSachMap(danhMuc, "mon_hoc");
    List<String> dsBloom = TienIch.layDanhSachChuoi(danhMuc, "bloom");
    List<String> dsClo = TienIch.layDanhSachChuoi(danhMuc, "clo");

    List<Map<String, Object>> ketQua = (List<Map<String, Object>>) request.getAttribute("ketQua");
    Boolean daKiemTra = (Boolean) request.getAttribute("daKiemTra");
    Boolean coGiong = (Boolean) request.getAttribute("coGiong");
    String loi = (String) request.getAttribute("loi");
    String thongBao = (String) request.getAttribute("thongBao");
%>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Thêm câu hỏi</title>
    <link rel="stylesheet" href="<%= request.getContextPath() %>/css/style.css">
</head>
<body>
<%@include file="menu.jsp" %>

<main>
    <h1>Thêm câu hỏi mới</h1>
    <p class="nho">Bấm "Kiểm tra trùng" để xem các câu giống trong kho trước khi lưu.</p>

    <% if (loi != null) { %>
        <div class="loi"><%= TienIch.esc(loi) %></div>
    <% } %>
    <% if (thongBao != null) { %>
        <div class="ok"><%= TienIch.esc(thongBao) %></div>
    <% } %>

    <form method="post" action="<%= request.getContextPath() %>/them">
        <div class="hang">
            <div>
                <label>Môn học</label>
                <select name="ma_mon_hoc" required>
                    <option value="">-- Chọn môn --</option>
                    <% for (Map<String, Object> m : dsMon) { %>
                        <option value="<%= TienIch.esc(m.get("ma_mon_hoc")) %>"<%= TienIch.selected(String.valueOf(m.get("ma_mon_hoc")), form.get("ma_mon_hoc")) %>>
                            <%= TienIch.esc(m.get("ma_mon_hoc")) %> - <%= TienIch.esc(m.get("ten_mon_hoc")) %>
                        </option>
                    <% } %>
                </select>
            </div>
            <div>
                <label>Loại câu hỏi</label>
                <select name="loai_cau_hoi">
                    <option value="Trắc nghiệm"<%= TienIch.selected("Trắc nghiệm", form.get("loai_cau_hoi")) %>>Trắc nghiệm</option>
                    <option value="Tự luận"<%= TienIch.selected("Tự luận", form.get("loai_cau_hoi")) %>>Tự luận</option>
                </select>
            </div>
        </div>

        <div class="hang">
            <div>
                <label>Chương</label>
                <input type="text" name="ten_chuong" value="<%= TienIch.esc(form.get("ten_chuong")) %>">
            </div>
            <div>
                <label>Mức Bloom</label>
                <select name="bloom">
                    <option value="">-- Chọn --</option>
                    <% for (String b : dsBloom) { %>
                        <option value="<%= TienIch.esc(b) %>"<%= TienIch.selected(b, form.get("bloom")) %>><%= TienIch.esc(b) %></option>
                    <% } %>
                </select>
            </div>
            <div>
                <label>CLO</label>
                <select name="clo">
                    <option value="">-- Chọn --</option>
                    <% for (String c : dsClo) { %>
                        <option value="<%= TienIch.esc(c) %>"<%= TienIch.selected(c, form.get("clo")) %>><%= TienIch.esc(c) %></option>
                    <% } %>
                </select>
            </div>
        </div>

        <label>Nội dung câu hỏi</label>
        <textarea name="noi_dung" required><%= TienIch.esc(form.get("noi_dung")) %></textarea>

        <div class="hang">
            <div>
                <label>Phương án A</label>
                <input type="text" name="phuong_an_a" value="<%= TienIch.esc(form.get("phuong_an_a")) %>">
            </div>
            <div>
                <label>Phương án B</label>
                <input type="text" name="phuong_an_b" value="<%= TienIch.esc(form.get("phuong_an_b")) %>">
            </div>
        </div>
        <div class="hang">
            <div>
                <label>Phương án C</label>
                <input type="text" name="phuong_an_c" value="<%= TienIch.esc(form.get("phuong_an_c")) %>">
            </div>
            <div>
                <label>Phương án D</label>
                <input type="text" name="phuong_an_d" value="<%= TienIch.esc(form.get("phuong_an_d")) %>">
            </div>
        </div>

        <label>Đáp án</label>
        <input type="text" name="dap_an" value="<%= TienIch.esc(form.get("dap_an")) %>"
               placeholder="Trắc nghiệm: gõ A, B, C hoặc D. Tự luận: gõ đáp án / hướng dẫn chấm">

        <button type="submit" name="hanhdong" value="kiemtra" class="phu">Kiểm tra trùng</button>
        <button type="submit" name="hanhdong" value="luu">Lưu câu hỏi</button>
    </form>

    <% if (daKiemTra != null && ketQua != null) { %>
        <% if (Boolean.TRUE.equals(coGiong)) { %>
            <div class="canh-bao-hop">Có câu trong kho giống câu mới (các dòng tô đỏ). Hãy xem lại trước khi lưu.</div>
        <% } else { %>
            <div class="ok">Không thấy câu nào giống nhiều trong kho.</div>
        <% } %>

        <table>
            <tr>
                <th>Điểm giống</th><th>Mã</th><th>Môn</th><th>Bloom</th><th>CLO</th><th>Nội dung câu trong kho</th>
            </tr>
            <% for (Map<String, Object> r : ketQua) { %>
                <tr<%= Boolean.TRUE.equals(r.get("canh_bao")) ? " class=\"canh-bao\"" : "" %>>
                    <td><%= TienIch.esc(r.get("diem")) %></td>
                    <td><%= TienIch.esc(r.get("ma_cau_hoi")) %></td>
                    <td><%= TienIch.esc(r.get("ma_mon_hoc")) %></td>
                    <td><%= TienIch.esc(r.get("bloom")) %></td>
                    <td><%= TienIch.esc(r.get("clo")) %></td>
                    <td><%= TienIch.esc(r.get("noi_dung")) %></td>
                </tr>
            <% } %>
        </table>
    <% } %>
</main>
</body>
</html>
