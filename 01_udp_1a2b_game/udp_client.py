# udp_client.py
import socket
import sys
import time

#伺服器監聽的端口號
SERVER_PORT = 5555

#定義接收數據的緩衝區大小
BUFFER_SIZE = 1024

#創建 UDP socket(IPv4, UDP)
try:
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print("客戶端 Socket 創建成功")
except socket.error as msg:
    print(f"無法創建 Socket. 錯誤碼： {str(msg[0])} 錯誤訊息： {msg[1]}")
    sys.exit()
    
#提示用戶輸入目標伺服器的IP地址

while True: 
    # 2
    user_name=input("請輸入你的名字 : ")
    server_ip=input(f"請輸入Server IP: ") 
    #簡單檢查IP地址格式
    parts=server_ip.split('.')
    if len(parts)==4 and all(part.isdigit() and 0 <= int(part) <= 255 for part in parts):
        print("建立UDP Socket")
        break #格式正確
    else:
        print("IP 地址格式不正確,請重新輸入。")

#定義伺服器的完整地址(IP地址和端口號)
server_address=(server_ip, SERVER_PORT)

print(f"客戶端將向 {server_ip}:{SERVER_PORT} 發送訊息。")

#進入無限循環,持續發送訊息並接收回傳
while True:
    try:
        # 4
        #發送ip address
        # 取得自己的 IP
        client_ip = socket.gethostbyname(socket.gethostname())
        message_bytes=client_ip.encode('utf-8')
        client_socket.sendto(message_bytes, server_address)
        
        # 6
        #接收来自伺服器的位數N
        received_data_bytes, server_reply_address=client_socket.recvfrom(BUFFER_SIZE)
        #將接收到的字節數據解碼為字符串
        n=received_data_bytes.decode('utf-8').strip()
        # 輸入0結束程式
        if(n == '0'):
            print("伺服器結束程式，客戶端也結束程式。")
            break
        print(f"要猜的字串是{n}個數字/文字，可用數字/文字為：{{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F}}")
        # print("請輸入你猜的字串: ")
        
        start_time = time.time() #開始計時
        #將訊息編碼為字節
        guess_times=0
        while True:
            # 8
            # 獲取用戶輸入的訊息
            valid_chars = '0123456789ABCDEF' # 定義有效字符集
            #message=input()
            while True:
                ch_close = False
                message = input(f"請輸入{n}個數字/文字(0-9,A-F 不重複): ").strip()
                if message == '0':
                    print("伺服器關閉中...")
                    ch_close = True
                    break
                if len(message) != int(n):
                    print("長度不正確！請重新輸入。")
                    continue

                if len(set(message)) != len(message):
                    print("字串有重複字元！請重新輸入。")
                    continue

                if not all(c in valid_chars for c in message):
                    print("字串不在 0-9 和 A-F 之間！請重新輸入。")
                    continue
                break  # 如果通過所有檢查就結束輸入
            
            message_bytes=message.encode('utf-8')
            #透過 UDP socket 傳送數字到Server 
            client_socket.sendto(message_bytes, server_address)
            
            #如果輸入的字串為0，則結束程式       
            if(ch_close==True):
                print("程式結束")
                break   
            
            # 接收伺服器比對的結果
            received_data_bytes, server_reply_address=client_socket.recvfrom(BUFFER_SIZE)
            #將接收到的字節數據解碼為字符串
            rst=received_data_bytes.decode('utf-8').strip()
            print(f"{message} => {rst}")
            guess_times += 1
            if(rst == f'{n}A0B'):
                end_time = time.time()
                during_time = int(end_time - start_time) #計算花費的時間
                print(f"共猜了 {guess_times} 次, 花費 {during_time} 秒")
                break #答對了
            
        if(ch_close==True):
            print("程式結束")
            break
        # 傳送名字、系統時間、猜出結果的次數與時間給server。
        message = f"{user_name},{time.strftime('%Y-%m-%d %H:%M:%S')},{guess_times},{during_time}"
        message_bytes = message.encode('utf-8')
        client_socket.sendto(message_bytes, server_address)
        
        # 10
        # 接收第幾名訊息
        received_data_bytes, server_reply_address=client_socket.recvfrom(BUFFER_SIZE)
        rank=received_data_bytes.decode('utf-8').strip()
        print(f"{user_name}, 恭喜你猜對了!你是第{rank}名！")
        # 是否繼續(yes or no)? : 輸入 Y 或 N
        while True:
            continue_choice = input("是否繼續(Y or N)? ").strip().upper()
            if continue_choice == 'Y' or continue_choice == 'y':
                break
            elif continue_choice == 'N' or continue_choice == 'n':
                break
            else:
                print("請輸入 Y 或 N。")
        # 發送選擇
        continue_byte=continue_choice.encode('utf-8')
        client_socket.sendto(continue_byte, server_address)
        if continue_choice == 'N' or continue_choice == 'n':
            print("結束程式")
            break #結束程式
        else:
            print("重新開始新遊戲...")
            guess_times = 0 #重置猜的次數
            rst = "0A0B"
            continue #重新開始新遊戲

    except socket.error as msg:
        print(f'發生 Socket 錯誤: {str(msg[0])} 錯誤訊息 {msg[1]}') 
        pass #忽略錯誤,繼續

    except Exception as e:
        print(f"發生意外錯誤:{e}")
        break

# 關閉socket 
client_socket.close()
print("客戶端已關閉。")