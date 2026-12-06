#chat-ftps.py
import socket
import threading
import tkinter as tk
from tkinter import scrolledtext
from PIL import Image, ImageTk
import io
import sys
from tkinter import scrolledtext
from tkinter import filedialog
import os
# =================== Socket 初始化 =====================
SERVER_PORT = 10000  # 主要聊天連線的 port
BUFFER_SIZE = 1024  # 每次接收資料的大小
# 建立 TCP Socket
try:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print("建立 TCP Socket")
except socket.error as msg:
    print(f"無法創建 Socket. 錯誤碼： {msg.errno} 錯誤訊息： {msg.strerror}")
    sys.exit()
    
# 綁定主機的 IP 和 port
try:
    server_socket.bind(('', SERVER_PORT))
    print(f"Socket 綁定到端口 {SERVER_PORT} 成功")
except socket.error as msg:
    print(f"無法綁定 Socket. 錯誤碼： {msg.errno} 錯誤訊息： {msg.strerror}")
    server_socket.close()
    sys.exit()

# 等待 client 端連線
server_socket.listen(1)
print("等待 Client 連線中...")
conn, addr = server_socket.accept()
client_ip = addr[0]

print(f"已連線，來自 {addr}")

# =================== GUI 初始化 =====================
window = tk.Tk()
window.title("Server") # 視窗標題
window.geometry("400x500")  # 視窗大小

selected_image_path = None

# 顯示 Server 標題
top_frame = tk.Frame(window, relief="solid", bd=1)
top_frame.pack(fill="x")
tk.Label(top_frame, text="Server", font=("Arial", 12)).pack()

# 顯示 client IP 與 Port
mid_frame = tk.Frame(window, relief="solid", bd=1)
mid_frame.pack(fill="x")
tk.Label(mid_frame, text=f"Client IP: {addr[0]}", width=25, anchor="w").grid(row=0, column=0, padx=5)
tk.Label(mid_frame, text=f"Client Port: {addr[1]}", width=25, anchor="w").grid(row=0, column=1, padx=5)

# 顯示聊天訊息的文字框
chat_display = scrolledtext.ScrolledText(window, width=60, height=20, state="disabled", wrap="word")
chat_display.pack(padx=10, pady=5, fill="both", expand=False)

# 輸入訊息的文字區域
text_frame = tk.Frame(window)
text_frame.pack(fill="x", padx=10)

text_area = tk.Text(text_frame, height=4, wrap="word")
text_area.pack(fill="x")

img_frame = tk.Frame(window)
img_frame.pack(pady=10)
img_label = tk.Label(img_frame)
img_label.pack()

# =================== 功能函式 =====================
# 傳送文字訊息給 client
def send_text():
    message = text_area.get("1.0", tk.END).strip()
    if message:
        try:
            conn.send(f"TEXT|{message}<<END>>".encode()) # 加上訊息結尾標記<<END>>
            update_chat_display(f"Server IP({local_ip})：{message}") # 在聊天框顯示
            text_area.delete("1.0", tk.END) # 清除輸入框
        except Exception as e:
            update_chat_display(f"[錯誤] 無法傳送訊息：{e}")

# 更新聊天框內容
def update_chat_display(message):
    chat_display.config(state="normal")
    chat_display.insert(tk.END, message + "\n")
    chat_display.config(state="disabled")
    chat_display.see(tk.END)
    
# 接收來自 client 的訊息（文字與圖片）
def receive_messages():
    global conn
    buffer = b"" # 暫存文字訊息
    image_info = None
    image_data = b""
    remaining_image_bytes = 0
    expecting_image = False

    while True:
        try:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break

            if expecting_image:
                # 正在接收圖片資料
                image_data += data
                remaining_image_bytes -= len(data)
                if remaining_image_bytes <= 0:
                    # 圖片接收完成，儲存並顯示
                    filename, _ = image_info
                    with open("recv_" + filename, "wb") as f:
                        f.write(image_data)

                    try:
                        image = Image.open("recv_" + filename)
                        image = image.resize((200, 150))
                        img = ImageTk.PhotoImage(image)

                        # 儲存 image reference 防止被回收
                        if not hasattr(chat_display, 'images'):
                            chat_display.images = []
                        chat_display.images.append(img)

                        chat_display.config(state="normal")
                        chat_display.insert(tk.END, f"Client IP({addr[0]})（圖片）：\n")
                        chat_display.image_create(tk.END, image=img)
                        chat_display.insert(tk.END, "\n")
                        chat_display.config(state="disabled")
                        chat_display.see(tk.END)
                    except Exception as e:
                        update_chat_display(f"[錯誤] 顯示圖片失敗：{e}")
                    
                    # 重設狀態
                    image_info = None
                    image_data = b""
                    expecting_image = False
            else:
                # 接收文字訊息
                buffer += data
                while b"<<END>>" in buffer:
                    line, buffer = buffer.split(b"<<END>>", 1)
                    line_str = line.decode(errors='ignore')
                    if line_str.startswith("TEXT|"):
                        update_chat_display(f"Client IP({addr[0]})：" + line_str[5:])
                    elif line_str.startswith("IMG|"):
                        _, filename, size = line_str.split("|")
                        image_info = (filename, int(size))
                        image_data = b""
                        remaining_image_bytes = int(size)
                        expecting_image = True
                    elif line_str == "ENDIMG":
                        # 如果圖片接收已完成，這行只當作結束標記，不做任何事
                        pass
        except Exception as e:
            update_chat_display(f"伺服器已關閉")
            # 關閉連線與 socket
            conn.close()
            server_socket.close()
            break

# 啟動圖片接收用的 socket server（port 10001）
def start_image_server():
    image_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    image_socket.bind(('', 10001))
    image_socket.listen(1)
    print("圖片接收伺服器啟動，等待連線中（port 10001）...")

    while True:
        img_conn, img_addr = image_socket.accept()
        print(f"圖片連線來自：{img_addr}")
        threading.Thread(target=handle_image_connection, args=(img_conn,), daemon=True).start()

# 處理 client 傳來的圖片
def handle_image_connection(img_conn):
    try:
        header = b""
        while b"\n" not in header:
            header += img_conn.recv(1)
        header_str = header.decode()
        if header_str.startswith("IMG|"):
            _, filename, size = header_str.strip().split("|")
            size = int(size)
            image_data = b""
            while len(image_data) < size:
                chunk = img_conn.recv(BUFFER_SIZE)
                if not chunk:
                    break
                image_data += chunk

            with open("recv_" + filename, "wb") as f:
                f.write(image_data)

            image = Image.open("recv_" + filename)
            image = image.resize((200, 150))
            img = ImageTk.PhotoImage(image)

            if not hasattr(chat_display, 'images'):
                chat_display.images = []
            chat_display.images.append(img)

            chat_display.config(state="normal")
            chat_display.insert(tk.END, f"Client IP({addr[0]})（圖片）：\n")
            chat_display.image_create(tk.END, image=img)
            chat_display.insert(tk.END, "\n")
            chat_display.config(state="disabled")
            chat_display.see(tk.END)
    except Exception as e:
        update_chat_display(f"[圖片接收錯誤]：{e}")
    finally:
        img_conn.close()
        
# 傳送圖片給 client
def send_image_to_client(file_path, client_ip):
    try:
        with open(file_path, 'rb') as f:
            data = f.read()
        filename = os.path.basename(file_path)
        
        img_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        img_socket.connect((client_ip, 10001))  # 指定 client 的 IP
        img_socket.sendall(f"IMG|{filename}|{len(data)}\n".encode())
        for i in range(0, len(data), BUFFER_SIZE):
            img_socket.sendall(data[i:i+BUFFER_SIZE])
        img_socket.sendall(b"ENDIMG\n")
        img_socket.close()
    except Exception as e:
        print(f"[圖片傳送失敗]：{e}")
        
# 選擇圖片並傳送
def load_and_send_image_to_client():
    file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.png;*.jpeg")])
    if file_path:
        image = Image.open(file_path)
        image = image.resize((200, 150))
        img = ImageTk.PhotoImage(image)
        
        # 儲存 image reference 防止被回收
        if not hasattr(chat_display, 'images'):
            chat_display.images = []
        chat_display.images.append(img)
        # 在聊天框中顯示圖片
        chat_display.config(state="normal")
        chat_display.insert(tk.END, "Server IP("+local_ip+")（圖片）：\n")
        chat_display.image_create(tk.END, image=img)
        chat_display.insert(tk.END, "\n")  # 換行
        chat_display.config(state="disabled")
        chat_display.see(tk.END)
        send_image_to_client(file_path, client_ip)  # 記得傳入 client IP
# =================== 執行緒啟動 =====================
# 啟動接收訊息的執行緒
recv_thread = threading.Thread(target=receive_messages, daemon=True)
recv_thread.start()
# 啟動圖片接收的執行緒
image_thread = threading.Thread(target=start_image_server, daemon=True)
image_thread.start()
# 取得本機 IP
hostname = socket.gethostname()
local_ip = socket.gethostbyname(hostname)
# =================== 下方按鈕 =====================
btn_frame = tk.Frame(window)
btn_frame.pack(side="bottom", fill="x", pady=10)
tk.Button(btn_frame, text="圖片", command=load_and_send_image_to_client).pack(side="left", padx=5)
tk.Button(btn_frame, text="傳送", command=send_text).pack(side="left", padx=5)
# =================== 啟動主視窗 =====================
window.mainloop()
# 視窗關閉後關閉 socket 連線
conn.close()
server_socket.close()



