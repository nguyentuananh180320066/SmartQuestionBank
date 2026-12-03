package controller;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import service.ApiClient;
import service.TienIch;

/**
 * Trang thêm câu hỏi, địa chỉ: /them
 *  - Nút "Kiểm tra trùng" (hanhdong = kiemtra): gọi API /kiem-tra-trung, chưa lưu.
 *  - Nút "Lưu câu hỏi"    (hanhdong = luu)    : gọi API /them-cau-hoi để lưu vào kho.
 */
@WebServlet(name = "ThemCauHoi", urlPatterns = {"/them"})
public class ThemCauHoi extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        request.setAttribute("form", new HashMap<String, String>());
        TienIch.napDanhMuc(request);
        request.getRequestDispatcher("/them.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        Map<String, String> form = TienIch.docForm(request);
        request.setAttribute("form", form);
        TienIch.napDanhMuc(request);

        String hanhDong = form.get("hanhdong");

        if ("kiemtra".equals(hanhDong)) {
            // ----- Kiểm tra trùng -----
            try {
                Map<String, Object> yeuCau = new HashMap<String, Object>();
                yeuCau.put("noi_dung", form.get("noi_dung"));
                yeuCau.put("ma_mon_hoc", TienIch.rongThanhNull(form.get("ma_mon_hoc")));
                yeuCau.put("so_ket_qua", 5);

                Map<String, Object> ketQua = ApiClient.guiDuLieu("/kiem-tra-trung", yeuCau);
                request.setAttribute("daKiemTra", Boolean.TRUE);
                request.setAttribute("coGiong", ketQua.get("co_giong"));
                request.setAttribute("ketQua", ketQua.get("ket_qua"));
            } catch (Exception e) {
                request.setAttribute("loi", "Không kiểm tra được: " + e.getMessage());
            }

        } else if ("luu".equals(hanhDong)) {
            // ----- Lưu câu hỏi -----
            try {
                Map<String, Object> yeuCau = new HashMap<String, Object>();
                yeuCau.put("ma_mon_hoc", form.get("ma_mon_hoc"));
                yeuCau.put("ten_chuong", TienIch.rongThanhNull(form.get("ten_chuong")));
                yeuCau.put("bloom", TienIch.rongThanhNull(form.get("bloom")));
                yeuCau.put("clo", TienIch.rongThanhNull(form.get("clo")));
                yeuCau.put("loai_cau_hoi", form.get("loai_cau_hoi"));
                yeuCau.put("noi_dung", form.get("noi_dung"));
                yeuCau.put("phuong_an_a", TienIch.rongThanhNull(form.get("phuong_an_a")));
                yeuCau.put("phuong_an_b", TienIch.rongThanhNull(form.get("phuong_an_b")));
                yeuCau.put("phuong_an_c", TienIch.rongThanhNull(form.get("phuong_an_c")));
                yeuCau.put("phuong_an_d", TienIch.rongThanhNull(form.get("phuong_an_d")));
                yeuCau.put("dap_an", TienIch.rongThanhNull(form.get("dap_an")));

                Map<String, Object> ketQua = ApiClient.guiDuLieu("/them-cau-hoi", yeuCau);
                request.setAttribute("thongBao", "Đã lưu câu hỏi với mã " + ketQua.get("ma_cau_hoi"));
                request.setAttribute("form", new HashMap<String, String>());   // xoá form sau khi lưu
            } catch (Exception e) {
                request.setAttribute("loi", "Không lưu được: " + e.getMessage());
            }
        }

        request.getRequestDispatcher("/them.jsp").forward(request, response);
    }
}
