package service;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import jakarta.servlet.http.HttpServletRequest;

/**
 * Các hàm nhỏ dùng chung cho Servlet và trang JSP.
 * Lưu ý: nếu NetBeans báo lỗi "javax.servlet" thì đổi thành "jakarta.servlet".
 */
public class TienIch {

    // Đổi các ký tự đặc biệt của HTML (<, >, &, ") để trang hiển thị an toàn.
    // Giá trị null thì trả về chuỗi rỗng.
    public static String esc(Object giaTri) {
        if (giaTri == null) {
            return "";
        }
        String chuoi = String.valueOf(giaTri);
        chuoi = chuoi.replace("&", "&amp;");
        chuoi = chuoi.replace("<", "&lt;");
        chuoi = chuoi.replace(">", "&gt;");
        chuoi = chuoi.replace("\"", "&quot;");
        return chuoi;
    }

    // Trả về " selected" nếu giá trị của option trùng giá trị đang chọn
    public static String selected(String giaTriOption, String giaTriDangChon) {
        if (giaTriOption != null && giaTriOption.equals(giaTriDangChon)) {
            return " selected";
        }
        return "";
    }

    // Gson đọc mọi số thành Double (2.0). Hàm này đổi lại thành số nguyên (2) để hiển thị.
    public static String soNguyen(Object giaTri) {
        if (giaTri instanceof Number) {
            return String.valueOf(((Number) giaTri).intValue());
        }
        return esc(giaTri);
    }

    // Chuỗi trống hoặc chỉ có dấu cách thì đổi thành null
    public static String rongThanhNull(String giaTri) {
        if (giaTri == null || giaTri.trim().isEmpty()) {
            return null;
        }
        return giaTri.trim();
    }

    // Đọc toàn bộ ô nhập của form vào một Map (tên ô -> giá trị)
    public static Map<String, String> docForm(HttpServletRequest request) {
        Map<String, String> form = new HashMap<String, String>();
        Map<String, String[]> cacThamSo = request.getParameterMap();
        for (Map.Entry<String, String[]> muc : cacThamSo.entrySet()) {
            String[] giaTri = muc.getValue();
            if (giaTri.length > 0) {
                form.put(muc.getKey(), giaTri[0]);
            }
        }
        return form;
    }

    // Lấy danh sách môn học, Bloom, CLO từ API để đổ vào các ô chọn
    public static void napDanhMuc(HttpServletRequest request) {
        try {
            request.setAttribute("danhMuc", ApiClient.layDuLieu("/danh-muc"));
        } catch (Exception e) {
            // API Python chưa chạy: tạo danh mục rỗng để trang vẫn hiện được
            Map<String, Object> rong = new HashMap<String, Object>();
            rong.put("mon_hoc", new ArrayList<Object>());
            rong.put("bloom", new ArrayList<Object>());
            rong.put("clo", new ArrayList<Object>());
            request.setAttribute("danhMuc", rong);
            request.setAttribute("loi", "Không kết nối được API Python (FastAPI). "
                    + "Hãy kiểm tra uvicorn đã chạy chưa.");
        }
    }

    // Lấy một danh sách các Map (ví dụ danh sách môn học) từ kết quả API
    @SuppressWarnings("unchecked")
    public static List<Map<String, Object>> layDanhSachMap(Map<String, Object> goc, String khoa) {
        if (goc == null || goc.get(khoa) == null) {
            return new ArrayList<Map<String, Object>>();
        }
        return (List<Map<String, Object>>) goc.get(khoa);
    }

    // Lấy một danh sách chuỗi (ví dụ danh sách Bloom) từ kết quả API
    @SuppressWarnings("unchecked")
    public static List<String> layDanhSachChuoi(Map<String, Object> goc, String khoa) {
        if (goc == null || goc.get(khoa) == null) {
            return new ArrayList<String>();
        }
        return (List<String>) goc.get(khoa);
    }
}
