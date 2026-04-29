"""
iPhone 备份进度与速度实时监控脚本
功能：通过调用 macOS 底层命令，实时计算目标文件夹的体积变化，从而推算出实时的写入速度。
"""

import subprocess  # 用于在 Python 中直接执行 Mac 终端命令（比如计算大小的 du 命令）
import time        # 用于获取系统当前时间戳，以及让程序“睡”几秒钟
import sys         # 用于控制终端屏幕的输出方式，实现“在同一行刷新”的高级视觉效果

# === 配置区 ====================================================
# 这里设定你要监控的文件夹绝对路径。
# 注意：在代码里，路径中的空格不需要像在终端里那样加反斜杠（\），直接写原名即可。
BACKUP_DIR = "/Volumes/T7/iPhoneBackup" 
# ===============================================================

def get_size_kb():
    """
    核心函数：获取指定文件夹当前的总体积（单位：KB）
    原理解释：我们没有用 Python 原生的 os.path.getsize 去遍历文件夹，因为文件碎片太多时会非常卡。
    这里直接调用 Mac 系统底层的 'du -sk' 命令，速度极快。
    """
    try:
        # subprocess.run 会在后台悄悄执行命令。
        # ['du', '-sk', BACKUP_DIR] 等同于在终端敲了 `du -sk /Volumes/T7/iPhoneBackup`
        # capture_output=True 表示拦截终端的输出结果，text=True 表示把结果转成我们能看懂的文本格式。
        result = subprocess.run(['du', '-sk', BACKUP_DIR], capture_output=True, text=True)
        
        # 终端返回的结果通常是 "102488  /Volumes/T7/..."
        # split()[0] 的作用是把这串字符串切开，只提取最前面的数字部分
        size_kb = int(result.stdout.split()[0])
        return size_kb
        
    except Exception as e:
        # 如果获取失败（比如外接硬盘突然被拔出），程序不会崩溃，而是打印错误并返回 0
        print(f"Fail to get the file size: {e}")
        return 0


def main():
    print(f"\n🚀 Monitoring backup path: {BACKUP_DIR}")
    print("Press Control + C to stop monitoring\n")

    # 【初始化阶段】
    # 在正式开始循环前，先记录一下当前的文件夹大小和当前的时间戳，作为计算的“基准点”
    last_size_kb = get_size_kb()
    last_time = time.time()  # 获取当前系统时间（从 1970 年开始计算的秒数）
    max_speed = 0.0     # 记录最大速度
    
    # 开启一个死循环，让监控一直跑下去
    while True:
        try:
            # 每次循环前，让程序强制休眠（暂停） 1 秒钟
            # 这决定了你的数据是每 1 秒刷新一次
            time.sleep(1)
            
            # 5 秒钟后醒来，获取【最新的】时间和文件夹大小
            current_time = time.time()
            current_size_kb = get_size_kb()
            
            # 【核心数学计算】
            # 计算这 5 秒钟内，过去了多少秒（通常就是 5.0x 秒）
            time_diff = current_time - last_time
            # 计算这 5 秒钟内，文件夹增长了多少 KB
            size_diff_kb = current_size_kb - last_size_kb
            
            # 计算实时速度 (MB/s)
            # 公式：(增加的 KB数 / 1024 转成 MB) / 过去的时间(秒)
            speed_mb_s = (size_diff_kb / 1024) / time_diff if time_diff > 0 else 0

            # 记录最大速度
            if speed_mb_s > max_speed:
                max_speed = speed_mb_s
            
            # 转换当前总大小为更直观的 GB
            # 1024 KB = 1 MB，1024 MB = 1 GB，所以除以两次 1024
            total_size_gb = current_size_kb / (1024 * 1024)
            
            # 获取当前格式化的时间（比如 22:45:10），方便显示在行首
            time_str = time.strftime('%H:%M:%S')
            
            # 拼接我们要打印出来的文字
            # .2f 表示小数点后保留 2 位数字，末尾多加几个空格是为了覆盖掉前一次打印出来的旧字符
            output = f"[{time_str}] Backed up: {total_size_gb:.2f} GB | speed: {speed_mb_s:.2f} MB/s | max speed: {max_speed:.2f} MB/s      "
            
            # 【高级刷新技巧】
            # '\r' (回车符) 的作用是让光标瞬间回到当前这一行的最开头
            # 这样新的文本就会直接覆盖在旧的文本上面，形成“进度条”的视觉效果，而不会满屏幕滚屏
            sys.stdout.write('\r' + output)
            sys.stdout.flush() # 强制立刻把文字推送到屏幕上，不让系统做延迟缓存
            
            # 【更新基准点】
            # 把当前的数据变成“过去式”，留给下一次 5 秒后的循环去比对
            last_size_kb = current_size_kb
            last_time = current_time
            
        except KeyboardInterrupt:
            # 捕捉异常：当你按下 Control + C 时，Python 会抛出 KeyboardInterrupt
            # 拦截到这个动作后，优雅地退出循环，而不是抛出红色报错代码
            print("\n\n⏹️ Monitor is stopped manually")
            break # 打破死循环，程序结束

# 这是 Python 的标准写法，确保只有在直接运行这个文件时，才执行 main() 函数
if __name__ == "__main__":
    main()