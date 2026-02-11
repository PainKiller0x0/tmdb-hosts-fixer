import socket
import time
import os
import sys

# =================配置区域=================

TARGET_DOMAINS = [
    "api.themoviedb.org",
    "image.tmdb.org",
    "api.tmdb.org"
]

# 配置文件路径
IP_FILE_PATH = "ip_list.txt"

START_MARKER = "# [TMDB-FIXER-START]"
END_MARKER = "# [TMDB-FIXER-END]"
INTERVAL = 900 
TIMEOUT = 2

# =================核心逻辑=================

def log(message, type="info"):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    if type == "success":
        print(f"[{timestamp}] ✅ {message}", flush=True)
    elif type == "error":
        print(f"[{timestamp}] ❌ {message}", flush=True)
    else:
        print(f"[{timestamp}] ℹ️  {message}", flush=True)

def load_ips():
    """
    从文件中读取 IP 列表
    """
    ips = []
    if not os.path.exists(IP_FILE_PATH):
        log(f"未找到 {IP_FILE_PATH} 文件！请检查配置。", "error")
        return []
    
    try:
        with open(IP_FILE_PATH, 'r', encoding='utf-8') as f:
            for line in f:
                # 去除空格和换行，忽略注释(#)
                line = line.strip()
                if line and not line.startswith("#"):
                    ips.append(line)
        log(f"成功加载 {len(ips)} 个 IP。", "info")
        return ips
    except Exception as e:
        log(f"读取 IP 文件失败: {e}", "error")
        return []

def check_latency(ip, port=443):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(TIMEOUT)
    start_time = time.time()
    try:
        s.connect((ip, port))
        s.close()
        end_time = time.time()
        return (end_time - start_time) * 1000 
    except Exception:
        return -1

def get_best_ip(ip_pool):
    best_ip = None
    min_latency = float('inf')
    
    if not ip_pool:
        log("IP 池为空，无法进行竞速。", "error")
        return None

    valid_ips = 0
    for ip in ip_pool:
        latency = check_latency(ip)
        if latency != -1:
            valid_ips += 1
            if latency < min_latency:
                min_latency = latency
                best_ip = ip
    
    if best_ip:
        log(f"竞速完成。胜出者: {best_ip} (延迟: {min_latency:.2f}ms)", "success")
        return best_ip
    else:
        log("所有 IP 全部连接超时！", "error")
        return None

def update_hosts_file(target_ip):
    hosts_path = "/etc/hosts"
    new_content_lines = [START_MARKER + "\n"]
    new_content_lines.append(f"# Updated at {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    for domain in TARGET_DOMAINS:
        new_content_lines.append(f"{target_ip:<15} {domain}\n")
    new_content_lines.append(END_MARKER + "\n")
    
    try:
        with open(hosts_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        final_lines = []
        skip = False
        
        for line in lines:
            if START_MARKER in line:
                skip = True
                continue
            if END_MARKER in line:
                skip = False
                continue
            if not skip:
                final_lines.append(line)
        
        if final_lines and not final_lines[-1].endswith('\n'):
            final_lines[-1] += '\n'
            
        final_lines.extend(new_content_lines)
        
        with open(hosts_path, 'w', encoding='utf-8') as f:
            f.writelines(final_lines)
            
        log(f"Hosts 文件更新成功！Target: {target_ip}", "success")
        
    except PermissionError:
        log("权限不足！Docker 容器需要 /etc/hosts 读写权限。", "error")
    except Exception as e:
        log(f"写入 Hosts 错误: {e}", "error")

def main_loop():
    log("Emby-Hosts-Fixer (TMDB版) 已启动...", "info")
    
    while True:
        try:
            # 每次循环都重新读取文件，这样用户可以在运行中动态更新 IP 列表
            current_ip_pool = load_ips()
            
            if current_ip_pool:
                best_ip = get_best_ip(current_ip_pool)
                if best_ip:
                    update_hosts_file(best_ip)
            
            log(f"休眠 {INTERVAL}秒...", "info")
            time.sleep(INTERVAL)
            
        except KeyboardInterrupt:
            sys.exit(0)
        except Exception as e:
            log(f"主循环错误: {e}", "error")
            time.sleep(60)

if __name__ == "__main__":
    main_loop()