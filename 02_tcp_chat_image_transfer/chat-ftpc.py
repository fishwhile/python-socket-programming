import socket
import threading
import tkinter as tk
from PIL import Image, ImageTk
import io
import os
from tkinter import scrolledtext
from tkinter import filedialog, messagebox, scrolledtext

client_socket = None
BUFFER_SIZE = 1024 # 傳輸緩衝區大小

# 建立主視窗
window = tk.Tk()
window.title("Client")
window.geometry("400x550")

# 頂部區塊：標題
top_frame = tk.Frame(window, relief="solid", bd=1)
top_frame.pack(fill="x")
tk.Label(top_frame, text="Client", font=("Arial", 12)).pack()

# 中間區塊：輸入 Server IP 與 Port
mid_frame = tk.Frame(window, relief="solid", bd=1)
mid_frame.pack(fill="x", pady=5)

server_ip_var = tk.StringVar()
server_port_var = tk.StringVar()

tk.Label(mid_frame, text="Server IP:", anchor="w").grid(row=0, column=0, padx=5)
ip_entry = tk.Entry(mid_frame, textvariable=server_ip_var, width=15)
ip_entry.grid(row=0, column=1, padx=5)

tk.Label(mid_frame, text="Server Port:", anchor="w").grid(row=0, column=2, padx=5)
port_entry = tk.Entry(mid_frame, textvariable=server_port_var, width=10)
port_entry.grid(row=0, column=3, padx=5)

# 訊息顯示區（可滾動）
chat_display = scrolledtext.ScrolledText(window, width=60, height=20, state="disabled", wrap="word")
chat_display.pack(padx=10, pady=5, fill="both", expand=False)

# 輸入文字訊息區
text_frame = tk.Frame(window)
text_frame.pack(fill="x", padx=10, pady=5)

text_area = tk.Text(text_frame, height=4, wrap="word")
text_area.pack(fill="x")

# 將訊息加入聊天室顯示
def update_chat_display(message):
    chat_display.config(state="normal")
    chat_display.insert(tk.END, message + "\n")
    chat_display.config(state="disabled")
    chat_display.see(tk.END)

# 傳送文字訊息給伺服器
def send_text():
    global client_socket
    server_port_var.set("10000") # 預設傳文字使用 port 10000
    message = text_area.get("1.0", tk.END).strip()
    if message:
        try:
            client_socket.send(f"TEXT|{message}<<END>>".encode()) # 訊息格式加上結尾標記<<END>>
            update_chat_display(f"Client IP({local_ip})：" + message)
        except:
            messagebox.showerror("錯誤", "尚未連線或連線已中斷")
        text_area.delete("1.0", tk.END)

# 傳送圖片給伺服器
def send_image_to_server(file_path):
    try:
        with open(file_path, 'rb') as f:
            data = f.read()
        filename = os.path.basename(file_path)
        img_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        img_socket.connect((server_ip_var.get(), 10001)) # 連接圖片 socket
        img_socket.sendall(f"IMG|{filename}|{len(data)}\n".encode()) # 傳送圖片標頭
        for i in range(0, len(data), BUFFER_SIZE): # 分段傳送圖片
            img_socket.sendall(data[i:i+BUFFER_SIZE])
        img_socket.sendall(b"ENDIMG\n")
        img_socket.close()
    except Exception as e:
        update_chat_display(f"[錯誤] 傳送圖片失敗：{e}")

# 選擇圖片並顯示在聊天室，同時傳送給伺服器
def load_image():
    file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg;*.png;*.jpeg")])
    if file_path:
        try:
            image = Image.open(file_path)
            image = image.resize((200, 150))
            img = ImageTk.PhotoImage(image)
            if not hasattr(chat_display, 'images'):
                chat_display.images = []
            server_port_var.set("10001") 
            chat_display.images.append(img)
            chat_display.config(state="normal")
            chat_display.insert(tk.END, f"Client IP({local_ip})（圖片）：\n")
            chat_display.image_create(tk.END, image=img)
            chat_display.insert(tk.END, "\n")
            chat_display.config(state="disabled")
            chat_display.see(tk.END)
            threading.Thread(target=send_image_to_server, args=(file_path,), daemon=True).start()
        except Exception as e:
            update_chat_display(f"[錯誤] 圖片處理失敗：{e}")

# 關閉連線與視窗
def end_connection():
    global client_socket
    if client_socket:
        client_socket.close()
    window.quit()

# 接收來自伺服器的文字訊息
def receive_messages():
    global client_socket
    buffer = b""
    while True:
        try:
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                break
            buffer += data
            while b"<<END>>" in buffer: # 分段組合完整訊息
                line, buffer = buffer.split(b"<<END>>", 1)
                line_str = line.decode(errors='ignore')
                if line_str.startswith("TEXT|"):
                    update_chat_display(f"Server IP({server_ip_var.get()})：" + line_str[5:])
        except Exception:
            update_chat_display("伺服器已關閉")
            break

# 連線到伺服器
def connect_to_server(event=None):
    global client_socket
    ip = server_ip_var.get()
    port = server_port_var.get()
    if not ip or not port:
        return
    try:
        port = int(port)
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((ip, port))
        update_chat_display(f"已連線至 {ip}:{port}")
        threading.Thread(target=receive_messages, daemon=True).start()
    except Exception as e:
        messagebox.showerror("連線失敗", str(e))
        client_socket = None
        
# 啟動圖片接收伺服器（監聽 port 10001）
def start_image_server():
    image_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    image_socket.bind(('', 10001))
    image_socket.listen(1)
    
    print("圖片伺服器啟動（port 10001）...")

    while True:
        img_conn, img_addr = image_socket.accept()
        threading.Thread(target=handle_image_connection, args=(img_conn,), daemon=True).start()

# 處理圖片接收與顯示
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
            chat_display.insert(tk.END, f"Server IP({server_ip_var.get()})（圖片）：\n")
            chat_display.image_create(tk.END, image=img)
            chat_display.insert(tk.END, "\n")
            chat_display.config(state="disabled")
            chat_display.see(tk.END)
    except Exception as e:
        update_chat_display(f"[圖片接收錯誤]：{e}")
    finally:
        img_conn.close()

# 按下 Enter 鍵以快速連線
ip_entry.bind("<Return>", connect_to_server)
port_entry.bind("<Return>", connect_to_server)

# 取得本機 IP
hostname = socket.gethostname()
local_ip = socket.gethostbyname(hostname)

# 下方控制按鈕
btn_frame = tk.Frame(window)
btn_frame.pack(side="bottom", fill="x", pady=10)

tk.Button(btn_frame, text="圖片", command=load_image).pack(side="left", padx=10)
tk.Button(btn_frame, text="傳送", command=send_text).pack(side="left", padx=10)
tk.Button(btn_frame, text="結束", command=end_connection).pack(side="left", padx=10)

# 開啟圖片接收執行緒
image_thread = threading.Thread(target=start_image_server, daemon=True)
image_thread.start()

# 啟動主視窗事件迴圈
window.mainloop()

# 關閉 socket（保險用）
if client_socket:
    client_socket.close()