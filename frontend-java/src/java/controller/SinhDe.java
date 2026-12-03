package controller;

import java.io.IOException;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import service.ApiClient;
import service.TienIch;

/**
 * Trang sinh đề thi, địa chỉ: /sinhde
 *  - Mở trang (GET): hiện form với giá trị mặc định.
 *  - Bấm nút Sinh đề (POST): gọi API /sinh-de rồi hiện đề thi.
 */
@WebServlet(name = "SinhDe", urlPatterns = {"/sinhde"})
public class SinhDe extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");

        // Giá trị mặc định hiện sẵn trong form
        Map<String, String> macDinh = new HashMap<String, String>();
        macDinh.put("tong_so_cau", "6");
        macDinh.put("ty_le_nhan_biet", "40");
        macDinh.put("ty_le_thong_hieu", "40");
        macDinh.put("ty_le_van_dung", "20");
        macDinh.put("ty_le_van_dung_cao", "0");
        macDinh.put("nguong_trung", "0.70");
        request.setAttribute("form", macDinh);

        TienIch.napDanhMuc(request);
        request.getRequestDispatcher("/sinhde.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        Map<String, String> form = TienIch.docForm(request);
        request.setAttribute("form", form);
        TienIch.napDanhMuc(request);

        try {
            // Ma trận Bloom: tên mức -> tỷ lệ phần trăm (giữ đúng thứ tự)
            Map<String, Object> tyLeBloom = new LinkedHashMap<String, Object>();
            tyLeBloom.put("Nhận biết", Double.parseDouble(form.get("ty_le_nhan_biet")));
            tyLeBloom.put("Thông hiểu", Double.parseDouble(form.get("ty_le_thong_hieu")));
            tyLeBloom.put("Vận dụng", Double.parseDouble(form.get("ty_le_van_dung")));
            tyLeBloom.put("Vận dụng cao", Double.parseDouble(form.get("ty_le_van_dung_cao")));

            Map<String, Object> yeuCau = new HashMap<String, Object>();
            yeuCau.put("ma_mon_hoc", form.get("ma_mon_hoc"));
            yeuCau.put("tong_so_cau", Integer.parseInt(form.get("tong_so_cau")));
            yeuCau.put("ty_le_bloom", tyLeBloom);
            yeuCau.put("nguong_trung", Double.parseDouble(form.get("nguong_trung")));

            Map<String, Object> ketQua = ApiClient.guiDuLieu("/sinh-de", yeuCau);
            request.setAttribute("deThi", ketQua.get("de_thi"));
            request.setAttribute("thieu", ketQua.get("thieu"));
            request.setAttribute("soCauThucTe", ketQua.get("so_cau_thuc_te"));
            request.setAttribute("diemGiongNhat", ketQua.get("diem_giong_nhat_trong_de"));
        } catch (Exception e) {
            request.setAttribute("loi", "Không sinh được đề: " + e.getMessage());
        }

        request.getRequestDispatcher("/sinhde.jsp").forward(request, response);
    }
}
