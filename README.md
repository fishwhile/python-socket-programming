# Python Socket 網路程式設計

「電腦網路進階」課程的實作，以 Python `socket` 撰寫 UDP 與 TCP 的 Client/Server 程式，並以 Wireshark 分析 DHCP 封包。

| 專案 | 協定 | 重點 |
|---|---|---|
| [01 UDP 1A2B 猜數字遊戲](01_udp_1a2b_game) | UDP | 自訂應用層訊息流程、輸入驗證、排行榜檔案讀寫與排序 |
| [02 TCP 聊天室與圖片傳輸](02_tcp_chat_image_transfer) | TCP | 多執行緒收發、雙 port 分流文字與圖片、自訂封包標頭與結尾標記、tkinter 視窗 |
| [03 Wireshark DHCP 分析](03_wireshark_dhcp) | DHCP / UDP | 擷取並分析 Discover、Offer、Request、ACK 四個階段的封包 |

## 01 UDP 1A2B 猜數字遊戲

Server 出題，Client 透過 UDP 連線猜一個 N 位數（2–16 位，可用 0–9、A–F 且不重複），Server 每次回傳幾 A 幾 B。

- **Server**：可以手動輸入答案或隨機產生，並檢查位數、重複和字元範圍；比對 Client 的猜測並回傳結果。Client 答對後，Server 記錄名字、時間、猜的次數和花費秒數，寫入 `score.txt`，依「花費時間、再依猜的次數」排序成排行榜，最後回傳名次給 Client
- **Client**：每次送出前先在本地檢查輸入格式，避免送出不合法的猜測；答對後顯示次數與花費時間，再選擇重玩或離開
- **除錯經驗**：一開始 Client 和 Server 的收送順序不一致，造成雙方都在等對方而卡住。我把通訊流程逐步編號，對照每一次 `sendto` 和 `recvfrom` 的配對，才找出不同步的位置

<p>
  <img src="01_udp_1a2b_game/images/client_run.png" width="480" alt="Client 執行畫面">
  <img src="01_udp_1a2b_game/images/flowchart.png" width="320" alt="程式流程圖">
</p>

```bash
python udp_server.py   # 電腦 B，監聽 port 5555
python udp_client.py   # 電腦 A，輸入名字與 Server IP
```

## 02 TCP 聊天室與圖片傳輸

以 tkinter 製作 Server 與 Client 兩個視窗，可以互傳文字訊息和圖片，圖片會直接顯示在聊天紀錄中。

- **雙 port 分流**：文字走 port 10000，圖片另外開 port 10001，避免大檔案卡住文字訊息
- **多執行緒**：文字接收、圖片接收各自在背景執行緒執行，視窗介面不會因為等待資料而凍結
- **自訂訊息格式**：TCP 是位元組串流，沒有訊息邊界，所以文字以 `TEXT|` 開頭、`<<END>>` 結尾；圖片先送 `IMG|檔名|大小` 標頭，接收端依大小讀滿後再組回檔案

![Client 與 Server 視窗](02_tcp_chat_image_transfer/images/client_server.png)

```bash
pip install pillow
python chat-ftps.py   # Server
python chat-ftpc.py   # Client，輸入 Server IP 後連線
```

## 03 Wireshark DHCP 分析

用 Wireshark 擷取電腦取得 IP 的過程，逐一分析 DHCP 四個階段的封包。例如 Discover 的來源 IP 是 `0.0.0.0`、目的 IP 是廣播位址 `255.255.255.255`，用 transaction ID 對應同一次交易，以及 Client 和 Server 分別使用 UDP port 68 和 67。詳見[報告](03_wireshark_dhcp/report.pdf)。

## 環境

Python 3、`socket`、`threading`、`tkinter`、Pillow、Wireshark
