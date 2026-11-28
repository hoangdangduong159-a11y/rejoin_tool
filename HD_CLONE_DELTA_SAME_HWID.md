# HƯỚNG DẪN CLONE DELTA CÙNG HWID (SAME HWID LITE) BẰNG APP CLONER

Tài liệu kỹ thuật giải thích nguyên lý hoạt động của cơ chế **Same HWID** trên Delta Executor và quy trình thiết lập chuẩn trên **App Cloner** để nhân bản không giới hạn số lượng tab mà vẫn giữ nguyên cùng một mã định danh phần cứng (HWID).

---

## 1. NGUYÊN LÝ HOẠT ĐỘNG: TẠI SAO BẢN GỐC KHÔNG THỂ CLONE CÙNG HWID?

### Cơ chế nhận diện HWID của Delta Executor
Delta sinh mã HWID thông qua thuật toán băm (hash) kết hợp từ các định danh thiết bị ở tầng native (C/C++) và Java:
1. `Settings.Secure.getString(resolver, Settings.Secure.ANDROID_ID)`
2. `Build.SERIAL` và các thuộc tính hệ thống `ro.serialno`, `ro.boot.serialno`.

### Vì sao bản Stock Delta (`Delta-2.747.1486.apk`) không thể clone cùng HWID?
- Từ phiên bản **Android 8.0 (API 26)** trở đi, hệ điều hành Android áp dụng cơ chế bảo mật phân lập: `ANDROID_ID` được sinh ngẫu nhiên theo **từng ứng dụng** dựa trên tổ hợp `(Signing Key + Package Name + User ID)`.
- Khi bạn sử dụng App Cloner để nhân bản bản gốc sang các gói mới (ví dụ `com.roblox.client.clone1`, `com.roblox.client.clone2`...), hệ điều hành Android sẽ tự động cung cấp các chuỗi `ANDROID_ID` hoàn toàn khác nhau cho từng gói.
- Bản gốc không có cơ chế can thiệp tầng runtime, do đó mỗi bản clone **bắt buộc** sẽ có một HWID khác nhau.

### Giải pháp trên bản Delta Same HWID Lite (Modded)
Bản **Delta Same HWID Lite** đã được tích hợp bộ công cụ can thiệp động **Frida Gadget**:
- Trong `classes2.dex` tại phương thức khởi tạo (`Lje/p;->i`), mã bytecode thực hiện nạp thư viện:
  ```smali
  const-string v0, "gadget"
  invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
  ```
- Thư viện `lib/arm64-v8a/libgadget.so` sẽ tự động đọc cấu hình `libgadget.config.so` và thực thi script `libhook.js.so`.
- Script hook đã can thiệp trực tiếp vào hai tầng:
  1. **Java Hook**: Chặn phương thức `android.provider.Settings$Secure.getString` khi tham số là `"android_id"`, luôn ép trả về hằng số cố định:
     ```javascript
     const FIX_AID = "ZMCloneTabOnTop";
     ```
  2. **Native Libc Hook**: Đặt hook vào hàm hệ thống `__system_property_get` và `__system_property_read_callback` của `libc.so`, chặn đọc khóa `ro.serialno` và `ro.boot.serialno`, luôn ép trả về hằng số:
     ```javascript
     const FIX_SER = "006b274e";
     ```
  3. **License Hardcode & Cache Redirection**: Tự động liên kết cache `BAKE_LICENSE: "KEY_gZHwjvkkWiFxYndgwzwpWtJDQRMW7SoK"`.

Nhờ cơ chế này, bất kỳ bản sao nào mang theo bộ hook trên đều sẽ có các giá trị định danh giống nhau tuyệt đối 100%.

---

## 2. FILE GỐC ĐỂ CLONE (BASE APK)

Nếu lấy trực tiếp file APK đã clone trước đó (như `DeltaQTLiteSamehwidCloneVIP(ZM) 01-2.747.1486.apk_clone.apk`), App Cloner sẽ báo lỗi:
> *"The selected APK is already a clone. App Cloner cannot clone an existing clone."*

**Nguyên nhân:** File clone chứa metadata `cloneSettings.json` ở thư mục gốc của file APK.

**File Base sạch đã được chuẩn bị sẵn trên máy:**
- Đường dẫn: `/storage/emulated/0/Download/Delta_SameHWID_Lite_Base_For_AppCloner.apk`
- File này đã được loại bỏ `cloneSettings.json`, giữ nguyên toàn bộ Frida Gadget và kịch bản Same HWID. App Cloner sẽ nhận diện đây là một ứng dụng gốc và cho phép clone bình thường.

---

## 3. THIẾT LẬP CHUẨN TRÊN APP CLONER (BẮT BUỘC)

### Cách 1: Nạp nhanh bằng file `cloneSettings.json` (Khuyên dùng)
File cài đặt mẫu [cloneSettings.json](file:///data/data/com.termux/files/home/rejoin_tool/cloneSettings.json) trích xuất trực tiếp từ bản clone gốc đã được đính kèm trong repository và thư mục Download máy (`/storage/emulated/0/Download/cloneSettings.json`).
1. Mở **App Cloner** -> Chọn file base `Delta_SameHWID_Lite_Base_For_AppCloner.apk`.
2. Bấm vào biểu tượng menu **3 chấm** ở góc trên bên phải -> Chọn **Load clone settings** (hoặc **Restore settings**).
3. Chọn file `cloneSettings.json` từ thư mục Download.
4. App Cloner sẽ tự động điền toàn bộ cài đặt chuẩn (màu sắc, badge, quyền và hiển thị).

---

### Cách 2: Thiết lập thủ công theo bảng dưới đây

Mở **App Cloner** -> Chọn tab **APK Files** -> Bấm dấu `+` -> Chọn file:
`/storage/emulated/0/Download/Delta_SameHWID_Lite_Base_For_AppCloner.apk`

Cấu hình các mục theo bảng dưới đây:

### A. Clone Settings (Thiết lập cơ bản)
| Tùy chọn | Giá trị thiết lập | Ghi chú |
| :--- | :--- | :--- |
| **Clone number** | Số thứ tự (1, 2, 3...) hoặc **Batch cloning** | Tạo hàng loạt clone theo dải số |
| **Name** | Đổi tên tùy ý (VD: `Delta 1`, `Delta 2`) | Dễ quản lý trên màn hình chính |
| **Change icon color / Add badge** | Bật tùy chọn | Giúp phân biệt trực quan các tab |

### B. Privacy Options (Bảo mật & Định danh - CỰC KỲ QUAN TRỌNG)
> [!CAUTION]
> **TUYỆT ĐỐI KHÔNG BẬT** các tính năng ngẫu nhiên hóa (Randomize) Android ID hoặc Serial trong App Cloner. Nếu bật, App Cloner sẽ ghi đè giá trị ngẫu nhiên lên hook của Frida Gadget, dẫn đến việc mất tính năng Same HWID!

| Tùy chọn | Thiết lập | Giải thích |
| :--- | :--- | :--- |
| **Change Android ID** | **TẮT (OFF)** / Không chọn | Để script Frida Gadget tự kiểm soát và trả về `"ZMCloneTabOnTop"` |
| **Change Serial number** | **TẮT (OFF)** / Không chọn | Để script Frida Gadget tự kiểm soát và trả về `"006b274e"` |
| **Change IMEI / IMSI** | **TẮT (OFF)** | Không can thiệp |
| **Change Wi-Fi MAC address** | **TẮT (OFF)** | Không can thiệp |
| **Hide mock location / Hide root** | BẬT (Tùy chọn) | Giúp tăng độ ổn định |

### C. Storage Options (Tùy chọn lưu trữ & Thư viện)
| Tùy chọn | Thiết lập | Giải thích |
| :--- | :--- | :--- |
| **Extract native libraries** | **BẬT (ON)** | Bắt buộc để `libgadget.so` và `libhook.js.so` được giải nén ra thư mục `lib/` của ứng dụng |
| **Redirect external storage** | Tùy chọn | Có thể bật nếu muốn mỗi clone có một thư mục workspace riêng biệt |

### D. Display & Multi-Window Options (Tùy chọn cửa sổ cho Tool Rejoin)
| Tùy chọn | Thiết lập | Giải thích |
| :--- | :--- | :--- |
| **Freeform window support** | **BẬT (ON)** | Bắt buộc để tool `rejoin` hoặc `qh_rejoin` có thể tự động xếp lưới và đổi kích thước tab (`am task resize`) |
| **Allow resize window** | **BẬT (ON)** | Cho phép cửa sổ co giãn tự do |

### E. Cloning Options (Tùy chọn nhân bản)
| Tùy chọn | Thiết lập | Giải thích |
| :--- | :--- | :--- |
| **Skip native libraries** | **TẮT (OFF)** | BẮT BUỘC TẮT. Nếu bật, toàn bộ `libgadget.so` sẽ bị xóa và ứng dụng sẽ mất tính năng Same HWID! |
| **Increase compatibility** | **BẬT (ON)** | Khuyến nghị bật trên Android 11, 12, 13, 14 |

---

## 4. QUY TRÌNH XUẤT APK VÀ CÀI ĐẶT
1. Bấm vào nút biểu tượng **Checkmark (✔)** màu xanh trong App Cloner để tiến hành Build APK.
2. Quá trình đóng gói sẽ hoàn tất sau 1 - 2 phút.
3. Bấm **Install App** để cài đặt clone vào máy.
4. Lặp lại với các số thứ tự tiếp theo nếu bạn muốn tạo nhiều clone (`Delta 2`, `Delta 3`...).

---

## 5. KIỂM TRA ĐỐI CHIẾU HWID SAU KHI CÀI ĐẶT
1. Mở lần lượt từng clone vừa tạo.
2. Đăng nhập hoặc mở bảng điều khiển của Delta Executor.
3. Quan sát mã HWID / Key System: Tất cả các bản clone sẽ hiển thị mã HWID giống hệt nhau.
4. Lúc này, bạn có thể sử dụng cùng 1 Key bản quyền duy nhất cho toàn bộ các tab clone trên máy.

---

## 6. SỬ DỤNG VỚI REJOIN TOOL
Sau khi clone thành công, các package của clone (thường bắt đầu bằng `vip.ytcjk`, `com.roblox.client.*` hoặc theo cấu hình App Cloner) sẽ được tự động nhận diện bởi `rejoin_tool`:
```bash
# Quét danh sách package clone
python3 main.py detect

# Sắp xếp các tab vào lưới cửa sổ tự do
python3 main.py tabs sort

# Bật hệ thống tự động rejoin & quản lý tài khoản
python3 main.py run
```
