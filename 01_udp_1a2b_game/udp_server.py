# udp_server.py
import socket
import sys
import time
import random

#伺服器監聽的端口號
SERVER_PORT = 5555

#定義接收數據的緩衝區大小
BUFFER_SIZE = 1024

print(f"UDP 伺服器正在啟動，監聽端口 {SERVER_PORT}...")

#創建 UDP socket(IPv4, UDP)
try:
    # 1
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print("建立 UDP Socket")
except socket.error as msg:
    print(f"無法創建 Socket. 錯誤碼： {str(msg[0])} 錯誤訊息： {msg[1]}")
    sys.exit()
    
# 將Socket綁定到指定的地址和端口
# '' 表示綁定到所有可用的網絡接口
try:
    server_socket.bind(('', SERVER_PORT))
    print(f"Socket 綁定到端口 {SERVER_PORT} 成功，伺服器已準備好接收訊息。")
except socket.error as msg:
    print(f"無法綁定 Socket. 錯誤碼： {str(msg[0])} 錯誤訊息： {msg[1]}")
    server_socket.close()
    sys.exit()

# 定義比對函數，計算A和B的數量
def compare(guess,ans):
    A = 0
    B = 0
    for i in range(len(guess)):
        if guess[i] == ans[i]:
            A += 1
        elif guess[i] in ans:
            B += 1
    return f"{A}A{B}B"

def random_answer(n):
    # 產生一個隨機的n位數字字串，字元範圍是0-9和A-F
    chars = '0123456789ABCDEF'
    return ''.join(random.sample(chars, n))

# 伺服器進入無限循環，持續接收客戶端發送的數據
print("伺服器開始監聽...")

while True:
    ch_close = False
    ch_duplicate = False
    ch_range = False
    com_rst = "0A0B" #比對結果
    try:
        continue_choice = True #是否繼續的選擇
        while continue_choice == True:
            # 3
            #輸入答案
            while True:
                n=input("請輸入位數N： ")
                if(int(n)<=1 or int(n)>16):
                    print("位數N只介於2-16之間！請重新輸入。")
                else:
                    break
            
            while True:
                print("請輸入是否隨機產生答案（y/n）：")
                ch_random=input()
                if ch_random == 'y' or ch_random == 'Y':
                    # 隨機產生答案
                    ans = random_answer(int(n))
                    print(f"隨機產生的答案是：{ans}")
                    break
                elif ch_random == 'n' or ch_random == 'N':
                    print(f" {n} 位數的正確字串：({n}個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
                    ans=input()
                    break
                else:
                    print("請輸入 y 或 n。")
                    continue
            # ---------------------------------------------------
            #check
            # while(True):
            #     if ans == '0':
            #         n='0'
            #         server_socket.sendto(n.encode('utf-8'), address)
            #         print("伺服器關閉中...")
            #         ch_close=True
            #         break
            #     if len(ans) != int(n):
            #         print("長度不正確！請重新輸入。")
            #         while True:
            #             n=input("請輸入位數N： ")
            #             if(int(n)<=1 or int(n)>16):
            #                 print("位數N只介於2-16之間！請重新輸入。")
            #             else:
            #                 break
            
            #         print(f"{n} 位數的正確字串：(N個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2,3,4,5,6,7, 8,9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
            #         ans=input()
            #         com_rst = "0A0B"
            #     #檢測字串有重複
            #     if ch_duplicate==False:
            #         for i in range(len(ans)):
            #             for j in range(i+1, len(ans)):
            #                 if ans[i] == ans[j]:
            #                     print("字串有重複！請重新輸入。")
            #                     while True:
            #                         n=input("請輸入位數N： ")
            #                         if(int(n)<=1 or int(n)>16):
            #                             print("位數N只介於2-16之間！請重新輸入。")
            #                         else:
            #                             break
            #                     print(f"{n} 位數的正確字串：(N個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2,3,4,5,6,7, 8,9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
            #                     ans=input()
            #                     ch_duplicate=True
            #                     break
            #             if ch_duplicate==True:
            #                 break
            #         if ch_duplicate==True:
            #             ch_duplicate=False
            #             continue
            #         else:
            #                 break
            #     #檢查答案是不是在0-9和A-F之間
            #     if ch_range==False:
            #         for i in range(len(ans)):
            #             if ans[i] not in '0123456789ABCDEF':
            #                 print("字串不在0-9和A-F之間！請重新輸入。")
            #                 while True:
            #                     n=input("請輸入位數N： ")
            #                     if(int(n)<=1 or int(n)>16):
            #                         print("位數N只介於2-16之間！請重新輸入。")
            #                     else:
            #                         break
            #                 print(f"{n} 位數的正確字串：(N個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2,3,4,5,6,7, 8,9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
            #                 ans=input()
            #                 ch_range=True
            #                 break
            #         if ch_range==True:
            #             ch_range=False
            #             continue
            #         else:
            #             break       
            # -------------------------
            # check_vs2
            valid_chars = '0123456789ABCDEF'
            while True:
                if ans == '0':
                    n = '0'
                    server_socket.sendto(n.encode('utf-8'), address)
                    print("伺服器關閉中...")
                    ch_close = True
                    break
                if len(ans) != int(n):
                    print("長度不正確！請重新輸入。")
                    print(f"{n} 位數的正確字串：(N個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
                    ans = input().strip()
                    continue

                if len(set(ans)) != len(ans):
                    print("字串有重複字元！請重新輸入。")
                    print(f"{n} 位數的正確字串：(N個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
                    ans = input().strip()
                    continue

                if not all(c in valid_chars for c in ans):
                    print("字串不在 0-9 和 A-F 之間！請重新輸入。")
                    print(f"{n} 位數的正確字串：(N個數字/文字的字串, 數字不重複. 輸入0結束程式。可用數字/文字為：{{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, A, B, C, D, E, F}})此字串為本題的遊戲答案。")
                    ans = input().strip()
                    continue

                break  # 如果通過所有檢查就結束輸入
            
            #如果輸入的字串為0，則結束程式       
            if(ch_close==True):
                continue_choice = False
                break
              
            # 接收ip address
            data_bytes, address = server_socket.recvfrom(BUFFER_SIZE)
            client_ip=data_bytes.decode('utf-8').strip()
            print(f"Client {client_ip} 開始猜數字遊戲，請輸入{n}個數字/文字: ")
            
            #發送給客戶端n位數
            server_socket.sendto(n.encode('utf-8'), address)
            
        
            # 7
            print("等待接收Client送來的任意字串，並且比對字串")
            
            while com_rst != f"{n}A0B":
                #接收來自client端的字串
                data_bytes, address = server_socket.recvfrom(BUFFER_SIZE)
                message=data_bytes.decode('utf-8').strip()
                if(message == '0'):
                    print("伺服器關閉中...")
                    ch_close = True
                    break
                com_rst = compare(message, ans)
                print(f"Client {client_ip} 你猜的字串是:{message}. 比對結果是{com_rst}")
                #將比對結果發送給client端
                server_socket.sendto(com_rst.encode('utf-8'), address)
            if ch_close == True:
                continue_choice = False
                break   
            # 9
            # 接收客戶端的名字、系統時間、猜出結果的次數與時間
            data_bytes, address = server_socket.recvfrom(BUFFER_SIZE)
            client_name, time, guess_times, during_time = data_bytes.decode('utf-8').split(',')
            print(f"Client {client_ip} 的名字是：{client_name}，系統時間是：{time}，猜出結果的次數是：{guess_times}，花費的時間是：{during_time}秒")
            print("..............................................成績排名結果...........................................")
            print("第幾名: 姓名, 系統時間, 猜了幾次, 花了幾秒")
            # 先讀取舊資料
            records = []
            try:
                with open("score.txt", "r") as f:
                    for line in f:
                        name, timestamp, tries, duration = line.strip().split(',')
                        records.append({
                            "name": name,
                            "timestamp": timestamp,
                            "tries": int(tries),
                            "duration": int(duration)
                        })
            except FileNotFoundError:
                pass  # 如果第一次沒有檔案，跳過

            # 把新的資料加入
            records.append({
                "name": client_name,
                "timestamp": time,
                "tries": int(guess_times),
                "duration": int(during_time)
            })

            # 按花費時間排序（小到大）再按猜的次數排序（小到大）
            records.sort(key=lambda x: (x["duration"],x["tries"]))

            # 覆蓋寫回檔案
            with open("score.txt", "w") as f:
                for record in records:
                    line = f'{record["name"]},{record["timestamp"]},{record["tries"]},{record["duration"]}\n'
                    f.write(line)

            # 找新資料在排序後的index
            rank = None
            for idx, record in enumerate(records, start=1):  # 從1開始
                if (record["name"] == client_name and 
                    record["timestamp"] == time and 
                    record["tries"] == int(guess_times) and 
                    record["duration"] == int(during_time)):
                    rank = idx
                    break
            
            for idx, record in enumerate(records, start=1):
                if (record["name"] == client_name and 
                    record["timestamp"] == time and 
                    record["tries"] == int(guess_times) and 
                    record["duration"] == int(during_time)):
                    # 如果是這次猜的人 => 用粗體印出
                    print(f"\033[1m第{idx}名: {record['name']}, 系統時間{record['timestamp']}, 猜了{record['tries']}次, 花了{record['duration']}秒\033[0m")
                else:
                    # 其他人正常印
                    print(f"第{idx}名: {record['name']}, 系統時間{record['timestamp']}, 猜了{record['tries']}次, 花了{record['duration']}秒")
            #發送這次是第幾名
            server_socket.sendto(str(rank).encode('utf-8'), address)
            
            # 11
            # 接收是否繼續的訊息
            data_bytes, address = server_socket.recvfrom(BUFFER_SIZE)
            ch_continue=data_bytes.decode('utf-8').strip()
            if(ch_continue == 'y' or ch_continue == 'Y'):
                print("繼續遊戲...")
                continue_choice = True
                # 重新開始遊戲
                com_rst = "0A0B" #比對結果
                ch_close = False
                ch_duplicate = False
            elif(ch_continue == 'n' or ch_continue == 'N'):
                print("結束遊戲。")
                continue_choice = False
                break
        if(continue_choice == False):
            break
    
    except KeyboardInterrupt:
        print("\n伺服器關閉中...")
        break
    except socket.error as msg:
        print(f"接收訊息時發生錯誤： {str(msg[0])} 錯誤訊息： {msg[1]}")  
        # pass # 忽略錯誤，繼續接收訊息

#循環結束後關閉socket
server_socket.close()
print("伺服器已關閉。")
