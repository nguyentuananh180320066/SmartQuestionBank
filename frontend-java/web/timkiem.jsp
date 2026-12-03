<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="java.util.*, service.TienIch"%>
<%
    // Lấy dữ liệu do Servlet TimKiemNguNghia chuẩn bị sẵn
    Map<String, String> form = (Map<String, String>) request.getAttribute("form");
    if (form == null) {
        form = new HashMap<String, String>();
    }
    Map<String, Object> danhMuc = (Map<String, Object>) request.getAttribute("danhMuc");
    List<Map<String, Object>> dsMon = TienIch.layDanhSachMap(danhMuc, "mon_hoc");
    List<String> dsBloom = TienIch.layDanhSachChuoi(danhMuc, "bloom");
    List<String> dsClo = TienIch.layDanhSachChuoi(danhMuc, "clo");
    List<Map<String, Object>> ketQua = (List<Map<String, Object>>) request.getAttribute("ketQua");
    String loi = (String) request.getAttribute("loi");
%>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Tìm kiếm ngữ nghĩa</title>
    <link rel="stylesheet" href="<%= request.getContextPath() %>/css/style.css">
</head>
<body>
<%@include file="menu.jsp" %>

<main>
    <h1>Tìm kiếm câu hỏi theo ngữ nghĩa</h1>
    <p class="nho">Gõ điều bạn muốn tìm bằng lời của bạn, không cần khớp đúng từ khóa.</p>

    <% if (loi != null) { %>
        <div class="loi"><%= TienIch.esc(loi) %></div>
    <% } %>

    <form method="post" action="<%= request.getContextPath() %>/timkiem">
        <label>Nội dung cần tìm</label>
        <input type="text" name="cau_truy_van" required
               value="<%= TienIch.esc(form.get("cau_truy_van")) %>"
               placeholder="Ví dụ: các thuật toán sắp xếp có độ phức tạp O(n log n)">

        <div class="hang">
            <div>
                <label>Môn học</label>
                <select name="ma_mon_hoc">
                    <option value="">-- Tất cả --</option>
                    <% for (Map<String, Object> m : dsMon) { %>
                        <option value="<%= TienIch.esc(m.get("ma_mon_hoc")) %>"<%= TienIch.selected(String.valueOf(m.get("ma_mon_hoc")), form.get("ma_mon_hoc")) %>>
                            <%= TienIch.esc(m.get("ma_mon_hoc")) %> - <%= TienIch.esc(m.get("ten_mon_hoc")) %>
                        </option>
                    <% } %>
                </select>
            </div>
            <div>
                <label>Mức Bloom</label>
                <select name="bloom">
                    <option value="">-- Tất cả --</option>
                    <% for (String b : dsBloom) { %>
                        <option value="<%= TienIch.esc(b) %>"<%= TienIch.selected(b, form.get("bloom")) %>><%= TienIch.esc(b) %></option>
                    <% } %>
                </select>
            </div>
            <div>
                <label>CLO</label>
                <select name="clo">
                    <option value="">-- Tất cả --</option>
                    <% for (String c : dsClo) { %>
                        <option value="<%= TienIch.esc(c) %>"<%= TienIch.selected(c, form.get("clo")) %>><%= TienIch.esc(c) %></option>
                    <% } %>
                </select>
            </div>
        </div>

        <button type="submit">Tìm kiếm</button>
    </form>

    <% if (ketQua != null) { %>
        <% if (ketQua.isEmpty()) { %>
            <p>Không có kết quả.</p>
        <% } else { %>
            <table>
                <tr>
                    <th>Điểm</th><th>Mã</th><th>Môn</th><th>Bloom</th><th>CLO</th><th>Nội dung câu hỏi</th>
                </tr>
                <% for (Map<String, Object> r : ketQua) { %>
                    <tr>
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
    <% } %>
</main>
</body>
</html>
