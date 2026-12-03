<%@page contentType="text/html" pageEncoding="UTF-8"%>
<%@page import="java.util.*, service.TienIch"%>
<%
    // Lấy dữ liệu do Servlet SinhDe chuẩn bị sẵn
    Map<String, String> form = (Map<String, String>) request.getAttribute("form");
    if (form == null) {
        form = new HashMap<String, String>();
    }
    Map<String, Object> danhMuc = (Map<String, Object>) request.getAttribute("danhMuc");
    List<Map<String, Object>> dsMon = TienIch.layDanhSachMap(danhMuc, "mon_hoc");

    List<Map<String, Object>> deThi = (List<Map<String, Object>>) request.getAttribute("deThi");
    List<Map<String, Object>> thieu = (List<Map<String, Object>>) request.getAttribute("thieu");
    Object soCauThucTe = request.getAttribute("soCauThucTe");
    Object diemGiongNhat = request.getAttribute("diemGiongNhat");
    String loi = (String) request.getAttribute("loi");
%>
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Sinh đề thi</title>
    <link rel="stylesheet" href="<%= request.getContextPath() %>/css/style.css">
</head>
<body>
<%@include file="menu.jsp" %>

<main>
    <h1>Sinh đề thi theo ma trận Bloom</h1>
    <p class="nho">Hệ thống chọn ngẫu nhiên câu hỏi theo tỷ lệ Bloom và bỏ qua câu quá giống câu đã chọn.</p>

    <% if (loi != null) { %>
        <div class="loi"><%= TienIch.esc(loi) %></div>
    <% } %>

    <form method="post" action="<%= request.getContextPath() %>/sinhde">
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
                <label>Tổng số câu</label>
                <input type="number" name="tong_so_cau" min="1" required value="<%= TienIch.esc(form.get("tong_so_cau")) %>">
            </div>
            <div>
                <label>Ngưỡng loại câu giống (0 đến 1)</label>
                <input type="text" name="nguong_trung" required value="<%= TienIch.esc(form.get("nguong_trung")) %>">
            </div>
        </div>

        <label>Tỷ lệ các mức Bloom (%)</label>
        <div class="hang">
            <div>
                <span class="nho">Nhận biết</span>
                <input type="number" name="ty_le_nhan_biet" min="0" step="any" required value="<%= TienIch.esc(form.get("ty_le_nhan_biet")) %>">
            </div>
            <div>
                <span class="nho">Thông hiểu</span>
                <input type="number" name="ty_le_thong_hieu" min="0" step="any" required value="<%= TienIch.esc(form.get("ty_le_thong_hieu")) %>">
            </div>
            <div>
                <span class="nho">Vận dụng</span>
                <input type="number" name="ty_le_van_dung" min="0" step="any" required value="<%= TienIch.esc(form.get("ty_le_van_dung")) %>">
            </div>
            <div>
                <span class="nho">Vận dụng cao</span>
                <input type="number" name="ty_le_van_dung_cao" min="0" step="any" required value="<%= TienIch.esc(form.get("ty_le_van_dung_cao")) %>">
            </div>
        </div>

        <button type="submit">Sinh đề</button>
    </form>

    <% if (deThi != null) { %>
        <div class="ok">
            Đề có <%= TienIch.soNguyen(soCauThucTe) %> câu.
            Điểm giống nhau cao nhất giữa hai câu trong đề: <%= TienIch.esc(diemGiongNhat) %>
        </div>

        <% if (thieu != null) { %>
            <% for (Map<String, Object> t : thieu) { %>
                <div class="canh-bao-hop">
                    Mức <b><%= TienIch.esc(t.get("bloom")) %></b>:
                    cần <%= TienIch.soNguyen(t.get("can")) %> câu,
                    chỉ chọn được <%= TienIch.soNguyen(t.get("chon_duoc")) %>
                    (<%= TienIch.esc(t.get("ly_do")) %>).
                </div>
            <% } %>
        <% } %>

        <%
            int stt = 0;
            for (Map<String, Object> c : deThi) {
                stt = stt + 1;
                Map<String, Object> phuongAn = (Map<String, Object>) c.get("phuong_an");
        %>
            <div class="cau-hoi">
                <b>Câu <%= stt %>.</b>
                <%= TienIch.esc(c.get("noi_dung")) %>
                <span class="nho">[<%= TienIch.esc(c.get("ma_cau_hoi")) %> - <%= TienIch.esc(c.get("bloom")) %> - <%= TienIch.esc(c.get("clo")) %>]</span>

                <% if ("Trắc nghiệm".equals(c.get("loai_cau_hoi")) && phuongAn != null) { %>
                    <ul class="phuong-an">
                        <% String[] cacChu = {"A", "B", "C", "D"}; %>
                        <% for (String chu : cacChu) { %>
                            <% if (phuongAn.get(chu) != null) { %>
                                <li><%= chu %>. <%= TienIch.esc(phuongAn.get(chu)) %></li>
                            <% } %>
                        <% } %>
                    </ul>
                <% } %>
                <div class="nho">Đáp án: <%= TienIch.esc(c.get("dap_an")) %></div>
            </div>
        <% } %>
    <% } %>
</main>
</body>
</html>
