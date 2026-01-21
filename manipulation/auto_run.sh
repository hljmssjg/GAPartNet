#!/bin/bash
# export TQDM_DISABLE=1

# 创建一个存放坏模型的文件夹
mkdir -p assets/bad_objects_backup

for i in {1..1200}
do
    echo "-------------------------------------------"
    echo "Iteration $i: Starting run.py"
    
    # 运行程序
    xvfb-run -a python run.py --mode run_arti_open --headless
    
    # 检查是否由于  fault 或其他原因异常退出
    if [ $? -ne 0 ]; then
        if [ -f "current_running_id.txt" ]; then
            BAD_ID=$(cat current_running_id.txt)
            echo "!!! Detected Crash on ID: $BAD_ID. Moving it to backup..."
            
            # 把坏模型移走，这样 glob 以后就搜不到它了，实现永久跳过
            mv "assets/partnet_mobility_part/$BAD_ID" "assets/bad_objects_backup/"
            
            # 清理临时文件，防止误判
            rm current_running_id.txt
        fi
    fi

    echo "Cleaning up memory and restarting..."
    sleep 2
done