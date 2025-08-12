# Chatbot LLM với các Công cụ Tùy chỉnh

Dự án này triển khai một chatbot đơn giản được hỗ trợ bởi Mô hình Ngôn ngữ Lớn (LLM) có khả năng tương tác với người dùng và sử dụng các công cụ tùy chỉnh.

## Tính năng

*   **Trò chuyện Tương tác**: Tham gia vào các cuộc hội thoại với LLM.
*   **Tích hợp Công cụ**: LLM có thể gọi các hàm Python để thực hiện các tác vụ cụ thể.
*   **Khả năng Mở rộng**: Dễ dàng thêm các công cụ mới.
*   **Ghi nhật ký**: Ghi nhật ký chi tiết các tương tác của LLM và việc thực thi công cụ.

## Cài đặt

Để chạy chatbot này, bạn cần cài đặt Python và có quyền truy cập vào API của một LLM (ví dụ: Ollama đang chạy một mô hình cục bộ như `qwen3:8b`).

1.  **Sao chép kho lưu trữ**:
    ```bash
    git clone https://github.com/BinhDangNguyn/LLM_with_tools.git
    cd LLM_with_tools
    ```

2.  **Cài đặt các thư viện cần thiết**:
    Dự án này sử dụng thư viện `requests`.
    ```bash
    pip install requests
    ```

3.  **API LLM**:
    Đảm bảo API LLM của bạn đang chạy và có thể truy cập tại `http://localhost:11434/api/chat`. Nếu bạn đang sử dụng Ollama, bạn có thể khởi động một mô hình như `qwen3:8b` bằng cách:
    ```bash
    ollama run qwen3:8b
    ```
    Bạn có thể cần điều chỉnh `api_url` và `model_name` trong `main.py` nếu thiết lập của bạn khác.

## Cách sử dụng

Để khởi động chatbot, chạy script `main.py`:

```bash
python main.py
```

Chatbot sẽ khởi động, và bạn có thể nhập tin nhắn của mình. Gõ `exit`, `quit`, hoặc `thoát` để kết thúc phiên.

Ví dụ tương tác:

```
=== Bắt đầu chat với LLM (gõ 'exit' để thoát) ===
Bạn: hi
LLM: Chào em! Hiện tại TinZ đang triển khai dạy MOS Miễn Phí cho 2 phiên bản MOS 2019 và MOS 365. Em quan tâm đến phiên bản nào nhỉ? 😊
Bạn: thời tiết ở Hà Nội hôm nay thế nào?
[Tool get_weather Output]: {'city': 'Hà Nội', 'temperature': 30, 'unit': 'celsius', 'condition': 'sunny'}
LLM: Thời tiết ở Hà Nội hôm nay là 30 độ C và trời nắng nhé.
```

## Cấu trúc Dự án (`main.py`)

Tệp `main.py` là trái tim của ứng dụng chatbot, quản lý luồng chính của cuộc trò chuyện, tích hợp công cụ và ghi nhật ký.

### 1. Thiết lập Logger

Phần này cấu hình hệ thống ghi nhật ký để theo dõi các hoạt động của chatbot, bao gồm các tin nhắn gửi đến và nhận từ LLM, cũng như kết quả thực thi công cụ.

*   **`log_formatter`**: Định dạng cho các thông báo nhật ký.
*   **`log_file`**: Đường dẫn đến tệp nhật ký (`chatbot_debug.log`). Tệp này sẽ bị xóa mỗi khi `main.py` được chạy để đảm bảo nhật ký mới.
*   **`file_handler`**: Xử lý việc ghi nhật ký vào tệp.
*   **`console_handler`**: Xử lý việc ghi nhật ký ra console (màn hình).
*   **`logger`**: Đối tượng logger chính, được cấu hình để ghi nhật ký ở cấp độ `DEBUG` trở lên.
*   **Cấu hình Windows**: Đảm bảo mã hóa UTF-8 cho đầu ra console trên hệ điều hành Windows.

### 2. Lớp `ToolManager`

Lớp này chịu trách nhiệm quản lý và cung cấp các công cụ (hàm Python) mà LLM có thể sử dụng. Nó tự động tạo schema (định nghĩa) cho các công cụ dựa trên các hàm trong một module được chỉ định.

*   **`__init__(self, tools_module_name)`**
    *   **Mô tả**: Khởi tạo `ToolManager` bằng cách tải module chứa các công cụ và xây dựng schema cho chúng.
    *   **Tham số**:
        *   `tools_module_name` (str): Tên của module Python chứa các hàm công cụ (ví dụ: `"tools"` hoặc `"tools_new"`).
*   **`_build_tools_schema(self)`**
    *   **Mô tả**: Một phương thức nội bộ để tự động tạo schema JSON cho tất cả các hàm công cụ có sẵn trong module đã tải. Schema này được sử dụng để thông báo cho LLM về các công cụ mà nó có thể gọi, bao gồm tên, mô tả và tham số của chúng.
    *   **Trả về**: Một danh sách các schema công cụ.
*   **`get_function(self, name)`**
    *   **Mô tả**: Lấy một hàm công cụ cụ thể theo tên của nó.
    *   **Tham số**:
        *   `name` (str): Tên của hàm công cụ cần lấy.
    *   **Trả về**: Đối tượng hàm nếu tìm thấy, ngược lại là `None`.
*   **`get_schemas(self)`**
    *   **Mô tả**: Trả về danh sách các schema công cụ đã được xây dựng.
    *   **Trả về**: Một danh sách các schema công cụ.

### 3. Lớp `MemoryBuffer`

Lớp này quản lý lịch sử cuộc trò chuyện giữa người dùng và chatbot, lưu trữ các tin nhắn theo vai trò (system, user, assistant, tool).

*   **`__init__(self, system_prompt="")`**
    *   **Mô tả**: Khởi tạo bộ đệm bộ nhớ. Nếu có `system_prompt`, nó sẽ được thêm vào lịch sử như tin nhắn hệ thống đầu tiên.
    *   **Tham số**:
        *   `system_prompt` (str, tùy chọn): Tin nhắn hệ thống ban đầu để định cấu hình hành vi của LLM.
*   **`add_message(self, role, content, **kwargs)`**
    *   **Mô tả**: Thêm một tin nhắn mới vào lịch sử cuộc trò chuyện.
    *   **Tham số**:
        *   `role` (str): Vai trò của người gửi tin nhắn (ví dụ: "user", "assistant", "system", "tool").
        *   `content` (str): Nội dung của tin nhắn.
        *   `**kwargs`: Các đối số từ khóa bổ sung có thể được thêm vào tin nhắn (ví dụ: `tool_call_id`, `name` cho tin nhắn công cụ).
*   **`get_history(self)`**
    *   **Mô tả**: Trả về toàn bộ lịch sử cuộc trò chuyện.
    *   **Trả về**: Một danh sách các tin nhắn.
*   **`replace_history(self, new_history)`**
    *   **Mô tả**: Thay thế toàn bộ lịch sử cuộc trò chuyện bằng một lịch sử mới.
    *   **Tham số**:
        *   `new_history` (list): Danh sách các tin nhắn mới.

### 4. Lớp `LLMChatBot`

Đây là lớp chính điều khiển luồng trò chuyện, giao tiếp với API LLM và xử lý việc gọi công cụ.

*   **`__init__(self, model_name, api_url, tool_manager, memory_buffer)`**
    *   **Mô tả**: Khởi tạo chatbot với các cấu hình cần thiết.
    *   **Tham số**:
        *   `model_name` (str): Tên của mô hình LLM sẽ được sử dụng (ví dụ: `"qwen3:8b"`).
        *   `api_url` (str): URL của API LLM (ví dụ: `"http://localhost:11434/api/chat"`).
        *   `tool_manager` (`ToolManager`): Một thể hiện của `ToolManager` để quản lý các công cụ.
        *   `memory_buffer` (`MemoryBuffer`): Một thể hiện của `MemoryBuffer` để quản lý lịch sử cuộc trò chuyện.
*   **`_call_llm(self)`**
    *   **Mô tả**: Phương thức nội bộ để gửi lịch sử cuộc trò chuyện đến API LLM và nhận phản hồi. Nó xử lý các phản hồi của LLM, bao gồm cả tin nhắn văn bản và các yêu cầu gọi công cụ.
    *   **Lưu ý**: Phương thức này cũng in phản hồi của LLM ra console và ghi nhật ký chi tiết.
*   **`_handle_tool_calls(self, tool_calls)`**
    *   **Mô tả**: Xử lý các yêu cầu gọi công cụ từ LLM. Nó tìm kiếm hàm công cụ tương ứng, thực thi nó với các đối số được cung cấp và thêm kết quả của công cụ vào lịch sử cuộc trò chuyện. Sau khi xử lý tất cả các lệnh gọi công cụ, nó sẽ gọi lại LLM để tiếp tục cuộc trò chuyện.
    *   **Tham số**:
        *   `tool_calls` (list): Danh sách các đối tượng gọi công cụ được LLM yêu cầu.
*   **`chat(self)`**
    *   **Mô tả**: Phương thức công khai để bắt đầu phiên trò chuyện. Nó liên tục nhận đầu vào từ người dùng, thêm nó vào lịch sử và gọi LLM để tạo phản hồi. Phiên trò chuyện tiếp tục cho đến khi người dùng nhập "exit", "quit" hoặc "thoát".

### 5. Phần `if __name__ == "__main__":` (Ví dụ Chạy)

Phần này của script là điểm khởi đầu khi bạn chạy `main.py` trực tiếp. Nó thiết lập các thể hiện của `ToolManager`, `MemoryBuffer` và `LLMChatBot` với các cấu hình mặc định và bắt đầu phiên trò chuyện.

*   **`tool_manager = ToolManager("tools_new")`**: Khởi tạo `ToolManager` để tải các công cụ từ `tools_new.py`.
*   **`system_prompt = "..."`**: Định nghĩa tin nhắn hệ thống ban đầu cho chatbot.
*   **`memory = MemoryBuffer(system_prompt)`**: Khởi tạo `MemoryBuffer` với tin nhắn hệ thống.
*   **`bot = LLMChatBot(...)`**: Khởi tạo `LLMChatBot` với mô hình, URL API, trình quản lý công cụ và bộ đệm bộ nhớ đã cấu hình.
*   **`bot.chat()`**: Bắt đầu vòng lặp trò chuyện chính.